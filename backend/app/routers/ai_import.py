# app/routers/ai_import.py
"""
Reglament hujjatini AI (Gemini) bilan tahlil qilib qo'shish.

  GET  /api/ai-import/status              — funksiya yoqilganmi, bugun nechta tahlil qolgan
  POST /api/ai-import/reglament/analyze   — fayl -> qoralama + bazadagi bilan farq (HECH NARSA YOZILMAYDI)
  POST /api/ai-import/reglament/preview   — tahrirlangan qoralama bo'yicha farqni qayta hisoblash
  POST /api/ai-import/reglament/apply     — muhandis tasdiqlagan qoralamani saqlash

Ruxsat: faqat admin va muhandis (reglamentni tahrirlay oladiganlar).
"""
from __future__ import annotations

import datetime as dt
import logging
import threading
from collections import defaultdict

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.deps import get_current_user
from app.core.model_key import model_key
from app.core.reglament_rules import item_range, is_valid_interval
from app.database import get_db
from app.models import ReglamentSection, SectionType, User, UserRole
from app.services import ai_reglament as ai
from app.services.reglament_import import _import_model, _n
from app.services.reglament_link import find_reglament

logger = logging.getLogger("uat.ai")
router = APIRouter(prefix="/api/ai-import", tags=["ai-import"])

EDITOR_ROLES = {UserRole.ADMIN, UserRole.ENGINEER}

# Kunlik chegara (jarayon xotirasida; server qayta yonsa nolga tushadi — bu yetarli)
_usage: dict[tuple[int, str], int] = defaultdict(int)
_usage_lock = threading.Lock()
# Bir vaqtda ko'pi bilan 2 ta tahlil (har biri bir necha daqiqa davom etishi mumkin)
_slots = threading.BoundedSemaphore(2)


def _require_editor(user: User) -> None:
    if user.role not in EDITOR_ROLES:
        raise HTTPException(403, "AI orqali reglament yuklash faqat muhandis yoki admin uchun")


def _today() -> str:
    return dt.date.today().isoformat()


def _used(user: User) -> int:
    with _usage_lock:
        return _usage[(user.id, _today())]


def _raise(e: ai.AiImportError):
    raise HTTPException(e.status, str(e))


class DraftIn(BaseModel):
    manufacturer: str = Field(min_length=1, max_length=100)
    model: str = Field(min_length=1, max_length=100)
    draft: ai.ReglamentDraft


class ApplyIn(DraftIn):
    update_existing: bool = False      # mavjud ishlarning turi/me'yori/materiallarini ham hujjatdagidek qilish


@router.get("/status")
def ai_status(current_user: User = Depends(get_current_user)):
    _require_editor(current_user)
    s = get_settings()
    return {
        "enabled": bool(s.GEMINI_API_KEY),
        "model": s.GEMINI_MODEL,
        "daily_limit": s.AI_IMPORT_DAILY_LIMIT,
        "used_today": _used(current_user),
        "max_mb": s.AI_IMPORT_MAX_MB,
        "accepted": sorted(ai.FILE_KINDS.keys()),
    }


