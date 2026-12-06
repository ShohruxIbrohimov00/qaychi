"""
Eski topshiriq va dalolatnomalarga smena (shift_id) va brigada (brigade_id) yozish.

Ilgari kod bu maydonlarni to'ldirmagan, shuning uchun oylik brigada hisoboti va
dashboard smena kesimi 0 ko'rsatgan. Skript har bir yozuvni ish BAJARILGAN vaqtiga
qarab mos smenaga bog'laydi.

Ishlatish (backend papkasidan):
    myenv\\Scripts\\python.exe scripts\\backfill_shift_links.py            # faqat ko'rsatadi (dry-run)
    myenv\\Scripts\\python.exe scripts\\backfill_shift_links.py --apply    # bazaga yozadi

⚠️ --apply dan oldin app.db, app.db-wal, app.db-shm fayllarining nusxasini oling.
Keyin oylik hisobotlarni "Qayta hisoblash" qiling.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import joinedload  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.models import ActOfAcceptance, WorkOrder, WorkStatus  # noqa: E402
from app.services.shift_link import link_act_to_shift, shift_at, shift_for_date  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="O'zgarishlarni bazaga yozish")
    args = parser.parse_args()

    db = SessionLocal()
    try:
        orders = (
            db.query(WorkOrder)
            .filter(WorkOrder.shift_id.is_(None), WorkOrder.status != WorkStatus.PENDING)
            .all()
        )
        wo_linked = wo_missing = 0
        for wo in orders:
            shift = None
            for moment in (wo.started_at, wo.assigned_at, wo.completed_at):
                if moment:
                    shift = shift_at(db, moment)
                    if shift:
                        break
            if not shift:
                shift = shift_for_date(db, wo.work_date, wo.shift_type)
            if shift:
                wo.shift_id = shift.id
                wo.brigade_id = shift.brigade_id
                wo_linked += 1
            else:
                wo_missing += 1
        db.flush()

        acts = (
            db.query(ActOfAcceptance)
            .options(joinedload(ActOfAcceptance.work_orders))
            .filter((ActOfAcceptance.shift_id.is_(None)) | (ActOfAcceptance.brigade_id.is_(None)))
            .all()
        )
        act_linked = act_missing = 0
        for act in acts:
            link_act_to_shift(db, act, list(act.work_orders))
            if act.shift_id and act.brigade_id:
                act_linked += 1
            else:
                act_missing += 1

        print(f"Topshiriqlar: {wo_linked} ta smenaga bog'lanadi, {wo_missing} tasi uchun smena topilmadi")
        print(f"Dalolatnomalar: {act_linked} ta bog'lanadi, {act_missing} tasi uchun smena topilmadi")

        if args.apply:
            db.commit()
            print("✅ Bazaga yozildi. Endi oylik hisobotlarni qayta hisoblang.")
        else:
            db.rollback()
            print("ℹ️ Dry-run: bazaga hech narsa yozilmadi. Yozish uchun --apply qo'shing.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
