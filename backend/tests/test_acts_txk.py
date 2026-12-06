"""Yagona dalolatnoma oqimi va TXK sikli.

Ishga tushirish (backend papkasidan): myenv\Scripts\python.exe tests\run_all.py
"""
import os, sys, json, subprocess, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # tests/_common.py
TEST_DB = prepare_test_db("test_acts_txk")

from app.main import app
from app.database import SessionLocal
from app.models import *
from app.core.security import create_access_token
from app.core.utils import now_tashkent, today_tashkent
from app.services.txk_cycle import apply_txk_performed
from app.services.act_builder import next_act_number

check = Checker()

db = SessionLocal(); c = TestClient(app)
admin = db.query(User).filter(User.role == UserRole.ADMIN, User.is_active == True).first()
A = {"Authorization": "Bearer " + create_access_token({"sub": str(admin.id)})}

print("== TXK sikli himoyasi ==")
class M: pass
m = M(); m.last_txk_hours = 1000.0; m.last_txk_date = dt.date(2026, 11, 1); m.last_txk_type = "TXK-1000"
m.next_txk_hours = 1250.0; m.next_txk_type = "TXK-250"; m.cycle_start_hours = 1000.0; m.reglament_cycle_hours = 1000
check("eski TXK (500) orqaga qaytarmaydi", apply_txk_performed(m, "TXK-500", 500.0, dt.date(2026, 10, 1)) is False and m.next_txk_hours == 1250.0)
# Hisoblagich bo'yicha: 1250 nuqtasidagi TXK-250 1255 da qilinsa ham keyingisi 1500 da (jadval surilmaydi)
check("yangi TXK qo'llanadi (hisoblagich nuqtasi)", apply_txk_performed(m, "TXK-250", 1255.0, dt.date(2026, 11, 20)) is True and m.next_txk_hours == 1500.0 and m.next_txk_type == "TXK-500", (m.next_txk_hours, m.next_txk_type))
snap = (m.last_txk_hours, m.next_txk_hours, m.next_txk_type, m.cycle_start_hours)
apply_txk_performed(m, "TXK-250", 1255.0, dt.date(2026, 11, 20))
check("ikki marta qo'llash natijani o'zgartirmaydi", snap == (m.last_txk_hours, m.next_txk_hours, m.next_txk_type, m.cycle_start_hours))

print("== Dalolatnoma raqami ==")
d = dt.date(2030, 1, 1)
n1 = next_act_number(db, d)
check("birinchi raqam ACT-20300101-001", n1 == "ACT-20300101-001", n1)

print("== generate-shift: boshqa sanadagi rejalarga tegmaydi ==")
before = db.query(ActOfAcceptance).count()
r = c.post("/api/acts/generate-shift?act_date=2031-01-01&shift_type=day", headers=A)
db.expire_all()
check("rejasi yo'q sana uchun 404 va yangi akt yo'q", r.status_code == 404 and db.query(ActOfAcceptance).count() == before, r.status_code)

print("== To'liq oqim ==")
past = db.query(WorkOrder).filter(WorkOrder.worker_id.isnot(None)).order_by(WorkOrder.id.desc()).first()
mach = db.get(Machine, past.machine_id); wkr = db.get(Worker, past.worker_id)
for s in db.query(Shift).filter(Shift.status == ShiftStatus.OPEN).all(): s.status = ShiftStatus.CLOSED
for p in db.query(MaintenancePlan).filter(MaintenancePlan.machine_id == mach.id, MaintenancePlan.status.in_(
        [PlanStatus.PLANNED, PlanStatus.CONFIRMED, PlanStatus.ACCEPTED, PlanStatus.IN_PROGRESS])).all():
    p.status = PlanStatus.CANCELLED
mach.status = MachineStatus.OPERATION
brig = db.query(Brigade).first(); day = today_tashkent() + dt.timedelta(days=40)
sh = Shift(shift_date=day, shift_type=ShiftType.DAY, brigade_id=brig.id, master_id=admin.id, status=ShiftStatus.OPEN, opened_at=now_tashkent())
db.add(sh); db.flush()
db.add(ShiftRoster(shift_id=sh.id, worker_id=wkr.id, brigade_id=brig.id, tabel_number=wkr.tabel_number, is_present=True))
db.commit()
r = c.post("/api/maintenance-plans", json={"plan_date": str(day), "shift_type": "day", "machine_id": mach.id, "txk_type": "TXK-250"}, headers=A)
pid = json.loads(r.text)["id"]
c.post(f"/api/maintenance-plans/{pid}/action", json={"action": "confirm"}, headers=A)
c.post(f"/api/maintenance-plans/{pid}/action", json={"action": "accept"}, headers=A)
db.expire_all()
# Rejadagi ishlarni 3 taga keltiramiz (test uchun)
orders = db.query(WorkOrder).filter(WorkOrder.plan_id == pid).order_by(WorkOrder.id).all()
for extra in orders[3:]:
    db.delete(extra)
