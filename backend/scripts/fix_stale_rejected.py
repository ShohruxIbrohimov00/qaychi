"""
Yopilgan (COMPLETED/CANCELLED) rejalarda REJECTED holatida qolib ketgan topshiriqlarni
SKIPPED ga o'tkazish.

Sabab: hozirgi kod TXK dan chiqarishda tugamagan (shu jumladan qaytarilgan) ishlarni
SKIPPED qiladi. Eski kod buni qilmagan, shuning uchun dashboarddagi "Qaytarilgan" kartasi
allaqachon yopilgan rejalardagi yozuvlarni sanab turardi. Har bir o'zgarish tarixga yoziladi.
Qarz (keyingi TXK ga qoldirish) ochilmaydi — bu rejalar allaqachon yakunlangan.

Ishlatish (backend papkasidan):
    myenv\\Scripts\\python.exe scripts\\fix_stale_rejected.py           # faqat ko'rsatadi
    myenv\\Scripts\\python.exe scripts\\fix_stale_rejected.py --apply   # bazaga yozadi
⚠️ --apply dan oldin bazaning zaxira nusxasini oling.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.utils import now_tashkent  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import (  # noqa: E402
    MaintenancePlan, PlanStatus, WorkOrder, WorkOrderHistory, WorkStatus,
)

NOTE = "Reja yopilganda qaytarilgan holatda qolgan — bajarilmagan deb belgilandi (tozalash)"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="bazaga yozish")
    args = ap.parse_args()

    db = SessionLocal()
    try:
        rows = (
            db.query(WorkOrder)
            .join(MaintenancePlan, WorkOrder.plan_id == MaintenancePlan.id)
            .filter(
                WorkOrder.status == WorkStatus.REJECTED,
                MaintenancePlan.status.in_([PlanStatus.COMPLETED, PlanStatus.CANCELLED]),
            )
            .all()
        )
        print(f"Topildi: {len(rows)} ta")
        for wo in rows:
            print(f"  #{wo.id} reja={wo.plan_id} {wo.garage_number} — {wo.work_name}")

        if not args.apply:
            print("\n(--apply berilmagan, hech narsa o'zgarmadi)")
            return

        now = now_tashkent()
        for wo in rows:
            db.add(WorkOrderHistory(
                order_id=wo.id,
                action="skip",
                user_id=None,
                user_name="Tizim",
                old_status=WorkStatus.REJECTED.value,
                new_status=WorkStatus.SKIPPED.value,
                reason=NOTE,
                timestamp=now,
            ))
            wo.status = WorkStatus.SKIPPED
            if not wo.completed_at:
                wo.completed_at = now
        db.commit()
        print(f"\nO'zgartirildi: {len(rows)} ta")
    finally:
        db.close()


if __name__ == "__main__":
    main()
