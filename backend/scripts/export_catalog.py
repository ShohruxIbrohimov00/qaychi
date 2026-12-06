"""
Reglamentlar, ehtiyot qismlar katalogi, xavfsizlik qoidalari va sabablarni BITTA JSON faylga eksport qilish
(boshqa bazaga — masalan serverga — scripts/import_catalog.py bilan ko'chirish uchun).

Faqat MA'LUMOTNOMA (katalog) eksport qilinadi: foydalanuvchilar, ishchilar, texnikalar, topshiriqlar EMAS.
Faqat faol reglamentlar va faol ishlar olinadi.

Ishlatish (backend papkasidan):
    myenv\\Scripts\\python.exe scripts\\export_catalog.py                       # -> ..\\deploy\\catalog_export.json
    myenv\\Scripts\\python.exe scripts\\export_catalog.py --out D:\\fayl.json
"""
import argparse
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal  # noqa: E402
from app.models import (  # noqa: E402
    Consumable, ConsumableModel, Reglament, SafetyMeasure, WorkReason,
)


def ev(v):
    return getattr(v, "value", v)


def main() -> int:
    ap = argparse.ArgumentParser()
    default_out = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                               "deploy", "catalog_export.json")
    ap.add_argument("--out", default=default_out)
    args = ap.parse_args()

    db = SessionLocal()
    try:
        safety = [{
            "key": s.id, "code": s.code, "title": s.title, "description": s.description,
            "content": s.content, "hazard_group": s.hazard_group or 2, "is_active": bool(s.is_active),
        } for s in db.query(SafetyMeasure).order_by(SafetyMeasure.id).all()]

        reasons = [{
            "category": ev(r.category), "kind": ev(r.kind), "name": r.name,
            "sort_order": r.sort_order or 0, "is_active": bool(r.is_active),
        } for r in db.query(WorkReason).order_by(WorkReason.id).all()]

        consumables = [{
            "key": c.id, "name": c.name, "consumable_type": c.consumable_type, "brand": c.brand,
            "part_number": c.part_number, "unit": c.unit, "is_active": bool(c.is_active),
        } for c in db.query(Consumable).order_by(Consumable.id).all()]

        links = [{
            "consumable_key": m.consumable_id, "manufacturer": m.manufacturer, "model": m.model,
            "model_key": m.model_key, "quantity": m.quantity, "interval_hours": m.interval_hours,
        } for m in db.query(ConsumableModel).order_by(ConsumableModel.id).all()]

        regs = []
        works_total = 0
        for r in db.query(Reglament).filter(Reglament.is_active == True).order_by(Reglament.id).all():  # noqa: E712
            sections = []
            for s in sorted(r.sections, key=lambda x: (x.sort_order or 0, x.hour)):
                works = []
                for w in sorted((w for w in s.works if w.is_active), key=lambda x: (x.sort_order or 0, x.id)):
                    works.append({
                        "item_number": w.item_number, "name": w.name, "work_type": ev(w.work_type),
                        "unit": w.unit, "norm_hours": w.norm_hours, "description": w.description,
                        "reference_page": w.reference_page, "sort_order": w.sort_order or 0,
                        "safety_key": w.safety_measure_id,
                        "parts": [{
                            "consumable_key": p.consumable_id, "name": p.name, "part_number": p.part_number,
                            "quantity": p.quantity, "unit": p.unit,
                        } for p in w.parts],
                    })
                works_total += len(works)
                sections.append({
                    "txk_type": s.txk_type, "hour": s.hour, "title": s.title,
                    "section_type": ev(s.section_type), "sort_order": s.sort_order or 0, "works": works,
                })
            regs.append({
                "manufacturer": r.manufacturer, "model": r.model, "title": r.title, "version": r.version,
                "cycle_hours": r.cycle_hours or 0, "sections": sections,
            })

        data = {
            "format": "jurnal-catalog/1",
            "exported_at": dt.datetime.now().isoformat(timespec="seconds"),
            "safety_measures": safety, "work_reasons": reasons,
            "consumables": consumables, "consumable_models": links, "reglaments": regs,
        }
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1, default=str)
        print(f"✅ Eksport: {args.out}")
        print(f"   reglament {len(regs)}, ish {works_total}, ehtiyot qism {len(consumables)}, "
              f"model bog'lanishi {len(links)}, xavfsizlik qoidasi {len(safety)}, sabab {len(reasons)}")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
