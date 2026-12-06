#!/usr/bin/env python3
# excel_export.py  (backend ildizida: app/ papkasi yonida turadi)
"""
Reglament Excel shablonidan (reglament_shablon.xlsx) bazaga ma'lumot yozish.

Ishlatish:
    python excel_export.py reglament.xlsx --dry-run          # faqat tekshiradi, bazaga yozmaydi
    python excel_export.py reglament.xlsx                    # tekshiradi va bazaga yozadi
    python excel_export.py reglament.xlsx --assign-machines  # + shu marka/modeldagi faol texnikalarga biriktiradi
    python excel_export.py reglament.xlsx --user admin       # tarixga qaysi foydalanuvchi nomidan yozilishi

Qoidalar:
  * Avval HAMMA qatorlar tekshiriladi. Birorta xato bo'lsa — bazaga HECH NARSA yozilmaydi,
    barcha xatolar qator raqami bilan chiqariladi.
  * Davriylik faqat app/core/reglament_rules.py dagi ro'yxatdan; punkt raqami davriylik diapazonida.
  * Bir tranzaksiya: xato bo'lsa to'liq rollback.
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from openpyxl import load_workbook

from app.core.reglament_rules import (
    ALLOWED_INTERVALS, interval_error, item_number_error, item_range, normalize_item_number,
)

# ───────── sozlamalar ─────────
WORK_TYPES = {"check", "lubricate", "replace", "clean", "adjust"}
WORK_TYPE_ALIASES = {
    "tekshirish": "check", "tekshir": "check", "проверить": "check",
    "moylash": "lubricate", "smazka": "lubricate", "смазать": "lubricate",
    "almashtirish": "replace", "almashtir": "replace", "заменить": "replace",
    "tozalash": "clean", "yuvish": "clean", "очистить": "clean", "промыть": "clean",
    "sozlash": "adjust", "rostlash": "adjust", "sozlash/rostlash": "adjust", "регулировать": "adjust",
}
SECTION_TYPES = {
    "takroriy": "recurring", "recurring": "recurring",
    "dastlabki": "initial", "initial": "initial",
}
SECTION_TITLE = {"initial": "Dastlabki TXK-{h}", "recurring": "Takroriy TXK-{h}"}

REGLAMENT_SHEET = "Reglament"
WORKS_SHEET = "Ishlar"
PARTS_SHEET = "Materiallar"


# ───────── ma'lumot tuzilmalari ─────────
@dataclass
class PartRow:
    name: str
    part_number: str | None
    quantity: float
    unit: str


@dataclass
class WorkRow:
    row: int
    hour: int
    section_type: str
    item_number: str
    name: str
    work_type: str
    norm_hours: float
    description: str | None
    safety_code: str | None
    parts: list[PartRow] = field(default_factory=list)


@dataclass
class ParsedReglament:
    title: str
    manufacturer: str
    model: str
    version: str
    works: list[WorkRow]


# ───────── yordamchilar ─────────
def _s(v) -> str:
    return "" if v is None else str(v).strip()


def _num(v):
    """Excel'dan kelgan qiymatni songa aylantiradi ('0,5' ham, 250.0 ham)."""
    if v is None or _s(v) == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(_s(v).replace(",", "."))
    except ValueError:
        return None


def _int_like(v):
    n = _num(v)
    if n is None or n != int(n):
        return None
    return int(n)


def _rows(ws):
    """(qator_raqami, [hujayralar]) — bo'sh qatorlarni tashlab yuboradi, 1-qator sarlavha."""
    for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if any(_s(c) for c in row):
            yield idx, row


