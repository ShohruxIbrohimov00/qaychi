"""Kiosk: kartani aniqlash, TXKda qolgan texnika ishlari, ko'p smenali yo'riqnoma, guruhli boshlash.

Ishga tushirish (backend papkasidan): myenv\\Scripts\\python.exe tests\\run_all.py
"""
import os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # tests/_common.py
TEST_DB = prepare_test_db("test_kiosk_card")

from app.main import app
from app.database import SessionLocal
from app.models import (
    User, UserRole, Worker, Machine, WorkOrder, WorkStatus, MaintenancePlan, PlanStatus,
)
from app.core.security import create_access_token
from app.core.utils import today_tashkent

check = Checker()
db = SessionLocal()
c = TestClient(app)


def tok(u):
    return {"Authorization": "Bearer " + create_access_token({"sub": str(u.id), "tv": u.token_version or 0})}


kiosk = db.query(User).filter(User.role == UserRole.KIOSK, User.is_active == True).first()
if not kiosk:
    kiosk = User(username="test_kiosk_card", full_name="Kiosk", role=UserRole.KIOSK,
                 hashed_password="x", is_active=True)
    db.add(kiosk)
    db.commit()
K = tok(kiosk)

worker = db.query(Worker).filter(Worker.is_active == True).first()
worker.rfid_card = "AB12CD34EF"
db.commit()

print("== Kartani aniqlash ==")
r = c.post("/api/work-orders/identify-card", json={"rfid_card": "ab:12:cd:34:ef".replace(":", "-")}, headers=K)
check("kiosk karta egasini aniqlaydi", r.status_code == 200 and f'"worker_id":{worker.id}' in r.text.replace(" ", ""),
      f"{r.status_code} {r.text}")
r = c.post("/api/work-orders/identify-card", json={"rfid_card": "FFFFFFFF99"}, headers=K)
check("noma'lum karta -> 404", r.status_code == 404, r.status_code)
r = c.post("/api/work-orders/identify-card", json={"rfid_card": "AB12CD34EF"})
check("tokensiz -> 401", r.status_code == 401, r.status_code)
other_user = db.query(User).filter(User.role == UserRole.INSPECTOR, User.is_active == True).first()
if other_user:
    r = c.post("/api/work-orders/identify-card", json={"rfid_card": "AB12CD34EF"}, headers=tok(other_user))
    check("boshqa rol begona karta egasini aniqlay olmaydi -> 403", r.status_code == 403, r.status_code)

print("== Bir necha kundan beri TXKda turgan texnika ==")
machines = db.query(Machine).limit(2).all()
today = today_tashkent()
old_day = today - dt.timedelta(days=3)
orders = []
for i, m in enumerate(machines):
    plan = MaintenancePlan(plan_date=old_day, shift_type="day", machine_id=m.id,
                           txk_type="TXK-250", moto_hours=250, status=PlanStatus.ACCEPTED)
    db.add(plan)
    db.flush()
    wo = WorkOrder(order_number=f"TEST-KIOSK-{i}", work_date=old_day, shift_type="day", plan_id=plan.id,
                   machine_id=m.id, garage_number=m.garage_number, txk_type="TXK-250", work_name=f"Sinov {i}",
                   work_type="CHECK", norm_hours=1, unit="h", worker_id=worker.id,
                   status=WorkStatus.ASSIGNED)
    db.add(wo)
    orders.append(wo)
db.commit()
ids = [o.id for o in orders]

q = f"work_date={today.isoformat()}&shift_type=night"
r = c.get(f"/api/work-orders?{q}&include_active=true", headers=K)
check("keyingi kun/smenada ham ishlar ko'rinadi", all(f"TEST-KIOSK-{i}" in r.text for i in range(len(ids))), r.status_code)
r = c.get(f"/api/maintenance-plans?plan_date={today.isoformat()}&shift_type=night&include_active=true", headers=K)
check("texnika ham ko'rinadi", all(m.garage_number in r.text for m in machines), r.status_code)

print("== Guruhli boshlash ==")
if len(ids) == 2:
    r = c.post("/api/work-orders/batch-action",
               json={"order_ids": ids, "action": "start", "rfid_card": "AB12CD34EF"}, headers=K)
    check("ikki xil texnika ishini birga boshlab bo'lmaydi -> 400", r.status_code == 400, f"{r.status_code} {r.text}")

print("== Yo'riqnoma ko'p smenali ishda ==")
from app.models import ReglamentWork, SafetyMeasure
rw = db.query(ReglamentWork).filter(ReglamentWork.safety_measure_id.isnot(None)).first()
if rw and len(ids) == 2:
    db.get(SafetyMeasure, rw.safety_measure_id).hazard_group = 2
    first, second = db.get(WorkOrder, ids[0]), db.get(WorkOrder, ids[1])
    first.reglament_work_id = second.reglament_work_id = rw.id
    first.status = WorkStatus.DONE_BY_WORKER          # shu qoida 2 kun oldin ko'rilgan
    first.started_at = dt.datetime.combine(old_day, dt.time(9, 0))
    first.shift_id = None
    db.commit()
    r = c.post("/api/work-orders/resolve-briefing", json={"order_ids": [ids[1]]}, headers=K)
    check("oldingi kunda ko'rilgan yo'riqnoma bugun qayta chiqadi",
          r.status_code == 200 and f'"measure_id":{rw.safety_measure_id}' in r.text.replace(" ", ""),
          f"{r.status_code} {r.text[:300]}")

db.close()
check.finish()
