# app/services/ai_reglament.py
"""
Reglament hujjatini (PDF / rasm / Word / Excel) Gemini orqali tahlil qilib, import tuzilmasiga
(app/services/reglament_import.py dagi SECTIONS_DATA bilan bir xil) aylantirish.

Oqim:
  1) analyze_document()  — fayl -> Gemini -> QORALAMA (bazaga hech narsa yozilmaydi)
  2) preview_draft()     — qoralamani bazadagi reglament bilan solishtirish (yangi / mavjud / o'zgargan)
  3) apply_draft()       — muhandis tekshirgan qoralamani mavjud import mantiqi orqali yozish

⚠️ AI natijasi HECH QACHON avtomatik yozilmaydi — faqat muhandis "Saqlash" ni bosgandan keyin.

Tarmoq: tashqi kutubxonasiz (urllib). Proxy: GEMINI_PROXY yoki HTTPS_PROXY muhit o'zgaruvchisi.
"""
from __future__ import annotations

import base64
import io
import json
import logging
import os
import re
import shutil
import socket
import subprocess
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from pydantic import BaseModel, Field, ValidationError, field_validator
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.reglament_rules import ALLOWED_INTERVALS, capacity_error, interval_error
from app.models import ReglamentSection, SectionType
from app.services.reglament_link import find_reglament

logger = logging.getLogger("uat.ai")

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
REQUEST_TIMEOUT_SEC = 240

WORK_TYPES = ["check", "lubricate", "replace", "clean", "adjust"]
UNITS = ["dona", "litr", "kg"]
CONSUMABLE_TYPES = ["oil", "filter", "sapol", "other"]

# Qabul qilinadigan fayllar: kengaytma -> (mime, imzo tekshiruvi)
_PDF = "application/pdf"
_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
_DOC = "application/msword"
_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

FILE_KINDS = {
    ".pdf": _PDF,
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".docx": _DOCX,
    ".doc": _DOC,
    ".xlsx": _XLSX,
}


class AiImportError(Exception):
    """Foydalanuvchiga ko'rsatiladigan xato (HTTP 400/502 ga aylantiriladi)."""

    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