# ───────── o'qish va tekshirish (bazasiz) ─────────
def parse_and_validate(path: str) -> tuple[ParsedReglament | None, list[str]]:
    errors: list[str] = []
    wb = load_workbook(path, data_only=True)

    for sheet in (REGLAMENT_SHEET, WORKS_SHEET, PARTS_SHEET):
        if sheet not in wb.sheetnames:
            return None, [f"'{sheet}' varag'i topilmadi. Shablondan foydalaning."]

    # --- Reglament varag'i
    info = {}
    for row in wb[REGLAMENT_SHEET].iter_rows(min_row=2, values_only=True):
        if _s(row[0]):
            info[_s(row[0]).lower()] = _s(row[1])
    title = info.get("sarlavha", "")
    manufacturer = info.get("ishlab_chiqaruvchi", "")
    model = info.get("model", "")
    version = info.get("versiya", "") or "1"
    for key, val in (("sarlavha", title), ("ishlab_chiqaruvchi", manufacturer), ("model", model)):
        if not val:
            errors.append(f"[{REGLAMENT_SHEET}] '{key}' to'ldirilmagan")

    # --- Ishlar
    works: list[WorkRow] = []
    seen: dict[tuple[int, str, str], int] = {}
    for r, row in _rows(wb[WORKS_SHEET]):
        row = list(row) + [None] * 8
        hour = _int_like(row[0])
        sec_raw = _s(row[1]).lower()
        item_raw = _s(row[2])
        name = _s(row[3])
        wt_raw = _s(row[4]).lower()
        norm = _num(row[5])
        desc = _s(row[6]) or None
        safety = _s(row[7]) or None
        loc = f"[{WORKS_SHEET} {r}-qator]"

        ok = True
        if hour is None:
            errors.append(f"{loc} davriylik son bo'lishi kerak (kiritildi: '{_s(row[0])}')"); ok = False
        else:
            e = interval_error(hour)
            if e:
                errors.append(f"{loc} {e}"); ok = False

        section_type = SECTION_TYPES.get(sec_raw)
        if not section_type:
            errors.append(f"{loc} bo'lim_turi 'takroriy' yoki 'dastlabki' bo'lishi kerak (kiritildi: '{_s(row[1])}')"); ok = False

        # Excel butun sonni 250.0 qilib berishi mumkin
        if item_raw.endswith(".0") and item_raw[:-2].isdigit():
            item_raw = item_raw[:-2]
        if ok and hour is not None:
            e = item_number_error(hour, item_raw)
            if e:
                errors.append(f"{loc} {e}"); ok = False
        elif not item_raw:
            errors.append(f"{loc} punkt_raqami bo'sh")

        if not name:
            errors.append(f"{loc} ish_nomi bo'sh"); ok = False

        work_type = wt_raw if wt_raw in WORK_TYPES else WORK_TYPE_ALIASES.get(wt_raw)
        if not work_type:
            errors.append(f"{loc} ish_turi noto'g'ri: '{_s(row[4])}' (check, lubricate, replace, clean, adjust)"); ok = False

        if norm is None or norm < 0:
            errors.append(f"{loc} norma_soat 0 yoki undan katta son bo'lishi kerak (kiritildi: '{_s(row[5])}')"); ok = False

        if not ok:
            continue

        item = normalize_item_number(item_raw)
        key = (hour, section_type, item)
        if key in seen:
            errors.append(f"{loc} takror: {hour} soat / {section_type} / punkt {item} avval {seen[key]}-qatorda ham bor")
            continue
        seen[key] = r
        works.append(WorkRow(r, hour, section_type, item, name, work_type, norm, desc, safety))

    if not works and not any("[Ishlar" in e for e in errors):
        errors.append(f"[{WORKS_SHEET}] bitta ham ish topilmadi")

    # --- Materiallar
    index = {(w.hour, w.section_type, w.item_number): w for w in works}
    for r, row in _rows(wb[PARTS_SHEET]):
        row = list(row) + [None] * 7
        hour = _int_like(row[0])
        section_type = SECTION_TYPES.get(_s(row[1]).lower())
        item_raw = _s(row[2])
        if item_raw.endswith(".0") and item_raw[:-2].isdigit():
            item_raw = item_raw[:-2]
        name = _s(row[3])
        pn = _s(row[4]) or None
        qty = _num(row[5])
        unit = _s(row[6]) or "dona"
        loc = f"[{PARTS_SHEET} {r}-qator]"

        if hour is None or not section_type or not item_raw:
            errors.append(f"{loc} davriylik / bo'lim_turi / punkt_raqami to'liq va to'g'ri to'ldirilmagan"); continue
        w = index.get((hour, section_type, normalize_item_number(item_raw)))
        if w is None:
            # Ishlar varag'ida xato bo'lgani uchun tushib qolgan bo'lishi ham mumkin — alohida xabar
            errors.append(f"{loc} {hour} soat / {section_type} / punkt {item_raw} 'Ishlar' varag'ida (to'g'ri qator sifatida) topilmadi")
            continue
        if not name:
            errors.append(f"{loc} nom bo'sh"); continue
        if qty is None or qty <= 0:
            errors.append(f"{loc} miqdor 0 dan katta son bo'lishi kerak (kiritildi: '{_s(row[5])}')"); continue
        w.parts.append(PartRow(name, pn, qty, unit))

    if errors:
        return None, errors
    return ParsedReglament(title, manufacturer, model, version, works), []


def print_summary(p: ParsedReglament):
    by_sec = defaultdict(list)
    for w in p.works:
        by_sec[(w.section_type, w.hour)].append(w)
    print(f"\nReglament: {p.title}  |  {p.manufacturer} {p.model}  |  versiya {p.version}")
    for (stype, hour), ws in sorted(by_sec.items(), key=lambda x: (x[0][0] != "recurring", x[0][1])):
        lo, hi = item_range(hour)
        parts = sum(len(w.parts) for w in ws)
        total = sum(w.norm_hours for w in ws)
        print(f"  {stype:<9} {hour:>5} soat  | punktlar: {len(ws):>3} (diapazon {lo}-{hi}) | materiallar: {parts:>3} | norma: {total:.2f} soat")
    print(f"Jami: {len(by_sec)} bo'lim, {len(p.works)} punkt, {sum(len(w.parts) for w in p.works)} material\n")


