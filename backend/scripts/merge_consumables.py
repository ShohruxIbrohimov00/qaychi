"""
Katalogdagi BIR XIL NOMLI ehtiyot qismlarni bittaga birlashtirish.

Sabab: import fayllaridagi "brand" maydoniga ehtiyot qism brendi emas, TEXNIKA markasi
(CAT, Komatsu, БелАЗ ...) yozilgan edi. Natijada bitta qism ("Пластичная смазка") har bir
marka uchun alohida yozuvga bo'linib ketgan.

Nima qiladi:
  1. Nomi bir xil (katta-kichik harf va bo'shliqlar farqi hisobga olinmaydi) qismlar bittaga
     birlashtiriladi; qoladigani — eng ko'p ishlatilgani.
  2. Ularning model bog'lanishlari va reglament materiallari qoladigan qismga o'tkaziladi
     (bir xil model + davriylik takrorlanmaydi).
  3. BARCHA qismlarda brend tozalanadi (unda texnika markasi yozilgan edi) — haqiqiy brend
     interfeysda (Ehtiyot qismlar → Tahrirlash) qo'lda kiritiladi. Qo'lda kiritilgan katalog
     raqamlari saqlanib qoladi.

Ishlatish (backend papkasidan):
    myenv\\Scripts\\python.exe scripts\\merge_consumables.py           # faqat ko'rsatadi
    myenv\\Scripts\\python.exe scripts\\merge_consumables.py --apply   # bazaga yozadi
"""
import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal  # noqa: E402
from app.models import Consumable, ConsumableModel, PartItem  # noqa: E402
from app.services.consumables import _n, make_dedupe_key  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    db = SessionLocal()
    try:
        items = db.query(Consumable).order_by(Consumable.id).all()
        before = len(items)
        usage = collections.Counter()
        for (cid,) in db.query(PartItem.consumable_id).filter(PartItem.consumable_id.isnot(None)):
            usage[cid] += 1
        for (cid,) in db.query(ConsumableModel.consumable_id):
            usage[cid] += 1

        groups: dict[str, list[Consumable]] = collections.defaultdict(list)
        for it in items:
            groups[_n(it.name)].append(it)

        kept_pn = []
        merged_items = moved_links = dropped_links = moved_parts = 0

        for name_key, group in groups.items():
            group.sort(key=lambda c: (-usage[c.id], c.id))
            keeper, others = group[0], group[1:]
            units = collections.Counter(c.unit for c in group)
            keeper.unit = units.most_common(1)[0][0]
            keeper.is_active = any(c.is_active for c in group)
            pns = [c.part_number for c in group if c.part_number]
            keeper.part_number = keeper.part_number or (pns[0] if pns else None)
            if keeper.part_number:
                kept_pn.append((keeper.name, keeper.part_number))

            existing = {(l.model_key, l.interval_hours): l for l in keeper.model_links}
            for other in others:
                for link in list(other.model_links):
                    k = (link.model_key, link.interval_hours)
                    if k in existing:
                        existing[k].quantity = max(existing[k].quantity or 0, link.quantity or 0)
                        db.delete(link)
                        dropped_links += 1
                    else:
                        other.model_links.remove(link)
                        link.consumable_id = keeper.id
                        keeper.model_links.append(link)
                        existing[k] = link
                        moved_links += 1
                for p in db.query(PartItem).filter(PartItem.consumable_id == other.id).all():
                    p.consumable_id = keeper.id
                    moved_parts += 1
                db.delete(other)
                merged_items += 1
            if others:
                print(f"  • '{keeper.name}': {len(group)} ta yozuv -> 1 (ID #{keeper.id})")

        db.flush()
        # Brendni tozalash + takrorlanmaslik kalitini qayta hisoblash
        for it in db.query(Consumable).all():
            it.brand = None
            it.dedupe_key = f"~tmp-{it.id}"
        db.flush()
        for it in db.query(Consumable).all():
            it.dedupe_key = make_dedupe_key(it.name, it.consumable_type, None, it.part_number)
        for p in db.query(PartItem).filter(PartItem.consumable_id.isnot(None)).all():
            if p.consumable:
                p.name, p.part_number = p.consumable.name, p.consumable.part_number
        db.flush()

        after = db.query(Consumable).count()
        print(f"\nKatalog: {before} -> {after} ta qism (birlashtirildi: {merged_items})")
        print(f"Model bog'lanishlari: ko'chirildi {moved_links}, takror bo'lgani olib tashlandi {dropped_links}")
        print(f"Reglament materiallari qayta ulandi: {moved_parts}")
        if kept_pn:
            print("Saqlab qolingan katalog raqamlari:")
            for name, pn in kept_pn:
                print(f"   - {name}: {pn}")

        if args.apply:
            db.commit()
            print("\n✅ Bazaga yozildi.")
        else:
            db.rollback()
            print("\nℹ️ Dry-run: bazaga hech narsa yozilmadi. Yozish uchun --apply qo'shing.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
