"""
Eski machine_consumables jadvalidan (har bir texnikaga nusxalangan, takrorlangan yozuvlar)
yangi tuzilmaga ko'chirish:

  * consumables        — katalog: har bir qism NOMI bo'yicha BIR MARTA (brend/raqam keyin qo'lda);
  * consumable_models  — qism × model × davriylik (miqdori bilan), takrorlarsiz;
  * part_items.consumable_id — reglament punktidagi material katalogdagi qismga ulanadi.

Eski jadval O'CHIRILMAYDI (arxiv sifatida qoladi) — kerak bo'lsa solishtirish mumkin.
Skriptni qayta ishga tushirish xavfsiz (takroran qo'shmaydi).

Ishlatish (backend papkasidan, avval: myenv\\Scripts\\alembic.exe upgrade head):
    myenv\\Scripts\\python.exe scripts\\migrate_consumables.py           # faqat ko'rsatadi
    myenv\\Scripts\\python.exe scripts\\migrate_consumables.py --apply   # bazaga yozadi
"""
import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import joinedload  # noqa: E402

from app.core.model_key import model_key  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import (  # noqa: E402
    Consumable, ConsumableModel, Machine, MachineConsumable, PartItem, ReglamentSection, ReglamentWork,
)
from app.services.consumables import (  # noqa: E402
    ensure_link, get_or_create_by_name, make_dedupe_key, resolve_part_consumable,
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    db = SessionLocal()
    try:
        before_items = db.query(Consumable).count()
        before_links = db.query(ConsumableModel).count()
        machines = {m.id: m for m in db.query(Machine).all()}

        rows = db.query(MachineConsumable).order_by(MachineConsumable.machine_id.isnot(None), MachineConsumable.id).all()
        # Model darajasidagi yozuvlar birinchi (machine_id NULL), keyin texnika nusxalari

        # Har bir qism uchun eng ko'p ishlatilgan o'lchov birligi
        units: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
        for r in rows:
            units[make_dedupe_key(r.name, r.consumable_type, r.brand, r.part_number)][r.unit or "dona"] += 1

        skipped = 0
        for r in rows:
            manufacturer, model = r.manufacturer, r.model
            if (not model) and r.machine_id and r.machine_id in machines:
                manufacturer, model = machines[r.machine_id].manufacturer, machines[r.machine_id].model
            if not (r.name or "").strip() or not model_key(manufacturer, model) or not r.interval_hours:
                skipped += 1
                continue
            key = make_dedupe_key(r.name, r.consumable_type, r.brand, r.part_number)
            # Nom bo'yicha: eski jadvaldagi "brand" — texnika markasi, qismni ajratmaydi
            item = get_or_create_by_name(
                db, name=r.name, consumable_type=r.consumable_type, unit=units[key].most_common(1)[0][0],
            )
            link, created = ensure_link(db, item, manufacturer, model, r.interval_hours)
            if created:
                link.quantity = float(r.quantity or 1)

        # Reglament materiallarini katalogga ulash (+ model × davriylik bog'lanishi)
        parts_linked = parts_free = 0
        parts = (
            db.query(PartItem)
            .options(joinedload(PartItem.work).joinedload(ReglamentWork.section).joinedload(ReglamentSection.reglament))
            .all()
        )
        for p in parts:
            section = p.work.section if p.work else None
            reg = section.reglament if section else None
            if not reg:
                continue
            mk = model_key(reg.manufacturer, reg.model)
            item = resolve_part_consumable(db, {"consumable_id": p.consumable_id, "name": p.name, "part_number": p.part_number}, mk)
            if item:
                p.consumable_id = item.id
                ensure_link(db, item, reg.manufacturer, reg.model, section.hour, p.quantity)
                parts_linked += 1
            else:
                parts_free += 1

        db.flush()
        after_items = db.query(Consumable).count()
        after_links = db.query(ConsumableModel).count()
        models = db.query(ConsumableModel.model_key).distinct().count()

        print(f"Eski jadvaldagi yozuvlar:             {len(rows)} (ko'chirilmagan noto'g'ri qatorlar: {skipped})")
        print(f"Katalog (noyob qismlar):              {before_items} -> {after_items}")
        print(f"Qism × model × davriylik bog'lanishi: {before_links} -> {after_links} ({models} ta model)")
        print(f"Reglament materiallari katalogga ulandi: {parts_linked}, katalogda topilmadi (erkin matn): {parts_free}")

        if args.apply:
            db.commit()
            print("\n✅ Bazaga yozildi. Eski machine_consumables jadvali arxiv sifatida saqlanib qoldi.")
        else:
            db.rollback()
            print("\nℹ️ Dry-run: bazaga hech narsa yozilmadi. Yozish uchun --apply qo'shing.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