# ───────── bazaga yozish ─────────
def write_to_db(p: ParsedReglament, username: str | None, assign_machines: bool):
    # Lazy import: tekshirish rejimi ilovasiz ham ishlayversin
    from app.database import SessionLocal
    from app.models import (
        Reglament, ReglamentSection, ReglamentWork, PartItem, Machine,
        ReglamentWorkHistory, User, SafetyMeasure,
    )
    from app.core.utils import now_tashkent

    db = SessionLocal()
    try:
        # Tarixga yoziladigan foydalanuvchi
        if username:
            user = db.query(User).filter(User.username == username).first()
            if not user:
                raise SystemExit(f"Foydalanuvchi '{username}' topilmadi")
        else:
            user = next(
                (u for u in db.query(User).all() if getattr(u.role, "value", u.role) == "admin"), None
            )
            if not user:
                raise SystemExit("Admin foydalanuvchi topilmadi. --user bilan ko'rsating.")
        user_name = user.full_name or user.username

        # Dublikat reglament
        exists = db.query(Reglament).filter(
            Reglament.manufacturer == p.manufacturer,
            Reglament.model == p.model,
            Reglament.version == p.version,
        ).first()
        if exists:
            state = "faol" if exists.is_active else "o'chirilgan"
            raise SystemExit(
                f"Bu marka/model/versiya uchun {state} reglament allaqachon bor (id={exists.id}). "
                f"Excel'dagi 'versiya' ni o'zgartiring."
            )

        # Xavfsizlik qoidalari kodi bo'yicha
        codes = {w.safety_code for w in p.works if w.safety_code}
        safety_map = {}
        if codes:
            for sm in db.query(SafetyMeasure).filter(SafetyMeasure.code.in_(codes)).all():
                safety_map[sm.code] = sm.id
            missing = sorted(codes - set(safety_map))
            if missing:
                raise SystemExit(f"Xavfsizlik qoidasi kodlari bazada topilmadi: {', '.join(missing)}")

        now = now_tashkent()
        cycle_hours = max(w.hour for w in p.works)

        r = Reglament(
            title=p.title, manufacturer=p.manufacturer, model=p.model,
            version=p.version, cycle_hours=cycle_hours, is_active=True,
        )
        db.add(r)
        db.flush()

        sections: dict[tuple[str, int], ReglamentSection] = {}
        for w in sorted(p.works, key=lambda x: (x.section_type != "recurring", x.hour, int(x.item_number))):
            key = (w.section_type, w.hour)
            if key not in sections:
                s = ReglamentSection(
                    reglament_id=r.id,
                    txk_type=f"TXK-{w.hour}",
                    hour=w.hour,
                    title=SECTION_TITLE[w.section_type].format(h=w.hour),
                    section_type=w.section_type,
                    sort_order=w.hour,
                )
                db.add(s)
                db.flush()
                sections[key] = s
            s = sections[key]

            work = ReglamentWork(
                section_id=s.id,
                item_number=w.item_number,
                name=w.name,
                work_type=w.work_type,
                unit="soat",
                norm_hours=w.norm_hours,
                description=w.description,
                sort_order=int(w.item_number),
                is_active=True,
                safety_measure_id=safety_map.get(w.safety_code) if w.safety_code else None,
            )
            db.add(work)
            db.flush()

            db.add(ReglamentWorkHistory(
                work_id=work.id, action="created",
                changed_by_id=user.id, changed_by_name=user_name,
                reason="Excel'dan import qilindi", changed_at=now,
            ))
            for part in w.parts:
                db.add(PartItem(
                    work_id=work.id, name=part.name, part_number=part.part_number,
                    quantity=part.quantity, unit=part.unit,
                ))

        assigned = 0
        if assign_machines:
            assigned = db.query(Machine).filter(
                Machine.manufacturer == p.manufacturer,
                Machine.model == p.model,
                Machine.is_active == True,
            ).update({"reglament_id": r.id}, synchronize_session=False)

        db.commit()
        print(f"✅ Yozildi: reglament id={r.id}, {len(sections)} bo'lim, {len(p.works)} punkt"
              + (f", {assigned} ta texnika biriktirildi" if assign_machines else ""))
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


def main():
    ap = argparse.ArgumentParser(description="Reglament Excel faylini bazaga yozish")
    ap.add_argument("file", help="to'ldirilgan .xlsx fayl")
    ap.add_argument("--dry-run", action="store_true", help="faqat tekshirish, bazaga yozmaslik")
    ap.add_argument("--user", help="tarixga yoziladigan foydalanuvchi (username). Default: birinchi admin")
    ap.add_argument("--assign-machines", action="store_true",
                    help="shu marka/modeldagi faol texnikalarni reglamentga biriktirish")
    args = ap.parse_args()

    if not Path(args.file).exists():
        sys.exit(f"Fayl topilmadi: {args.file}")

    parsed, errors = parse_and_validate(args.file)
    if errors:
        print(f"❌ {len(errors)} ta xato topildi — bazaga hech narsa yozilmadi:\n")
        for e in errors:
            print("  •", e)
        sys.exit(1)

    print_summary(parsed)
    if args.dry_run:
        print("Dry-run: tekshiruv muvaffaqiyatli, bazaga yozilmadi.")
        return
    write_to_db(parsed, args.user, args.assign_machines)


if __name__ == "__main__":
    main()