# ═══════════════ Qoralama tuzilmasi (Gemini javobi shu sxemaga keltiriladi) ═══════════════
class DraftPart(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    quantity: float = Field(default=1.0, ge=0, le=100000)
    unit: str = "dona"
    consumable_type: str = "other"

    @field_validator("name", mode="before")
    @classmethod
    def _strip(cls, v):
        return str(v or "").strip()

    @field_validator("quantity", mode="before")
    @classmethod
    def _qty(cls, v):
        try:
            return float(v) if v not in (None, "") else 1.0
        except (TypeError, ValueError):
            return 1.0

    @field_validator("unit", mode="before")
    @classmethod
    def _unit(cls, v):
        v = str(v or "").strip().lower()
        aliases = {
            "l": "litr", "л": "litr", "литр": "litr", "liter": "litr", "litre": "litr",
            "кг": "kg", "шт": "dona", "шт.": "dona", "pcs": "dona", "pc": "dona",
        }
        v = aliases.get(v, v)
        return v if v in UNITS else "dona"

    @field_validator("consumable_type", mode="before")
    @classmethod
    def _ctype(cls, v):
        v = str(v or "").strip().lower()
        if v == "grease":
            v = "sapol"
        return v if v in CONSUMABLE_TYPES else "other"


class DraftWork(BaseModel):
    item_number: str | None = Field(default=None, max_length=30)
    name: str = Field(min_length=2, max_length=300)
    work_type: str = "check"
    norm_hours: float = Field(default=0.0, ge=0, le=1000)
    description: str | None = Field(default=None, max_length=2000)
    parts: list[DraftPart] = Field(default_factory=list)
    include: bool = True          # muhandis oynada belgini olib tashlasa — saqlanmaydi

    @field_validator("name", mode="before")
    @classmethod
    def _strip(cls, v):
        return re.sub(r"\s+", " ", str(v or "")).strip()

    @field_validator("item_number", mode="before")
    @classmethod
    def _num(cls, v):
        v = str(v).strip() if v not in (None, "") else None
        return v[:30] if v else None

    @field_validator("work_type", mode="before")
    @classmethod
    def _wt(cls, v):
        v = str(v or "").strip().lower()
        return v if v in WORK_TYPES else "check"

    @field_validator("norm_hours", mode="before")
    @classmethod
    def _nh(cls, v):
        try:
            return max(0.0, float(v)) if v not in (None, "") else 0.0
        except (TypeError, ValueError):
            return 0.0

    @field_validator("description", mode="before")
    @classmethod
    def _desc(cls, v):
        v = str(v).strip() if v else None
        return v[:2000] if v else None


class DraftSection(BaseModel):
    hour: int = Field(ge=1, le=100000)
    section_type: str = "recurring"
    title: str = Field(default="", max_length=300)
    works: list[DraftWork] = Field(default_factory=list)

    @field_validator("section_type", mode="before")
    @classmethod
    def _st(cls, v):
        v = str(v or "").strip().lower()
        return v if v in ("recurring", "initial") else "recurring"

    @field_validator("hour", mode="before")
    @classmethod
    def _hour(cls, v):
        try:
            return int(round(float(v)))
        except (TypeError, ValueError):
            return 0


class ReglamentDraft(BaseModel):
    cycle_hours: int | None = Field(default=None, ge=0, le=100000)
    sections: list[DraftSection] = Field(default_factory=list, max_length=60)
    warnings: list[str] = Field(default_factory=list)

    @field_validator("cycle_hours", mode="before")
    @classmethod
    def _cycle(cls, v):
        try:
            return int(round(float(v))) if v not in (None, "") else None
        except (TypeError, ValueError):
            return None


# ═══════════════ Gemini uchun JSON sxema ═══════════════
RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "cycle_hours": {
            "type": "INTEGER",
            "nullable": True,
            "description": "To'liq TXK sikli (eng katta davriylik), soat. Noma'lum bo'lsa null.",
        },
        "sections": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "hour": {"type": "INTEGER", "description": "Davriylik, moto-soat (masalan 250, 500, 1000)"},
                    "section_type": {"type": "STRING", "enum": ["recurring", "initial"]},
                    "title": {"type": "STRING"},
                    "works": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "item_number": {"type": "STRING", "nullable": True},
                                "name": {"type": "STRING"},
                                "work_type": {"type": "STRING", "enum": WORK_TYPES},
                                "norm_hours": {"type": "NUMBER", "nullable": True},
                                "description": {"type": "STRING", "nullable": True},
                                "parts": {
                                    "type": "ARRAY",
                                    "items": {
                                        "type": "OBJECT",
                                        "properties": {
                                            "name": {"type": "STRING"},
                                            "quantity": {"type": "NUMBER", "nullable": True},
                                            "unit": {"type": "STRING", "enum": UNITS},
                                            "consumable_type": {"type": "STRING", "enum": CONSUMABLE_TYPES},
                                        },
                                        "required": ["name", "unit", "consumable_type"],
                                    },
                                },
                            },
                            "required": ["name", "work_type", "parts"],
                        },
                    },
                },
                "required": ["hour", "section_type", "title", "works"],
            },
        },
        "warnings": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
    "required": ["sections", "warnings"],
}


