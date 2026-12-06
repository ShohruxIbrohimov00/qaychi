# app/services/reglament_import.py
"""
Reglament va materiallarni fayldan (import_*.py) bazaga yuklashning YAGONA mantiqi.

import_*.py fayllarida endi faqat MA'LUMOT qoladi (MANUFACTURER, MODEL/MODELS_LIST,
CYCLE_HOURS, SECTIONS_DATA) va oxirida:

    if __name__ == "__main__":
        run_import(MANUFACTURER, [MODEL], SECTIONS_DATA, CYCLE_HOURS)

Qoidalar (tizimning qolgan qismi bilan bir xil):
  * Bitta marka/model — bitta reglament (app/services/reglament_link.py: ensure_reglament).
    Marka/model yozilishi farq qilsa ham (БелАЗ/BelAZ, 7555В/7555B) o'sha reglament topiladi.
  * Bo'lim (reglament × tur × soat) takrorlanmaydi.
  * Ish nomi bo'yicha topiladi: MAVJUD ishlar sukut bo'yicha O'ZGARTIRILMAYDI (interfeysda
    qilingan tahrirlar, me'yor-soatlar saqlanadi). Faqat yangi ishlar qo'shiladi.
    --update berilsa, mavjud ishlar fayldagi qiymatlarga keltiriladi (har bir o'zgarish tarixga yoziladi).
  * Materiallar katalogga (consumables) NOMI bo'yicha bir marta yoziladi, modelga (consumable_models) shu bo'lim
    davriyligi bilan biriktiriladi; texnikalar uchun nusxa YARATILMAYDI.
  * Shu modeldagi barcha texnikalar reglamentga avtomatik bog'lanadi.

Buyruq qatori:
    myenv\\Scripts\\python.exe import_HD465.py              # bazaga yozadi (yangi ishlarni qo'shadi)
    myenv\\Scripts\\python.exe import_HD465.py --dry-run    # faqat ko'rsatadi
    myenv\\Scripts\\python.exe import_HD465.py --update     # mavjud ishlarni ham fayldagidek yangilaydi
"""
from __future__ import annotations

import re
import sys
import unicodedata

from app.core.utils import now_tashkent
from app.database import SessionLocal
from app.models import (
    PartItem, Reglament, ReglamentSection, ReglamentWork, ReglamentWorkHistory, SectionType,
)
from app.services.consumables import ensure_link, get_or_create_by_name
from app.services.reglament_link import ensure_reglament, link_machines_of

IMPORT_USER = "Import (fayldan)"
_WORK_FIELDS = ("work_type", "norm_hours", "description")


def _n(s) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", str(s or "")).lower()).strip()


def _section_type(v) -> SectionType:
    return v if isinstance(v, SectionType) else SectionType(str(v).lower())


def _free_item_number(section: ReglamentSection, wanted: str | None) -> str:
    """Fayldagi punkt raqami bo'sh bo'lsa — o'sha, aks holda bo'limdagi eng katta raqamdan keyingisi."""
    taken = {str(w.item_number) for w in section.works}
    if wanted and str(wanted) not in taken:
        return str(wanted)
    nums = [int(x) for x in taken if str(x).isdigit()]
    n = (max(nums) if nums else 0) + 1
    while str(n) in taken:
        n += 1
    return str(n)


def _sync_parts(db, work: ReglamentWork, parts: list[dict], reglament: Reglament, hour: int) -> int:
    """Ishning materiallarini fayldagi ro'yxatga keltiradi (katalog + model bog'lanishi bilan)."""
    for old in list(work.parts):
        db.delete(old)
    db.flush()
    for p in parts or []:
        name = (p.get("name") or "").strip()
        if not name:
            continue
        # Qism NOMI bo'yicha topiladi: fayldagi "brand" aslida texnika markasi, shuning uchun
        # brend/katalog raqami katalogga yozilmaydi (ular interfeysda qo'lda to'ldiriladi).
        item = get_or_create_by_name(
            db, name=name, consumable_type=p.get("consumable_type") or "other", unit=p.get("unit") or "dona",
        )
        qty = float(p.get("quantity") or 1)
        db.add(PartItem(
            work_id=work.id, consumable_id=item.id, name=item.name,
            part_number=item.part_number, quantity=qty, unit=item.unit,
        ))
        ensure_link(db, item, reglament.manufacturer, reglament.model, hour, qty)
    return len(parts or [])