@router.post("/reglament/analyze")
def analyze_reglament(
    file: UploadFile = File(...),
    manufacturer: str = Form(..., min_length=1, max_length=100),
    model: str = Form(..., min_length=1, max_length=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_editor(current_user)
    s = get_settings()
    if not s.GEMINI_API_KEY:
        raise HTTPException(503, "AI tahlil sozlanmagan: serverdagi .env da GEMINI_API_KEY yo'q")
    if not model_key(manufacturer, model):
        raise HTTPException(400, "Marka va model ko'rsatilishi shart")

    max_bytes = s.AI_IMPORT_MAX_MB * 1024 * 1024
    data = file.file.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise HTTPException(413, f"Fayl juda katta (ko'pi bilan {s.AI_IMPORT_MAX_MB} MB)")
    if not data:
        raise HTTPException(400, "Fayl bo'sh")

    with _usage_lock:
        key = (current_user.id, _today())
        if _usage[key] >= s.AI_IMPORT_DAILY_LIMIT:
            raise HTTPException(429, f"Bugungi AI tahlillar chegarasi ({s.AI_IMPORT_DAILY_LIMIT} ta) tugadi")
        _usage[key] += 1

    if not _slots.acquire(blocking=False):
        with _usage_lock:
            _usage[key] -= 1
        raise HTTPException(429, "Hozir boshqa tahlil bajarilmoqda — 1-2 daqiqadan keyin qayta urinib ko'ring")
    try:
        parts = ai.build_parts(file.filename or "", data)
        raw = ai.call_gemini(parts, ai._prompt(manufacturer.strip(), model.strip()))
        draft = ai.normalize_draft(raw)
    except ai.AiImportError as e:
        with _usage_lock:
            if e.status < 500:                    # foydalanuvchi xatosi (fayl turi) — chegaradan ayirmaymiz
                _usage[key] -= 1
        _raise(e)
    finally:
        _slots.release()

    logger.info("AI reglament tahlili: %s %s, fayl=%s (%d bayt), bo'lim=%d, ish=%d, foydalanuvchi=%s",
                manufacturer, model, file.filename, len(data), len(draft.sections),
                sum(len(x.works) for x in draft.sections), current_user.username)
    if not draft.sections:
        draft.warnings.insert(0, "Hujjatdan TXK ishlari topilmadi — boshqa fayl (aniqroq skaner) bilan urinib ko'ring")
    return {"draft": draft.model_dump(), "preview": ai.preview_draft(db, manufacturer, model, draft)}


@router.post("/reglament/preview")
def preview_reglament(body: DraftIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _require_editor(current_user)
    return ai.preview_draft(db, body.manufacturer, body.model, body.draft)


def _assign_item_numbers(db: Session, manufacturer: str, model: str, sections_data: list[dict]) -> None:
    """
    Yangi ishlarga punkt raqamini davriylik diapazonida beradi (250 -> 1..99, 500 -> 100..199 ...),
    xuddi interfeysda qo'shilgandek. Hujjatdagi raqam diapazonga tushsa va bo'sh bo'lsa — o'sha qoladi.
    """
    reg = find_reglament(db, manufacturer, model)
    for sd in sections_data:
        hour = int(sd["hour"])
        lo, hi = item_range(hour)
        taken: set[str] = set()
        existing_names: set[str] = set()
        if reg:
            sec = db.query(ReglamentSection).filter(
                ReglamentSection.reglament_id == reg.id,
                ReglamentSection.section_type == sd["section_type"],
                ReglamentSection.hour == hour,
            ).first()
            if sec:
                taken = {str(w.item_number) for w in sec.works}
                existing_names = {_n(w.name) for w in sec.works if w.is_active}
        nxt = lo
        for wd in sd["works"]:
            if _n(wd["name"]) in existing_names:
                continue                       # mavjud ish — raqami o'zgarmaydi
            want = wd.get("item_number")
            if want and want.isdigit() and lo <= int(want) <= hi and want not in taken:
                taken.add(want)
                continue
            while str(nxt) in taken and nxt <= hi:
                nxt += 1
            if nxt > hi:
                raise HTTPException(400, f"{hour} soatlik bo'limda bo'sh punkt raqami qolmadi ({lo}–{hi})")
            wd["item_number"] = str(nxt)
            taken.add(str(nxt))


@router.post("/reglament/apply")
def apply_reglament(body: ApplyIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    _require_editor(current_user)
    if not model_key(body.manufacturer, body.model):
        raise HTTPException(400, "Marka va model ko'rsatilishi shart")
    problems = ai.draft_problems(body.draft)
    if problems:
        raise HTTPException(400, "Saqlab bo'lmaydi: " + "; ".join(problems[:5]))
    sections_data = ai.draft_to_sections_data(body.draft)
    if not sections_data:
        raise HTTPException(400, "Saqlash uchun birorta ham ish tanlanmagan")
    for sd in sections_data:
        if not is_valid_interval(sd["hour"]):
            raise HTTPException(400, f"Davriylik {sd['hour']} ruxsat etilmagan")

    try:
        _assign_item_numbers(db, body.manufacturer, body.model, sections_data)
        stats = _import_model(
            db, body.manufacturer.strip(), body.model.strip(), sections_data,
            body.draft.cycle_hours or 0, body.update_existing,
            actor=f"AI import: {current_user.full_name}", source="AI (hujjatdan)",
        )
        db.commit()
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        logger.exception("AI reglament saqlash xatosi")
        raise HTTPException(500, "Saqlashda xato — bazaga hech narsa yozilmadi")

    reg = find_reglament(db, body.manufacturer, body.model)
    logger.info("AI reglament saqlandi: %s %s %s, foydalanuvchi=%s", body.manufacturer, body.model, stats, current_user.username)
    return {"reglament_id": reg.id if reg else None, "stats": stats}
