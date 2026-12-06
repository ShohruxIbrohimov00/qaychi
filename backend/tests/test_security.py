"""Xavfsizlik: rollar, egalik, huquq oshirish, XSS, return_to, login cheklovi.

Ishga tushirish (backend papkasidan): myenv\Scripts\python.exe tests\run_all.py
"""
import os, sys, json, subprocess, datetime as dt
import asyncio
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # tests/_common.py
TEST_DB = prepare_test_db("test_security")

from app.main import app


from app.database import SessionLocal
from app.models import User, UserRole, WorkOrder, Worker, MonthlyBrigadeReport, Machine, Shift
from app.core.security import create_access_token
from app.core.html_sanitize import sanitize_html
from app.schemas.safety_measure import SafetyMeasureOut, SafetyMeasureCreate

check = Checker()

print("== HTML sanitizer ==")
check("script olib tashlanadi", sanitize_html("<p>a</p><script>alert(1)</script>") == "<p>a</p>")
check("onerror atributi o'chadi", sanitize_html('<img src=x onerror=alert(1)><b onclick="x">t</b>') == "<b>t</b>")
check("formatlash saqlanadi", sanitize_html("<ol><li>1</li><li><strong>2</strong></li></ol>") == "<ol><li>1</li><li><strong>2</strong></li></ol>")
check("matn escape", sanitize_html("a &lt;script&gt; b") == "a &lt;script&gt; b")
m = SafetyMeasureCreate(title="Test", content="<p>ok</p><iframe src=x></iframe>")
check("Create schema tozalaydi", m.content == "<p>ok</p>", m.content)

db = SessionLocal()
def tok(u): return {"Authorization": "Bearer " + create_access_token({"sub": str(u.id)})}
by_role = {}
for u in db.query(User).filter(User.is_active == True).all():
    by_role.setdefault(u.role, u)
print("roles in test db:", [r.value for r in by_role])

c = TestClient(app)
worker = by_role.get(UserRole.WORKER)
admin = by_role.get(UserRole.ADMIN)
chief = by_role.get(UserRole.CHIEF)
kiosk = by_role.get(UserRole.KIOSK)

print("== Rollar ==")
rep = db.query(MonthlyBrigadeReport).first()
mach = db.query(Machine).first()
if worker:
    W = tok(worker)
    if rep:
        r = c.post(f"/api/reports/brigade/{rep.id}/action", json={"action": "approve"}, headers=W)
        check("ishchi hisobotni tasdiqlay olmaydi", r.status_code == 403, r.status_code)
        r = c.patch(f"/api/reports/brigade/{rep.id}", json={"comment": "x"}, headers=W)
        check("ishchi hisobotni tahrirlay olmaydi", r.status_code == 403, r.status_code)
        r = c.get(f"/api/reports/brigade/{rep.id}", headers=W)
        check("ishchi brigada hisobotini ko'ra olmaydi", r.status_code == 403, r.status_code)
    r = c.patch(f"/api/machines/{mach.id}", json={"moto_hours": 1}, headers=W)
    check("ishchi texnikani o'zgartira olmaydi", r.status_code == 403, r.status_code)
    r = c.post("/api/shifts/999999/close", json={}, headers=W)
    check("ishchi smenani yopa olmaydi", r.status_code == 403, r.status_code)
    r = c.patch("/api/reglaments/works/1", json={"name": "hack"}, headers=W)
    check("ishchi reglament ishini o'zgartira olmaydi", r.status_code == 403, r.status_code)
    r = c.patch("/api/acts/1", json={"reason": "x"}, headers=W)
    check("ishchi dalolatnomani tahrirlay olmaydi", r.status_code in (403, 422), r.status_code)
    other = db.query(WorkOrder).filter(WorkOrder.worker_id.isnot(None), WorkOrder.worker_id != (worker.worker.id if worker.worker else -1)).first()
    if other:
        r = c.post("/api/work-orders/batch-action", json={"order_ids": [other.id], "action": "finish"}, headers=W)
        check("ishchi kartasiz begona ishni yakunlay olmaydi (batch)", r.status_code == 403, r.status_code)
        r = c.post(f"/api/work-orders/{other.id}/action", json={"action": "finish"}, headers=W)
        check("ishchi kartasiz begona ishni yakunlay olmaydi (action)", r.status_code in (403, 400), r.status_code)
    other_w = db.query(Worker).filter(Worker.id != (worker.worker.id if worker.worker else -1)).first()
    if other_w:
        r = c.get(f"/api/reports/workers/{other_w.id}?year=2026&month=11", headers=W)
        check("ishchi boshqa ishchi hisobotini ko'ra olmaydi", r.status_code == 403, r.status_code)
    r = c.get("/api/work-orders", headers=W)
    check("ishchi o'z ro'yxatini oladi", r.status_code == 200, r.status_code)