def _prompt(manufacturer: str, model: str) -> str:
    intervals = ", ".join(str(h) for h in ALLOWED_INTERVALS)
    return f"""Sen og'ir texnika (karyer samosvallari, ekskavatorlar, buldozerlar) texnik xizmat ko'rsatish (TXK / ТО) reglamentlari bo'yicha mutaxassissan.
Ilova qilingan hujjat — {manufacturer} {model} texnikasining TXK reglamenti (yoki ishlab chiqaruvchi qo'llanmasining TXK bo'limi).

Vazifa: hujjatdagi TXK ishlarini davriylik (moto-soat) bo'yicha guruhlab, berilgan JSON sxemaga AYNAN mos qaytar.

Qoidalar:
1. Faqat hujjatda BOR ma'lumotni yoz. O'ylab topma. Ishonching komil bo'lmagan joyni "warnings" ga yoz.
2. "hour" — moto-soat davriyligi. Ruxsat etilganlari: {intervals}. Hujjatdagi davriylik boshqacha bo'lsa
   (masalan kunlik / 8 soat / 10 soat, yoki km / oy), uni eng yaqin ruxsat etilganiga KELTIRMA — o'sha davriylikni
   "warnings" ga yoz va bo'limni qo'shma.
3. "section_type": har N soatda takrorlanadigan ishlar — "recurring"; faqat bir marta (birinchi N soatdan keyin,
   obkatka / dastlabki ТО) — "initial".
4. Har bir ish bitta qatorda bo'lsin. "name" — qisqa va aniq ish nomi (hujjat tilida, odatda rus tilida),
   "description" — qo'shimcha tafsilot (bo'lsa).
5. "work_type": check — tekshirish/nazorat/ko'rik; lubricate — moylash/shprislash; replace — almashtirish;
   clean — tozalash/yuvish/puflash; adjust — sozlash/tortish/regulirovka.
6. "norm_hours" — me'yoriy vaqt (odam-soat), hujjatda bo'lsa. Bo'lmasa null.
7. "item_number" — hujjatdagi punkt raqami (bo'lsa), aks holda null.
8. "parts" — shu ishda sarflanadigan materiallar: moy, filtr, solidol (sapol), boshqalar.
   unit: litr / kg / dona. consumable_type: oil (moylar, suyuqliklar), filter (filtrlar, elementlar),
   sapol (konsistent surkov, solidol, litol), other (qolganlari). Miqdor noma'lum bo'lsa quantity = null.
   Katalog raqami (part number) bo'lsa — uni "name" oxiriga qavs ichida yoz.
9. "cycle_hours" — hujjatdagi eng katta takrorlanuvchi davriylik (masalan 2000 yoki 4000), noma'lum bo'lsa null.
10. Bir xil ishni bitta bo'limda takrorlama. Agar hujjat "500 soatlik TXK 250 soatlikning hammasini ham o'z ichiga oladi"
    desa, 250 lik ishlarni 500 ga KO'CHIRMA — har bir ishni faqat o'z davriyligida yoz.
"""


# ═══════════════ Fayldan kirish ma'lumotini tayyorlash ═══════════════
def _ext(filename: str) -> str:
    m = re.search(r"(\.[A-Za-z0-9]+)$", filename or "")
    return m.group(1).lower() if m else ""


