"""
Texnikalarning TXK holatini hisoblagich bo'yicha jadvalga keltirish (app/services/txk_cycle.py).

Eski mantiq keyingi TXK ni joriy moto-soatdan yoki "oxirgi + 250" dan hisoblagan va TXK turini
qattiq formula (250/500/1000/2000) bilan aniqlagan. Bu skript oxirgi qayd etilgan TXK
(soati + turi) dan qayta hisoblaydi:

    oxirgi TXK nuqtasi = shu turdagi, soatga mos hisoblagich nuqtasi (250 ga karrali)
    keyingi TXK        = undan keyingi birinchi nuqta, turi — reglamentdan

Oxirgi TXK yo'q, lekin keyingi TXK yozilgan texnikalarda keyingi TXK tozalanadi — ular
hisoblagich bo'yicha avtomatik taxmin qilinadi (Motochas nazoratida oxirgi TXK ni kiritish tavsiya).

Ishlatish (backend papkasidan):
    myenv\\Scripts\\python.exe scripts\\normalize_txk_cycles.py           # faqat ko'rsatadi
    myenv\\Scripts\\python.exe scripts\\normalize_txk_cycles.py --apply   # bazaga yozadi
⚠️ --apply dan oldin bazaning zaxira nusxasini oling.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import selectinload  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.models import Machine, Reglament  # noqa: E402
from app.services.txk_cycle import _set_last, schedule_for, served_point  # noqa: E402

FIELDS = ("last_txk_type", "next_txk_type", "next_txk_hours")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="bazaga yozish")
    args = ap.parse_args()

    db = SessionLocal()
    try:
        machines = (
            db.query(Machine)
            .options(selectinload(Machine.reglament).selectinload(Reglament.sections))
            .filter(Machine.is_active == True)  # noqa: E712
            .order_by(Machine.garage_number)
            .all()
        )
        changed, cleared = 0, 0
        for m in machines:
            if m.last_txk_hours is None:
                if m.next_txk_hours is not None:
                    cleared += 1
                    print(f"#{m.garage_number:<8} oxirgi TXK yo'q: keyingi {m.next_txk_type} @ {m.next_txk_hours} "
                          f"tozalanadi -> hisoblagich bo'yicha taxmin (moto={m.moto_hours:g})")
                    m.next_txk_hours = None
                    m.next_txk_type = None
                continue
            sched = schedule_for(m)
            before = tuple(getattr(m, f) for f in FIELDS)
            point = served_point(sched, m.last_txk_type, m.last_txk_hours)
            ttype = m.last_txk_type if m.last_txk_type in sched.grid.values() else sched.point_type(point)
            _set_last(m, sched, point, m.last_txk_hours, m.last_txk_date, ttype)
            after = tuple(getattr(m, f) for f in FIELDS)
            if before != after:
                changed += 1
                late = " ⚠️ KECHIKKAN" if m.moto_hours >= m.next_txk_hours else ""
                print(f"#{m.garage_number:<8} moto={m.moto_hours:g}  oxirgi {m.last_txk_type} @ {m.last_txk_hours:g} (nuqta {point})")
                print(f"    oldin : keyingi {before[1]} @ {before[2]}")
                print(f"    keyin : keyingi {after[1]} @ {after[2]}{late}")

        print(f"\nQayta hisoblanadigan: {changed} ta, taxminga o'tadigan: {cleared} ta texnika")
        if args.apply:
            db.commit()
            print("Bazaga yozildi.")
        else:
            db.rollback()
            print("(--apply berilmagan, hech narsa o'zgarmadi)")
    finally:
        db.close()


if __name__ == "__main__":
    main()
