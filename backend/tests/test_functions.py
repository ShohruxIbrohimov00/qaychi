"""Funksiyalar: hisobot, smena bog'lanishi, avto-taqsimlash, qo'lda topshiriq.

Ishga tushirish (backend papkasidan): myenv\Scripts\python.exe tests\run_all.py
"""
import os, sys, json, subprocess, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # tests/_common.py
TEST_DB = prepare_test_db("test_functions")

from app.main import app
from app.database import SessionLocal
from app.models import *
from app.core.security import create_access_token
from app.core.utils import now_tashkent, today_tashkent

check = Checker()

db = SessionLocal()
c = TestClient(app)
tok = lambda u: {"Authorization": "Bearer " + create_access_token({"sub": str(u.id)})}
admin = db.query(User).filter(User.role == UserRole.ADMIN, User.is_active == True).first()
worker_u = db.query(User).filter(User.role == UserRole.WORKER, User.is_active == True).first()
A = tok(admin)

wo_null = db.query(WorkOrder).filter(WorkOrder.shift_id.is_(None), WorkOrder.status != WorkStatus.PENDING).count()
check("backfill'dan keyin bog'lanmagan (PENDING emas) topshiriqlar kam", wo_null < 84, wo_null)

print("== Oylik hisobot: qayta hisoblash va tasdiqlash ==")
rep = db.query(MonthlyBrigadeReport).filter_by(year=2026, month=11, brigade_id=1).first()
r = c.post("/api/reports/brigade/generate", json={"year": rep.year, "month": rep.month, "brigade_id": rep.brigade_id, "keep_manual": False}, headers=A)
check("hisobotni qayta hisoblash 200", r.status_code == 200, r.text[:300])
import json
if r.status_code == 200:
    d = json.loads(r.text)
    print("   total_norm_hours =", d["total_norm_hours"], "| ishchilar smena soni:", [w["shifts_count"] for w in d["worker_rows"]])
    r2 = c.post(f"/api/reports/brigade/{d['id']}/action", json={"action": "approve"}, headers=A)
    check("frontend ishlatadigan /action approve 200", r2.status_code == 200, r2.text[:300])
    db.expire_all()
    br = db.get(Brigade, rep.brigade_id); old = br.name; br.name = "Бригада №1 'тест'"; db.commit()
    r3 = c.get(f"/api/reports/brigade/{d['id']}/export/excel", headers=A)
    check("kirill nomli brigada Excel eksporti 200", r3.status_code == 200, r3.status_code)
    br.name = old; db.commit()

print("== workers/me/history ==")
if worker_u:
    r = c.get(f"/api/workers/me/history?year=2026&month=11", headers=tok(worker_u))
    check("/api/workers/me/history ishlaydi", r.status_code == 200, f"{r.status_code} {r.text[:200]}")

print("== Avto-taqsimlash ==")
past = (db.query(WorkOrder).filter(WorkOrder.worker_id.isnot(None), WorkOrder.reglament_work_id.isnot(None))
        .order_by(WorkOrder.id.desc()).first())
if past:
    m = db.get(Machine, past.machine_id)
    # Ochiq smenalarni yopamiz va test smenasini ochamiz (faqat nusxada)
    for s in db.query(Shift).filter(Shift.status == ShiftStatus.OPEN).all():
        s.status = ShiftStatus.CLOSED
    for p in db.query(MaintenancePlan).filter(MaintenancePlan.machine_id == m.id,
            MaintenancePlan.status.in_([PlanStatus.PLANNED, PlanStatus.CONFIRMED, PlanStatus.ACCEPTED, PlanStatus.IN_PROGRESS])).all():
        p.status = PlanStatus.CANCELLED
    m.status = MachineStatus.OPERATION
    brig = db.query(Brigade).first()
    today = today_tashkent() + dt.timedelta(days=30)
    sh = Shift(shift_date=today, shift_type=ShiftType.DAY, brigade_id=brig.id, status=ShiftStatus.OPEN, opened_at=now_tashkent())
    db.add(sh); db.flush()
    w = db.get(Worker, past.worker_id)
    db.add(ShiftRoster(shift_id=sh.id, worker_id=w.id, brigade_id=brig.id, tabel_number=w.tabel_number, is_present=True))
    db.commit()
    r = c.post("/api/maintenance-plans", json={"plan_date": str(today), "shift_type": "day", "machine_id": m.id, "txk_type": past.txk_type}, headers=A)
    check("test reja yaratildi", r.status_code == 201, r.text[:300])
    if r.status_code == 201:
        pid = json.loads(r.text)["id"]
        r = c.post(f"/api/maintenance-plans/{pid}/action", json={"action": "accept"}, headers=A)
        check("PLANNED rejani qabul qilib bo'lmaydi (400)", r.status_code == 400, r.status_code)
        c.post(f"/api/maintenance-plans/{pid}/action", json={"action": "confirm"}, headers=A)
        r = c.post(f"/api/maintenance-plans/{pid}/action", json={"action": "accept"}, headers=A)
        check("CONFIRMED rejani qabul qilish 200", r.status_code == 200, r.text[:200])
        db.expire_all()
        if not db.query(WorkOrder).filter(WorkOrder.plan_id == pid, WorkOrder.status == WorkStatus.PENDING).count():
            # Bu texnika reglamentidan ish chiqmadi: oldingi ishlarning nusxasini PENDING qilib qo'yamiz
            for i, po in enumerate(db.query(WorkOrder).filter(WorkOrder.machine_id == m.id, WorkOrder.worker_id.isnot(None)).limit(3).all()):
                db.add(WorkOrder(order_number=f"TEST-{pid}-{i}", work_date=today, shift_type=ShiftType.DAY, plan_id=pid,
                                 machine_id=m.id, garage_number=m.garage_number, txk_type=po.txk_type,
                                 reglament_work_id=po.reglament_work_id, item_number=po.item_number, work_name=po.work_name,
                                 work_type=po.work_type, norm_hours=po.norm_hours, status=WorkStatus.PENDING))
            db.commit()
        r = c.post("/api/work-orders/auto-assign-from-history", json={"plan_id": pid}, headers=A)
        check("avto-taqsimlash 200", r.status_code == 200, r.text[:300])
        print("   ", r.text[:300])
        db.expire_all()
        assigned = db.query(WorkOrder).filter(WorkOrder.plan_id == pid, WorkOrder.status == WorkStatus.ASSIGNED).all()
        check("biriktirilgan ishlar smena/brigadaga bog'langan",
              bool(assigned) and all(x.shift_id == sh.id and x.brigade_id == brig.id for x in assigned), len(assigned))
        # Qo'lda topshiriq
        r = c.post("/api/work-orders", json={"plan_id": pid, "work_name": "Qo'shimcha ish", "work_type": "check", "norm_hours": 0.5, "worker_id": w.id}, headers=A)
        check("qo'lda topshiriq yaratish 201", r.status_code == 201, r.text[:300])
        if r.status_code == 201:
            check("qo'lda topshiriq smenaga bog'langan", json.loads(r.text)["shift_id"] == sh.id)