def _import_model(db, manufacturer: str, model: str, sections_data: list[dict], cycle_hours: int, update: bool,
                  actor: str = IMPORT_USER, source: str = "Fayldan") -> dict:
    now = now_tashkent()
    stats = {"sections_new": 0, "works_new": 0, "works_updated": 0, "works_kept": 0, "parts": 0}

    reglament, created = ensure_reglament(db, manufacturer, model)
    if cycle_hours and (created or update or not reglament.cycle_hours):
        reglament.cycle_hours = int(cycle_hours)
    stats["reglament"] = f"#{reglament.id} {reglament.manufacturer} {reglament.model}" + (" (yangi)" if created else "")

    for sd in sections_data:
        stype, hour = _section_type(sd["section_type"]), int(sd["hour"])
        section = db.query(ReglamentSection).filter(
            ReglamentSection.reglament_id == reglament.id,
            ReglamentSection.section_type == stype,
            ReglamentSection.hour == hour,
        ).first()
        if not section:
            section = ReglamentSection(
                reglament_id=reglament.id, txk_type=sd.get("txk_type") or f"TXK-{hour}", hour=hour,
                title=sd.get("title") or f"TXK-{hour}", section_type=stype, sort_order=sd.get("sort_order") or hour,
            )
            db.add(section)
            db.flush()
            stats["sections_new"] += 1
        elif update:
            section.title = sd.get("title") or section.title
            section.txk_type = sd.get("txk_type") or section.txk_type

        by_name = {_n(w.name): w for w in section.works if w.is_active}
        for wd in sd.get("works", []):
            existing = by_name.get(_n(wd["name"]))
            if existing is None:
                number = _free_item_number(section, wd.get("item_number"))
                w = ReglamentWork(
                    section_id=section.id, item_number=number,
                    sort_order=int(number) if number.isdigit() else 0,
                    name=wd["name"].strip(), work_type=wd["work_type"], unit=wd.get("unit") or "soat",
                    norm_hours=float(wd.get("norm_hours") or 0), description=wd.get("description"),
                    is_active=True,
                )
                db.add(w)
                db.flush()
                section.works.append(w)
                by_name[_n(w.name)] = w
                db.add(ReglamentWorkHistory(
                    work_id=w.id, action="created", changed_by_name=actor,
                    reason=f"{source} import qilindi", changed_at=now,
                ))
                stats["parts"] += _sync_parts(db, w, wd.get("parts"), reglament, hour)
                stats["works_new"] += 1
                continue

            if not update:
                stats["works_kept"] += 1
                continue

            changed = False
            for f in _WORK_FIELDS:
                new = wd.get(f)
                if f == "norm_hours":
                    new = float(new or 0)
                old = getattr(existing, f)
                if new is not None and old != new:
                    db.add(ReglamentWorkHistory(
                        work_id=existing.id, action="updated", field_name=f,
                        old_value=None if old is None else str(getattr(old, "value", old)),
                        new_value=str(getattr(new, "value", new)),
                        changed_by_name=actor, reason=f"{source} qayta import (yangilash)", changed_at=now,
                    ))
                    setattr(existing, f, new)
                    changed = True
            stats["parts"] += _sync_parts(db, existing, wd.get("parts"), reglament, hour)
            stats["works_updated" if changed else "works_kept"] += 1

    stats["machines_linked"] = link_machines_of(db, reglament)
    return stats


def run_import(manufacturer: str, models: list[str], sections_data: list[dict], cycle_hours: int = 0,
               argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    dry_run = "--dry-run" in args
    update = "--update" in args

    db = SessionLocal()
    try:
        mode = "DRY-RUN (bazaga yozilmaydi)" if dry_run else ("YANGILASH (--update)" if update else "faqat yangi ishlar")
        print(f"🚀 Import: {manufacturer} {', '.join(models)} — {mode}")
        for model in models:
            s = _import_model(db, manufacturer, model, sections_data, cycle_hours, update)
            print(
                f"   • {s['reglament']}: yangi bo'lim {s['sections_new']}, yangi ish {s['works_new']}, "
                f"yangilangan {s['works_updated']}, o'zgarmagan {s['works_kept']}, "
                f"material qatorlari {s['parts']}, bog'langan texnika {s['machines_linked']}"
            )
        if dry_run:
            db.rollback()
            print("ℹ️ Dry-run: hech narsa yozilmadi.")
        else:
            db.commit()
            print("✅ Import yakunlandi.")
    except Exception:
        db.rollback()
        print("❌ Import xatosi — bazaga hech narsa yozilmadi.")
        raise
    finally:
        db.close()