def _check_signature(ext: str, data: bytes) -> None:
    ok = {
        ".pdf": data[:5] == b"%PDF-",
        ".png": data[:8] == b"\x89PNG\r\n\x1a\n",
        ".jpg": data[:3] == b"\xff\xd8\xff",
        ".jpeg": data[:3] == b"\xff\xd8\xff",
        ".webp": data[:4] == b"RIFF" and data[8:12] == b"WEBP",
        ".docx": data[:4] == b"PK\x03\x04",
        ".doc": data[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1",
        ".xlsx": data[:4] == b"PK\x03\x04",
    }.get(ext, False)
    if not ok:
        raise AiImportError("Fayl mazmuni kengaytmasiga mos emas (buzilgan yoki boshqa turdagi fayl)")


_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def docx_to_text(data: bytes, limit: int = 400_000) -> str:
    """Word (.docx) dan matn va jadvallarni ajratib oladi (jadval katakchalari ' | ' bilan)."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            info = z.getinfo("word/document.xml")
            if info.file_size > 50 * 1024 * 1024:            # "zip-bomba" himoyasi
                raise AiImportError("Word hujjati juda katta")
            root = ET.fromstring(z.read("word/document.xml"))
    except (KeyError, zipfile.BadZipFile, ET.ParseError):
        raise AiImportError("Word faylini o'qib bo'lmadi (.docx bo'lishi kerak)")

    body = root.find(f"{_W}body")
    lines: list[str] = []

    def para_text(p) -> str:
        return "".join(t.text or "" for t in p.iter(f"{_W}t")).strip()

    for el in list(body) if body is not None else []:
        if el.tag == f"{_W}p":
            t = para_text(el)
            if t:
                lines.append(t)
        elif el.tag == f"{_W}tbl":
            for row in el.iter(f"{_W}tr"):
                cells = [" ".join(para_text(p) for p in tc.iter(f"{_W}p")).strip() for tc in row.iter(f"{_W}tc")]
                if any(cells):
                    lines.append(" | ".join(cells))
    text = "\n".join(lines)
    return text[:limit]


def doc_to_text(data: bytes, limit: int = 400_000) -> str:
    """
    Eski Word (.doc - binary) faylini o'qish:
      1) Tizimda LibreOffice/soffice bo'lsa, uni .docx ga o'tkazib jadvallari bilan o'qiydi
      2) antiword bo'lsa, antiword orqali o'qiydi
      3) Zaxira: Python orqali UTF-16LE / CP1251 Kirill matnlarini sug'urib oladi
    """
    # 1-usul: LibreOffice (eng aniq jadvalli natija)
    libreoffice_bin = shutil.which("libreoffice") or shutil.which("soffice")
    if libreoffice_bin:
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                doc_path = Path(tmpdir) / "input.doc"
                doc_path.write_bytes(data)
                cmd = [libreoffice_bin, "--headless", "--convert-to", "docx", str(doc_path), "--outdir", tmpdir]
                subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=40, check=True)
                docx_path = Path(tmpdir) / "input.docx"
                if docx_path.exists():
                    return docx_to_text(docx_path.read_bytes(), limit=limit)
        except Exception as e:
            logger.warning("LibreOffice orqali .doc ochib bo'lmadi, zaxiraga o'tiladi: %s", e)

    # 2-usul: antiword (agar o'rnatilgan bo'lsa)
    antiword_bin = shutil.which("antiword")
    if antiword_bin:
        try:
            res = subprocess.run([antiword_bin, "-"], input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
            if res.returncode == 0 and len(res.stdout.strip()) > 30:
                return res.stdout.decode("utf-8", errors="ignore")[:limit]
        except Exception as e:
            logger.warning("antiword orqali ochib bo'lmadi: %s", e)

    # 3-usul: Toza Python bilan Kirill/ASCII matnlarini sug'urish (Zaxira)
    # .doc fayllarida matn ko'pincha UTF-16LE yoki CP1251 da saqlanadi
    pattern_u16 = rb'(?:[\x20-\x7e\r\n\t]\x00|[\x10-\x4f]\x04){3,}'
    u16_matches = re.findall(pattern_u16, data)
    u16_text = "\n".join(m.decode("utf-16le", errors="ignore") for m in u16_matches if len(m) > 10)

    pattern_cp1251 = rb'[\x20-\x7e\xc0-\xff\r\n\t]{6,}'
    cp_matches = re.findall(pattern_cp1251, data)
    cp_text = "\n".join(m.decode("cp1251", errors="ignore") for m in cp_matches if len(m) > 10)

    extracted = u16_text if len(u16_text) >= len(cp_text) else cp_text
    lines = [line.strip() for line in extracted.splitlines() if line.strip()]
    final_text = "\n".join(lines)
    if len(final_text.strip()) >= 30:
        return final_text[:limit]

    raise AiImportError(
        ".doc faylni o'qib bo'lmadi. Eng yaxshi natija uchun faylni Word dasturida 'Saqlash -> .docx' yoki 'PDF' qilib yuklang."
    )


def xlsx_to_text(data: bytes, limit: int = 400_000) -> str:
    from openpyxl import load_workbook
    try:
        wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    except Exception:
        raise AiImportError("Excel faylini o'qib bo'lmadi (.xlsx bo'lishi kerak)")
    out: list[str] = []
    total = 0
    for ws in wb.worksheets:
        out.append(f"### {ws.title}")
        for row in ws.iter_rows(values_only=True):
            cells = ["" if v is None else str(v).strip() for v in row]
            if any(cells):
                line = " | ".join(cells)
                out.append(line)
                total += len(line)
                if total > limit:
                    break
    wb.close()
    return "\n".join(out)[:limit]


def build_parts(filename: str, data: bytes) -> list[dict]:
    """Gemini so'roviga qo'yiladigan "parts" (fayl yoki matn)."""
    ext = _ext(filename)
    if ext not in FILE_KINDS:
        raise AiImportError("Faqat PDF, rasm (JPG/PNG/WEBP), Word (.docx, .doc) yoki Excel (.xlsx) fayl yuklang")
    _check_signature(ext, data)
    mime = FILE_KINDS[ext]

    if mime == _DOCX:
        text = docx_to_text(data)
    elif mime == _DOC:
        text = doc_to_text(data)
    elif mime == _XLSX:
        text = xlsx_to_text(data)
    else:
        return [{"inline_data": {"mime_type": mime, "data": base64.b64encode(data).decode("ascii")}}]

    if len(text.strip()) < 30:
        raise AiImportError("Hujjatdan matn topilmadi (skaner qilingan bo'lsa, PDF yoki rasm sifatida yuklang)")
    return [{"text": "HUJJAT MATNI:\n" + text}]


# ═══════════════ Gemini so'rovi ═══════════════
# ═══════════════ Gemini so'rovi ═══════════════
import time


def _opener() -> urllib.request.OpenerDirector:
    s = get_settings()
    proxy = (s.GEMINI_PROXY or "").strip()
    if proxy:
        return urllib.request.build_opener(urllib.request.ProxyHandler({"https": proxy, "http": proxy}))
    return urllib.request.build_opener()          # HTTPS_PROXY muhit o'zgaruvchisini o'zi hisobga oladi


def _parse_gemini_payload(payload: dict) -> dict:
    """Gemini javobidan JSON matnini ajratib tekshiradi."""
    cands = payload.get("candidates") or []
    if not cands:
        reason = (payload.get("promptFeedback") or {}).get("blockReason")
        raise AiImportError(f"Gemini javob bermadi{f' ({reason})' if reason else ''}", 502)
    cand = cands[0]
    text = "".join(p.get("text", "") for p in (cand.get("content") or {}).get("parts", []))
    if not text.strip():
        raise AiImportError(f"Gemini bo'sh javob qaytardi ({cand.get('finishReason', '?')})", 502)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        if cand.get("finishReason") == "MAX_TOKENS":
            raise AiImportError("Hujjat juda katta — bitta javobga sig'madi. Faylni bo'limlarga bo'lib yuklang", 502)
        raise AiImportError("Gemini noto'g'ri JSON qaytardi — qayta urinib ko'ring", 502)


def call_gemini(parts: list[dict], prompt: str) -> dict:
    """
    Gemini generateContent — agar Google 503 (yuklama/navbat) yoki 429 bersa:
    1) 2.5-5 soniya kutib avtomatik qayta so'raydi (Retry).
    2) Model band bo'lsa, avtomatik zaxira modellarga o'tadi (Fallback).
    """
    s = get_settings()
    if not s.GEMINI_API_KEY:
        raise AiImportError("AI tahlil sozlanmagan: serverdagi .env da GEMINI_API_KEY yo'q", 503)

    primary_model = (s.GEMINI_MODEL or "gemini-flash-lite-latest").strip()
    if primary_model.startswith("models/"):
        primary_model = primary_model[len("models/"):]

    # Agar asosiy modelda yuklama (503) bo'lsa, navbati bilan sinab ko'riladigan modellar
    candidate_models = [primary_model]
    for alt in ["gemini-flash-lite-latest", "gemini-2.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.8-flash"]:
        if alt not in candidate_models:
            candidate_models.append(alt)

    body = {
        "contents": [{"role": "user", "parts": parts + [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.1,
            "responseMimeType": "application/json",
            "responseSchema": RESPONSE_SCHEMA,
        },
    }
    data_bytes = json.dumps(body).encode("utf-8")
    last_error_msg = ""

    for model_name in candidate_models:
        url = GEMINI_URL.format(model=model_name)
        req = urllib.request.Request(
            url,
            data=data_bytes,
            headers={"Content-Type": "application/json", "x-goog-api-key": s.GEMINI_API_KEY},
            method="POST",
        )

        # Har bir model uchun 2 martadan urinish (503 bo'lsa kutib qayta yuboradi)
        for attempt in range(1, 3):
            try:
                logger.info("Gemini so'rovi: model=%s, urinish=%d", model_name, attempt)
                with _opener().open(req, timeout=REQUEST_TIMEOUT_SEC) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                return _parse_gemini_payload(payload)

            except urllib.error.HTTPError as e:
                detail = ""
                try:
                    detail = json.loads(e.read().decode("utf-8")).get("error", {}).get("message", "")
                except Exception:
                    pass

                logger.warning("Gemini HTTP %s (%s, urinish %d): %s", e.code, model_name, attempt, detail[:250])

                if e.code in (401, 403):
                    raise AiImportError("Gemini kaliti yaroqsiz yoki bu hududda ruxsat yo'q (GEMINI_API_KEY ni tekshiring)", 502)
                if e.code == 400:
                    raise AiImportError(f"Gemini so'rovni qabul qilmadi: {detail[:200] or 'fayl juda katta yoki noto‘g‘ri'}", 502)

                # 503 (Yuklama/Bandlik) yoki 429 bo'lsa — kutib qayta urinadi
                if e.code in (503, 429):
                    last_error_msg = detail or f"Google serveri band ({e.code})"
                    time.sleep(2.5 * attempt)
                    continue

                last_error_msg = f"Gemini xatosi ({e.code}): {detail[:150]}"
                break

            except (urllib.error.URLError, socket.timeout, TimeoutError) as e:
                logger.warning("Gemini ulanish xatosi (%s): %s", model_name, e)
                last_error_msg = "Gemini serveriga ulanish uzildi"
                time.sleep(2)
                continue

    raise AiImportError(
        f"Google serveri ayni daqiqada band ({last_error_msg[:120]}). Iltimos, 20–30 soniyadan so'ng 'Qayta urinish' tugmasini bosing.",
        502,
    )


# ═══════════════ Qoralamani tozalash va tekshirish ═══════════════
def normalize_draft(raw: dict) -> ReglamentDraft:
    """Gemini javobini qat'iy tuzilmaga keltiradi, ruxsat etilmagan davriyliklarni ajratadi."""
    if not isinstance(raw, dict):
        raise AiImportError("AI javobi tuzilmasi noto'g'ri", 502)
    warnings = [str(w)[:500] for w in (raw.get("warnings") or []) if str(w).strip()][:50]
    sections: list[DraftSection] = []
    for sd in raw.get("sections") or []:
        if not isinstance(sd, dict):
            continue
        works = []
        for wd in sd.get("works") or []:
            if not isinstance(wd, dict):
                continue
            wd = dict(wd)
            wd["parts"] = [p for p in (wd.get("parts") or []) if isinstance(p, dict) and str(p.get("name") or "").strip()]
            try:
                works.append(DraftWork.model_validate(wd))
            except ValidationError:
                warnings.append(f"Tushunarsiz ish qatori tashlab ketildi: {str(wd.get('name'))[:80]}")
        try:
            sec = DraftSection.model_validate({**sd, "works": []})
        except ValidationError:
            continue
        sec.works = works
        sections.append(sec)

    # Bir xil (tur, soat) bo'limlarni birlashtiramiz
    merged: dict[tuple[str, int], DraftSection] = {}
    for sec in sections:
        key = (sec.section_type, sec.hour)
        if key in merged:
            merged[key].works.extend(sec.works)
        else:
            merged[key] = sec
    out = sorted(merged.values(), key=lambda x: (x.section_type != "initial", x.hour))
    for sec in out:
        if not sec.title:
            sec.title = f"TXK-{sec.hour}"
    try:
        return ReglamentDraft(cycle_hours=raw.get("cycle_hours"), sections=out, warnings=warnings)
    except ValidationError as e:
        raise AiImportError(f"AI javobini tekshirib bo'lmadi: {e.errors()[0].get('msg')}", 502)