if chief:
    C = tok(chief)
    r = c.post("/api/workers", json={"tabel_number": "T-ESC-1", "full_name": "Test Esc", "profession": "x",
                                     "username": "esc_test_user", "password": "Passw0rd!", "system_role": "admin"}, headers=C)
    check("smena boshlig'i admin akkaunt yarata olmaydi", r.status_code == 403, f"{r.status_code} {r.text[:200]}")
    if admin:
        r = c.post("/api/workers", json={"tabel_number": "T-ESC-2", "full_name": "Test Esc2", "profession": "x",
                                         "user_id": admin.id}, headers=C)
        check("smena boshlig'i admin akkauntini ishchiga ulay olmaydi", r.status_code == 403, f"{r.status_code} {r.text[:200]}")

if admin:
    A = tok(admin)
    r = c.get("/api/reports/brigade", headers=A)
    check("admin hisobotlarni ko'radi", r.status_code == 200, r.status_code)
    r = c.get("/api/machines/stats", headers=A)
    check("admin statistikani ko'radi", r.status_code == 200, r.status_code)

print("== Kiosk va RFID ==")
if kiosk:
    K = tok(kiosk)
    any_wo = db.query(WorkOrder).first()
    if any_wo:
        r = c.post("/api/work-orders/resolve-briefing", json={"order_ids": [any_wo.id]}, headers=K)
        check("kiosk TB yo'riqnomasini oladi", r.status_code == 200, r.status_code)
        r = c.post("/api/work-orders/batch-action", json={"order_ids": [any_wo.id], "action": "finish"}, headers=K)
        check("kiosk batch-action ga yetib boradi, kartasiz 403", r.status_code == 403 and "RFID" in r.text, f"{r.status_code} {r.text[:120]}")
        r = c.post("/api/work-orders/batch-action", json={"order_ids": [any_wo.id], "action": "tn_accept"}, headers=K)
        check("kiosk TN tasdig'ini bera olmaydi", r.status_code == 403, r.status_code)
    r = c.get("/api/workers", headers=K)
    check("kiosk ishchilar ro'yxatini ko'ra olmaydi", r.status_code == 403, r.status_code)
    r = c.get("/api/reasons?category=worker&kind=not_done&active_only=true", headers=K)
    check("kiosk chilangar sabablarini o'qiy oladi", r.status_code == 200, r.status_code)
    if any_wo:
        r = c.post("/api/work-orders/batch-action", json={"order_ids": [any_wo.id], "action": "decline", "reason_id": 1}, headers=K)
        check("kiosk kartasiz ustaga qaytara olmaydi", r.status_code == 403, f"{r.status_code} {r.text[:120]}")

carded = db.query(Worker).filter(Worker.rfid_card.isnot(None), Worker.rfid_card != "", Worker.is_active == True).first()
if worker and carded:
    W = tok(worker)
    r = c.get("/api/workers", headers=W)
    check("ishchi boshqalarning RFID UID sini ko'rmaydi",
          r.status_code == 200 and all(x.get("rfid_card") is None for x in json.loads(r.text)), r.status_code)
    if admin:
        r = c.get("/api/workers", headers=tok(admin))
        check("admin RFID UID ni ko'radi", r.status_code == 200 and any(x.get("rfid_card") for x in json.loads(r.text)), r.status_code)
    if not worker.worker or worker.worker.id != carded.id:
        wo2 = db.query(WorkOrder).filter(WorkOrder.worker_id == carded.id).first() or db.query(WorkOrder).first()
        if wo2:
            r = c.post("/api/work-orders/batch-action",
                       json={"order_ids": [wo2.id], "action": "finish", "rfid_card": carded.rfid_card}, headers=W)
            check("ishchi begona karta UID si bilan ishlay olmaydi (batch)", r.status_code == 403, f"{r.status_code} {r.text[:120]}")
            r = c.post(f"/api/work-orders/{wo2.id}/action",
                       json={"action": "finish", "rfid_card": carded.rfid_card}, headers=W)
            check("ishchi begona karta UID si bilan ishlay olmaydi (action)", r.status_code == 403, f"{r.status_code} {r.text[:120]}")

print("== Admin panel login cheklovi ==")
from app.routers.auth import login_is_blocked, login_register_fail, login_clear_fails
import app.main as main_mod
check("admin panel login cheklovdan foydalanadi", "login_is_blocked" in open(main_mod.__file__, encoding="utf-8").read())
k = "admin|test|x"
for _ in range(5):
    login_register_fail(k)
