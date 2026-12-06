"""
Texnika, reglament va moy-filtrlardagi MARKA/MODEL nomlarini bir xil qilish va
har bir texnikani o'z modelining reglamentiga bog'lash.

Nima qiladi:
  1. Bir xil modelning turli yozilishlarini (BelAZ/БелАЗ, CAT/САТ, "-D10 T2"/D10T2,
     L-150/L150, 7555В/7555B ...) BITTA ko'rinishga keltiradi:
       - model nomi: shu modelning faol reglamentidagi yozilishi (bo'lmasa — texnikadagi);
       - marka: yagona yozilish (app/core/model_key.py: BRAND_ALIASES).
     Texnikalar, faol reglamentlar va model darajasidagi moy-filtrlar yangilanadi.
  2. Bir modelga bir nechta FAOL reglament bo'lsa — ishlari eng ko'pi qoladi, qolganlari nofaol.
  3. Har bir faol texnikani model kaliti bo'yicha reglamentiga bog'laydi.

Ishlatish (backend papkasidan):
    myenv\\Scripts\\python.exe scripts\\fix_reglament_models.py           # faqat ko'rsatadi
    myenv\\Scripts\\python.exe scripts\\fix_reglament_models.py --apply   # bazaga yozadi
⚠️ --apply dan oldin bazaning zaxira nusxasini oling.
"""
import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.model_key import canonical_brand, canonical_model, model_key  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import Machine, MachineConsumable, Reglament, ReglamentSection, ReglamentWork  # noqa: E402


def active_works(db, reglament_id: int) -> int:
    return (
        db.query(ReglamentWork)
        .join(ReglamentSection, ReglamentSection.id == ReglamentWork.section_id)
        .filter(ReglamentSection.reglament_id == reglament_id, ReglamentWork.is_active == True)  # noqa: E712
        .count()
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    db = SessionLocal()
    changes: list[str] = []
    try:
        # ── 1. Faol reglamentlar: bitta model — bitta reglament ──
        regs_by_key: dict[str, list[Reglament]] = collections.defaultdict(list)
        for r in db.query(Reglament).filter(Reglament.is_active == True).all():  # noqa: E712
            k = model_key(r.manufacturer, r.model)
            if k:
                regs_by_key[k].append(r)

        main_reg: dict[str, Reglament] = {}
        for k, regs in regs_by_key.items():
            regs.sort(key=lambda r: (-active_works(db, r.id), r.id))
            main_reg[k] = regs[0]
            for dup in regs[1:]:
                dup.is_active = False
                changes.append(f"[REGLAMENT] #{dup.id} {dup.manufacturer} {dup.model}: dublikat -> nofaol (asosiysi #{regs[0].id})")

        # ── 2. Har bir kalit uchun yagona yozilish ──
        machines = db.query(Machine).filter(Machine.is_active == True).all()  # noqa: E712
        machine_spellings: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
        for m in machines:
            k = model_key(m.manufacturer, m.model)
            if k:
                machine_spellings[k][canonical_model(m.model)] += 1

        def display(k: str, brand_src: str | None, model_src: str | None) -> tuple[str, str]:
            r = main_reg.get(k)
            if r:
                return canonical_brand(r.manufacturer), canonical_model(r.model)
            if machine_spellings.get(k):
                return canonical_brand(brand_src), machine_spellings[k].most_common(1)[0][0]
            return canonical_brand(brand_src), canonical_model(model_src)

        for k, r in main_reg.items():
            b, mdl = display(k, r.manufacturer, r.model)
            if (r.manufacturer, r.model) != (b, mdl):
                changes.append(f"[REGLAMENT] #{r.id}: '{r.manufacturer} {r.model}' -> '{b} {mdl}'")
                r.manufacturer, r.model = b, mdl

        # ── 3. Texnikalar: nom + reglament bog'lanishi ──
        renamed = collections.Counter()
        linked = collections.Counter()
        for m in machines:
            k = model_key(m.manufacturer, m.model)
            if not k:
                continue
            b, mdl = display(k, m.manufacturer, m.model)
            if (m.manufacturer, m.model) != (b, mdl):
                renamed[f"'{m.manufacturer} {m.model}' -> '{b} {mdl}'"] += 1
                m.manufacturer, m.model = b, mdl
            r = main_reg.get(k)
            new_id = r.id if r else None
            if m.reglament_id != new_id:
                linked[f"{b} {mdl}: reglament {m.reglament_id or '-'} -> {new_id or '-'}"] += 1
                m.reglament_id = new_id
        changes += [f"[TEXNIKA] {t} ({n} ta)" for t, n in sorted(renamed.items())]
        changes += [f"[BOG'LANISH] {t} ({n} ta)" for t, n in sorted(linked.items())]

        # ── 4. Moy-filtrlar (model darajasidagi va texnikaga bog'langan yozuvlar) ──
        cons = collections.Counter()
        for c in db.query(MachineConsumable).filter(MachineConsumable.model.isnot(None)).all():
            k = model_key(c.manufacturer, c.model)
            if not k:
                continue
            b, mdl = display(k, c.manufacturer, c.model)
            if (c.manufacturer, c.model) != (b, mdl):
                cons[f"'{c.manufacturer} {c.model}' -> '{b} {mdl}'"] += 1
                c.manufacturer, c.model = b, mdl
        changes += [f"[MOY-FILTR] {t} ({n} ta)" for t, n in sorted(cons.items())]

        for line in changes:
            print(line)
        unlinked = collections.Counter(
            f"{m.manufacturer} {m.model}" for m in machines if m.reglament_id is None
        )
        print(f"\nJami o'zgarish qatorlari: {len(changes)}")
        print(f"Reglamenti hali kiritilmagan modellar ({len(unlinked)} ta, {sum(unlinked.values())} texnika):")
        for name, n in sorted(unlinked.items()):
            print(f"   - {name} ({n} ta)")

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