else:
    print("  (oldingi biriktirilgan ish topilmadi — avto-taqsimlash testi o'tkazib yuborildi)")

print("== Topshiriqlar tarixi: sabablar ==")
r = c.get("/api/work-orders?date_from=2020-01-01&with_reasons=true", headers=A)
check("tarix sabablar bilan 200", r.status_code == 200, r.status_code)
rows = json.loads(r.text) if r.status_code == 200 else []
hist_cnt = db.query(WorkOrderHistory).filter(WorkOrderHistory.reason_id.isnot(None)).count()
with_ev = [o for o in rows if o.get("reason_events")]
if hist_cnt:
    check("sababli hodisalar qaytadi", len(with_ev) > 0, hist_cnt)
    ev = with_ev[0]["reason_events"][0]
    check("hodisada toifa va sabab nomi bor", ev.get("category") in ("worker", "master", "tn") and ev.get("reason_name"), ev)
r2 = c.get("/api/work-orders?date_from=2020-01-01", headers=A)
check("oddiy ro'yxatda reason_events bo'sh (yengil)", all(not o.get("reason_events") for o in json.loads(r2.text)))

print("== Chilangar: bajara olmadim -> ustaga ==")
wr = db.query(WorkReason).filter(WorkReason.category == ReasonCategory.WORKER, WorkReason.kind == ReasonKind.NOT_DONE,
                                 WorkReason.is_active == True).first()
if not wr:
    wr = WorkReason(category=ReasonCategory.WORKER, kind=ReasonKind.NOT_DONE, name="Test: asbob yo'q", sort_order=1, is_active=True)
    db.add(wr); db.commit(); db.refresh(wr)
mr = db.query(WorkReason).filter(WorkReason.category == ReasonCategory.MASTER, WorkReason.is_active == True).first()
cand = (db.query(WorkOrder).join(MaintenancePlan, WorkOrder.plan_id == MaintenancePlan.id)
        .filter(MaintenancePlan.status.in_([PlanStatus.ACCEPTED, PlanStatus.IN_PROGRESS]),
                WorkOrder.worker_id.isnot(None),
                WorkOrder.status.in_([WorkStatus.ASSIGNED, WorkStatus.IN_PROGRESS])).first())
wuser = None
if cand:
    wk = db.get(Worker, cand.worker_id)
    wuser = db.get(User, wk.user_id) if wk and wk.user_id else None
if cand and wuser and wuser.role == UserRole.WORKER:
    WT = tok(wuser)
    if mr:
        r = c.post(f"/api/work-orders/{cand.id}/action", json={"action": "decline", "reason_id": mr.id}, headers=WT)
        check("chilangar usta sababini tanlay olmaydi", r.status_code == 403, r.status_code)
    r = c.post(f"/api/work-orders/{cand.id}/action", json={"action": "decline", "reason_id": wr.id, "comment": "test"}, headers=WT)
    out = json.loads(r.text) if r.status_code == 200 else {}
    check("chilangar ishni ustaga qaytaradi", r.status_code == 200 and out.get("status") == "assigned"
          and out.get("reason_category") == "worker" and out.get("worker_id") == cand.worker_id, f"{r.status_code} {r.text[:200]}")
    r = c.get(f"/api/work-orders?plan_id={cand.plan_id}&with_reasons=true", headers=A)
    ev = [e for o in json.loads(r.text) if o["id"] == cand.id for e in o.get("reason_events", [])]
    check("tarixda chilangar sababi ko'rinadi", any(e["category"] == "worker" and e["action"] == "decline" for e in ev), ev[-1:] if ev else ev)
    other_w = db.query(Worker).filter(Worker.is_active == True, Worker.id != cand.worker_id).first()
    if other_w:
        r = c.post(f"/api/work-orders/{cand.id}/assign", json={"worker_id": other_w.id}, headers=A)
        out = json.loads(r.text) if r.status_code == 200 else {}
        check("usta qayta biriktirsa belgi o'chadi", r.status_code == 200 and out.get("reason_category") is None, f"{r.status_code} {r.text[:150]}")
else:
    print("  (ishchi akkauntli biriktirilgan ish topilmadi — decline testi o'tkazib yuborildi)")
r = c.post("/api/work-orders/999999/action", json={"action": "decline"}, headers=A)
check("decline sababsiz 422", r.status_code == 422, r.status_code)

db.close()
check.finish()