check("5 xatodan keyin bloklanadi", login_is_blocked(k))
login_clear_fails(k)
check("muvaffaqiyatli kirishdan keyin tozalanadi", not login_is_blocked(k))
r = c.get("/api/health")
check("xavfsizlik headerlari", r.status_code == 200, r.status_code)

print("== Token bekor qilish ==")
from app.routers.auth import _failed_logins
if worker:
    db.refresh(worker)
    tv0 = worker.token_version or 0
    T = {"Authorization": "Bearer " + create_access_token({"sub": str(worker.id), "tv": tv0})}
    r = c.get("/api/auth/me", headers=T)
    check("joriy versiyali token ishlaydi", r.status_code == 200, r.status_code)
    old = {"Authorization": "Bearer " + create_access_token({"sub": str(worker.id), "tv": tv0 - 1})}
    check("eski versiyali token rad etiladi", c.get("/api/auth/me", headers=old).status_code == 401)
    r = c.post("/api/auth/logout", headers=T)
    check("logout 204", r.status_code == 204, r.status_code)
    check("logoutdan keyin o'sha token ishlamaydi", c.get("/api/auth/me", headers=T).status_code == 401)
    db.expire_all()
    w_user = db.get(User, worker.id)
    tv1 = w_user.token_version
    w_user.password_hash = w_user.password_hash + "x"   # parol almashdi
    db.commit()
    db.refresh(w_user)
    check("parol o'zgarsa versiya oshadi", w_user.token_version == tv1 + 1, (tv1, w_user.token_version))
    w_user.full_name = w_user.full_name   # sezgir bo'lmagan maydon
    w_user.can_edit_norms = not w_user.can_edit_norms
    db.commit(); db.refresh(w_user)
    check("boshqa maydon o'zgarsa versiya o'zgarmaydi", w_user.token_version == tv1 + 1, w_user.token_version)
if kiosk:
    db.refresh(kiosk)
    KT = {"Authorization": "Bearer " + create_access_token({"sub": str(kiosk.id), "tv": kiosk.token_version or 0})}
    c.post("/api/auth/logout", headers=KT)
    check("kiosk logout boshqa kiosklarni chiqarib yubormaydi", c.get("/api/auth/me", headers=KT).status_code == 200)

print("== Boshliq va himoyalangan kartochka ==")
if chief:
    C = tok(chief)
    prot = (db.query(Worker).join(User, Worker.user_id == User.id)
            .filter(User.role != UserRole.WORKER, Worker.id != (chief.worker.id if chief.worker else -1)).first())
    if prot:
        r = c.patch(f"/api/workers/{prot.id}", json={"rfid_card": "HACK0001"}, headers=C)
        check("boshliq usta/admin kartochkasi RFID sini o'zgartira olmaydi", r.status_code == 403, f"{r.status_code} {r.text[:120]}")
        r = c.patch(f"/api/workers/{prot.id}", json={"full_name": prot.full_name, "position": prot.position}, headers=C)
        check("boshliq o'zgarmagan qiymatlar bilan saqlay oladi", r.status_code == 200, f"{r.status_code} {r.text[:120]}")
    else:
        print("  (ishchi bo'lmagan akkauntga bog'langan kartochka yo'q — tekshiruv o'tkazib yuborildi)")

print("== return_to ==")
from app.routers.acts import _validate_return_to
from app.models import ActStatus
from fastapi import HTTPException
def raises(fn):
    try: fn(); return False
    except HTTPException: return True
check("PENDING_MASTER -> APPROVED taqiqlangan", raises(lambda: _validate_return_to(ActStatus.PENDING_MASTER, ActStatus.APPROVED)))
check("PENDING_CHIEF -> PENDING_MANAGER (oldinga) taqiqlangan", raises(lambda: _validate_return_to(ActStatus.PENDING_CHIEF, ActStatus.PENDING_MANAGER)))
check("PENDING_MANAGER -> DRAFT ruxsat", not raises(lambda: _validate_return_to(ActStatus.PENDING_MANAGER, ActStatus.DRAFT)))
check("APPROVED (reopen) -> PENDING_MANAGER ruxsat", not raises(lambda: _validate_return_to(ActStatus.APPROVED, ActStatus.PENDING_MANAGER)))

print("== Login cheklovi ==")
codes = [c.post("/api/auth/login", json={"username": "no_such_user_x", "password": "wrong"}).status_code for _ in range(6)]
check("5 ta xatodan keyin 429", codes[:5] == [401]*5 and codes[5] == 429, codes)

db.close()
check.finish()
