"""Monitoring -> Jurnal oqimi: TXK ga yuborish, qabul qilish, ishlash, bekor qilish, TXK dan chiqarish.

Payloadlar frontend/app/monitoring/page.tsx va frontend/app/journal/page.tsx dagidek (baza NUSXASIDA).
Ishga tushirish (backend papkasidan): myenv\\Scripts\\python.exe tests\\run_all.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # noqa: E402
prepare_test_db("test_txk_flow")

from app.main import app  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import (  # noqa: E402
    Machine, MachineStatus, MaintenancePlan, PlanStatus, User, UserRole, Worker, WorkOrder, WorkStatus,
)
from app.core.security import create_access_token  # noqa: E402
from app.core.utils import today_tashkent  # noqa: E402

check = Checker()
db = SessionLocal()
c = TestClient(app)
admin = db.query(User).filter(User.role == UserRole.ADMIN, User.is_active == True).first()  # noqa: E712
A = {"Authorization": "Bearer " + create_access_token({"sub": str(admin.id)})}


def J(r):
    try:
        return json.loads(r.text)
    except Exception:
        return None


def free_machines(n):
    busy = {mid for (mid,) in db.query(MaintenancePlan.machine_id).filter(MaintenancePlan.status.in_(
        [PlanStatus.PLANNED, PlanStatus.CONFIRMED, PlanStatus.ACCEPTED, PlanStatus.IN_PROGRESS])).all()}
    q = db.query(Machine).filter(Machine.is_active == True, Machine.status == MachineStatus.OPERATION,  # noqa: E712
                                 Machine.reglament_id.isnot(None))
    return [m for m in q.all() if m.id not in busy][:n]


day = (today_tashkent()).isoformat()
ms = free_machines(4)
check("sinov uchun 4 ta bo'sh texnika bor", len(ms) == 4, len(ms))
worker = db.query(Worker).filter(Worker.is_active == True, Worker.is_field_worker == True).first()  # noqa: E712

print("== Monitoring: TXK ga yuborish (bitta atomar so'rov) ==")
machines_api = {m["id"]: m for m in (J(c.get("/api/machines?active_only=true", headers=A)) or [])}
items = [{"machine_id": m.id, "txk_type": machines_api[m.id]["due_txk_type"] or "TXK-250", "notes": "test"} for m in ms[:2]]
r = c.post("/api/maintenance-plans/bulk", json={"plan_date": day, "shift_type": "day", "confirm": True, "items": items}, headers=A)
check("bulk + confirm 201", r.status_code == 201, r.text[:300])
plans = J(r) or []
check("rejalar darhol tasdiqlangan (CONFIRMED)", all(p["status"] == "confirmed" for p in plans), [p.get("status") for p in plans])
check("topshiriqlar yaratilgan", all(p["work_orders_count"] > 0 for p in plans), [p.get("work_orders_count") for p in plans])
db.expire_all()
check("texnikalar WAITING_TXK holatida", all(db.get(Machine, m.id).status == MachineStatus.WAITING_TXK for m in ms[:2]))

before = db.query(MaintenancePlan).count()
bad = [{"machine_id": ms[2].id, "txk_type": "TXK-250"}, {"machine_id": ms[0].id, "txk_type": "TXK-250"}]
r = c.post("/api/maintenance-plans/bulk", json={"plan_date": day, "shift_type": "night", "confirm": True, "items": bad}, headers=A)
db.expire_all()
check("bittasi xato bo'lsa — 400 va HECH BIRI yaratilmaydi", r.status_code == 400 and db.query(MaintenancePlan).count() == before,
      (r.status_code, db.query(MaintenancePlan).count() - before))
r = c.post("/api/maintenance-plans/bulk", json={"plan_date": day, "shift_type": "night", "items": [
    {"machine_id": ms[2].id, "txk_type": "TXK-250"}, {"machine_id": ms[2].id, "txk_type": "TXK-500"}]}, headers=A)
check("bitta texnika ikki marta -> 422", r.status_code == 422, r.status_code)

p1, p2 = plans[0]["id"], plans[1]["id"]
o1 = J(c.get(f"/api/work-orders?plan_id={p1}", headers=A)) or []

print("== Jurnal: qabul qilishdan oldin ==")
if worker and o1:
    r = c.post(f"/api/work-orders/{o1[0]['id']}/assign", json={"worker_id": worker.id}, headers=A)
    check("biriktirish (texnika kelguncha) mumkin", r.status_code == 200, r.text[:200])
    r = c.post(f"/api/work-orders/{o1[0]['id']}/action", json={"action": "start"}, headers=A)
    check("qabul qilinmagan texnikada ishni boshlab bo'lmaydi -> 400", r.status_code == 400, r.text[:200])

print("== Jurnal: qabul qilish va ishlash ==")
r = c.post(f"/api/maintenance-plans/{p1}/action", json={"action": "accept"}, headers=A)
check("accept 200", r.status_code == 200 and (J(r) or {}).get("status") == "accepted", r.text[:200])
if worker and o1:
    oid = o1[0]["id"]
    r = c.post(f"/api/work-orders/{oid}/action", json={"action": "start"}, headers=A)
    check("start 200", r.status_code == 200, r.text[:200])
    r = c.post(f"/api/work-orders/{oid}/action", json={"action": "finish"}, headers=A)
    check("finish 200", r.status_code == 200, r.text[:200])
    r = c.post("/api/work-orders/batch-action", json={"order_ids": [oid], "action": "master_accept"}, headers=A)
    check("guruhli usta qabuli 200", r.status_code == 200, r.text[:200])
    r = c.post(f"/api/maintenance-plans/{p1}/action", json={"action": "cancel", "reason": "test bekor"}, headers=A)
    check("ish bajarilgan rejani bekor qilib bo'lmaydi -> 400", r.status_code == 400, r.text[:200])

print("== Keyingi smena jurnali ==")
r = c.get(f"/api/maintenance-plans?plan_date={day}&shift_type=night&include_active=true", headers=A)
check("tungi smenada kunduzgi qabul qilingan texnika ko'rinadi", any(p["id"] == p1 for p in (J(r) or [])), r.text[:200])
r = c.get(f"/api/work-orders?work_date={day}&shift_type=night&include_active=true", headers=A)
check("  uning topshiriqlari ham", any(o["plan_id"] == p1 for o in (J(r) or [])))

print("== TXK dan chiqarish ==")
r = c.post(f"/api/maintenance-plans/{p1}/action", json={"action": "complete", "reason": "test", "no_carry_ids": []}, headers=A)
check("complete 200", r.status_code == 200 and (J(r) or {}).get("status") == "completed", r.text[:200])
db.expire_all()
check("texnika OPERATION holatida", db.get(Machine, ms[0].id).status == MachineStatus.OPERATION)
left = db.query(WorkOrder).filter(WorkOrder.plan_id == p1, WorkOrder.status.in_(
    [WorkStatus.PENDING, WorkStatus.ASSIGNED, WorkStatus.IN_PROGRESS, WorkStatus.REJECTED])).count()
check("tugallanmagan ishlar qolmagan (bajarilmagan bo'ldi)", left == 0, left)
skipped = db.query(WorkOrder).filter(WorkOrder.plan_id == p1, WorkOrder.status == WorkStatus.SKIPPED).first()
if skipped and worker:
    r = c.post(f"/api/work-orders/{skipped.id}/assign", json={"worker_id": worker.id}, headers=A)
    check("chiqarilgan texnikaga ish biriktirib bo'lmaydi -> 400", r.status_code == 400, r.text[:200])
if worker and o1:
    rej = next((x for x in (J(c.get("/api/reasons?active_only=true", headers=A)) or []) if x.get("kind") == "rejected"), None)
    r = c.post(f"/api/work-orders/{o1[0]['id']}/action", json={"action": "reject", "reason_id": rej["id"] if rej else 1, "comment": "x"}, headers=A)
    check("chiqarilgan texnika ishini qaytarib bo'lmaydi -> 400", r.status_code == 400 and "chiqarilgan" in r.text, r.text[:200])
    r = c.post("/api/work-orders/batch-action", json={"order_ids": [o1[0]["id"]], "action": "tn_accept"}, headers=A)
    check("chiqarilgandan keyin ham TN qabul qila oladi", r.status_code == 200, r.text[:200])

print("== Bekor qilish (ish boshlanmagan) ==")
o2 = J(c.get(f"/api/work-orders?plan_id={p2}", headers=A)) or []
if worker and o2:
    c.post(f"/api/work-orders/{o2[0]['id']}/assign", json={"worker_id": worker.id}, headers=A)
r = c.post(f"/api/maintenance-plans/{p2}/action", json={"action": "cancel", "reason": "Uchastka band"}, headers=A)
check("cancel 200", r.status_code == 200 and (J(r) or {}).get("status") == "cancelled", r.text[:200])
db.expire_all()
check("bekor qilingan rejaning topshiriqlari o'chirildi", db.query(WorkOrder).filter(WorkOrder.plan_id == p2).count() == 0)
check("texnika OPERATION ga qaytdi", db.get(Machine, ms[1].id).status == MachineStatus.OPERATION)
r = c.post("/api/maintenance-plans/bulk", json={"plan_date": day, "shift_type": "night", "confirm": True,
                                                "items": [{"machine_id": ms[1].id, "txk_type": "TXK-250"}]}, headers=A)
check("bekor qilingan texnikani qayta rejalashtirish mumkin", r.status_code == 201, r.text[:200])

print("== Reja tahriri (PLANNED): TXK turi o'zgarsa ishlar qayta yaratiladi ==")
r = c.post("/api/maintenance-plans", json={"plan_date": day, "shift_type": "night", "machine_id": ms[3].id, "txk_type": "TXK-250"}, headers=A)
p3 = (J(r) or {}).get("id")
n250 = (J(r) or {}).get("work_orders_count")
r = c.patch(f"/api/maintenance-plans/{p3}", json={"txk_type": "TXK-1000"}, headers=A)
check("PATCH 200", r.status_code == 200, r.text[:200])
types = {o["txk_type"] for o in (J(c.get(f"/api/work-orders?plan_id={p3}", headers=A)) or [])}
check("TXK-1000 ga o'tganda ishlar qayta yaratildi", (J(r) or {}).get("work_orders_count", 0) >= (n250 or 0) and len(types) >= 1,
      ((J(r) or {}).get("work_orders_count"), n250, types))

check.finish()