def draft_problems(draft: ReglamentDraft) -> list[str]:
    """Saqlashga to'sqinlik qiladigan xatolar (davriylik, sig'im)."""
    problems: list[str] = []
    for sec in draft.sections:
        included = [w for w in sec.works if w.include]
        if not included:
            continue
        err = interval_error(sec.hour) or capacity_error(sec.hour, len(included))
        if err:
            problems.append(err)
    return problems


def _n(s) -> str:
    import unicodedata
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", str(s or "")).lower()).strip()


def preview_draft(db: Session, manufacturer: str, model: str, draft: ReglamentDraft) -> dict:
    """
    Qoralamani bazadagi reglament bilan solishtiradi (yozmaydi).
    Har bir ish uchun: new — yangi qo'shiladi; same — bazada xuddi shunday bor;
    changed — bazada bor, lekin qiymatlari farq qiladi.
    """
    reg = find_reglament(db, manufacturer, model)
    existing: dict[tuple[str, int], dict[str, object]] = {}
    if reg:
        for sec in db.query(ReglamentSection).filter(ReglamentSection.reglament_id == reg.id).all():
            st = getattr(sec.section_type, "value", sec.section_type)
            existing[(st, sec.hour)] = {_n(w.name): w for w in sec.works if w.is_active}

    sections_out = []
    totals = {"new": 0, "same": 0, "changed": 0, "skipped": 0}
    for sec in draft.sections:
        ex = existing.get((sec.section_type, sec.hour))
        works_out = []
        for w in sec.works:
            status, diffs = "new", []
            if not w.include:
                status = "skipped"
            elif ex is not None and _n(w.name) in ex:
                old = ex[_n(w.name)]
                old_wt = getattr(old.work_type, "value", old.work_type)
                if old_wt != w.work_type:
                    diffs.append(f"tur: {old_wt} → {w.work_type}")
                if round(float(old.norm_hours or 0), 3) != round(float(w.norm_hours or 0), 3):
                    diffs.append(f"me'yor: {old.norm_hours} → {w.norm_hours}")
                if (old.description or None) != (w.description or None) and w.description:
                    diffs.append("tavsif")
                status = "changed" if diffs else "same"
            totals[status] += 1
            works_out.append({"status": status, "diffs": diffs})
        err = interval_error(sec.hour)
        sections_out.append({
            "section_exists": ex is not None,
            "error": err or capacity_error(sec.hour, len([w for w in sec.works if w.include])),
            "works": works_out,
        })
    return {
        "reglament_id": reg.id if reg else None,
        "reglament_exists": reg is not None,
        "sections": sections_out,
        "totals": totals,
        "problems": draft_problems(draft),
    }


def draft_to_sections_data(draft: ReglamentDraft) -> list[dict]:
    """Qoralama -> reglament_import._import_model kutadigan SECTIONS_DATA."""
    from app.models import WorkType
    out = []
    for sec in draft.sections:
        works = [w for w in sec.works if w.include]
        if not works:
            continue
        stype = SectionType(sec.section_type)
        out.append({
            "txk_type": f"TXK-{sec.hour}" if stype == SectionType.RECURRING else f"TXK-{sec.hour}-Dastlabki",
            "hour": sec.hour,
            "title": sec.title or f"TXK-{sec.hour}",
            "section_type": stype,
            "sort_order": sec.hour,
            "works": [{
                "item_number": w.item_number,
                "name": w.name,
                "work_type": WorkType(w.work_type),
                "norm_hours": w.norm_hours,
                "description": w.description,
                "parts": [p.model_dump() for p in w.parts],
            } for w in works],
        })
    return out