for i in range(len(orders), 3):
    db.add(WorkOrder(order_number=f"T3-{pid}-{i}", work_date=day, shift_type=ShiftType.DAY, plan_id=pid, machine_id=mach.id,
                     garage_number=mach.garage_number, txk_type="TXK-250", work_name=f"Test ish {i}", work_type=WorkType.CHECK,
                     norm_hours=1.5, status=WorkStatus.PENDING))
db.commit()
ids = [w.id for w in db.query(WorkOrder).filter(WorkOrder.plan_id == pid).order_by(WorkOrder.id).all()]
norms = {w.id: w.norm_hours for w in db.query(WorkOrder).filter(WorkOrder.id.in_(ids)).all()}
c.post("/api/work-orders/bulk-assign", json={"order_ids": ids, "worker_id": wkr.id}, headers=A)
c.post("/api/work-orders/batch-action", json={"order_ids": ids, "action": "start"}, headers=A)
c.post("/api/work-orders/batch-action", json={"order_ids": ids, "action": "finish"}, headers=A)
c.post("/api/work-orders/batch-action", json={"order_ids": ids[:2], "action": "master_accept"}, headers=A)
c.post("/api/work-orders/batch-action", json={"order_ids": ids[:1], "action": "tn_accept"}, headers=A)
# ids[0]=ACCEPTED, ids[1]=CHECKED_BY_MASTER, ids[2]=DONE_BY_WORKER

r = c.post(f"/api/acts/generate-shift?act_date={day}&shift_type=day", headers=A)
check("ko'rib chiqilmagan ishlar bor: generate-shift aktni yaratmaydi", r.status_code == 200 and json.loads(r.text) == [], r.text[:200])
r = c.post("/api/acts/generate", json={"plan_id": pid}, headers=A)
check("generate: 400 (TN ko'rmagan ishlar)", r.status_code == 400, r.text[:200])

# Qolgan ishlarni yakunlaymiz: biri TN qabul, biri o'tkazib yuboriladi
c.post("/api/work-orders/batch-action", json={"order_ids": [ids[1]], "action": "tn_accept"}, headers=A)
reason = db.query(WorkReason).filter(WorkReason.kind == ReasonKind.NOT_DONE, WorkReason.is_active == True,
                                     WorkReason.category.in_([ReasonCategory.MASTER, ReasonCategory.TN])).first()
r = c.post(f"/api/work-orders/{ids[2]}/action", json={"action": "skip", "reason_id": reason.id}, headers=A)
check("skip 200", r.status_code == 200, r.text[:200])

r = c.post(f"/api/shifts/{sh.id}/close", json={}, headers=A)
check("smena yopildi", r.status_code == 200, r.text[:300])
act_ids = json.loads(r.text)["act_ids"] if r.status_code == 200 else []
check("smena yopilishida 1 ta akt yaratildi", len(act_ids) == 1, act_ids)
if act_ids:
    db.expire_all()
    act = db.get(ActOfAcceptance, act_ids[0])
    exp = round(norms[ids[0]] + norms[ids[1]], 2)
    check("me'yor-soat faqat ACCEPTED ishlardan", abs(act.total_norm_hours - exp) < 1e-6, (act.total_norm_hours, exp))
    check("akt raqami ACT-YYYYMMDD-NNN", act.act_number.startswith(f"ACT-{day.strftime('%Y%m%d')}-"), act.act_number)
    check("akt smena va brigadaga bog'langan", act.shift_id == sh.id and act.brigade_id == brig.id, (act.shift_id, act.brigade_id))
    check("bajarilmagan punkt qayd etilgan", act.unperformed_summary and act.unperformed_summary.endswith("bajarilmadi"), act.unperformed_summary)
    r = c.post("/api/acts/generate", json={"plan_id": pid}, headers=A)
    check("ikkinchi marta generate: 400 (allaqachon bor)", r.status_code == 400, r.status_code)

    # Tasdiqlash zanjiri -> APPROVED, keyin TXK
    for step in [{"action": "submit"}, {"action": "approve"}, {"action": "approve"}, {"action": "approve"}]:
        r = c.post(f"/api/acts/{act.id}/action", json=step, headers=A)
    db.expire_all()
    act = db.get(ActOfAcceptance, act.id); mach = db.get(Machine, mach.id)
    check("akt tasdiqlandi", act.status == ActStatus.APPROVED, act.status)
    check("texnika keyingi TXK — akt soatidan keyingi hisoblagich nuqtasi",
          mach.next_txk_hours is not None and mach.next_txk_hours % 250 == 0
          and (act.moto_hours or 0) < mach.next_txk_hours <= (act.moto_hours or 0) + 500,
          (mach.next_txk_hours, act.moto_hours))

db.close()
check.finish()
