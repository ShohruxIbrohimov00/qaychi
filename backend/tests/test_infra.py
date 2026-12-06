"""Infratuzilma: sxema tekshiruvi, texnika ro'yxati, dashboard, vaqt mintaqasi.

Ishga tushirish (backend papkasidan): myenv\Scripts\python.exe tests\run_all.py
"""
import os, sys, json, subprocess, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # tests/_common.py
TEST_DB = prepare_test_db("test_infra")

from app.main import app, _ensure_current_schema
from app.database import SessionLocal
from app.models import *
from app.core.security import create_access_token
from app.core.utils import now_tashkent

check = Checker()

try:
    _ensure_current_schema(); check("sxema tekshiruvi: baza head da", True)
except Exception as e:
    check("sxema tekshiruvi: baza head da", False, e)

db = SessionLocal(); c = TestClient(app)
admin = db.query(User).filter(User.role == UserRole.ADMIN).first()
A = {"Authorization": "Bearer " + create_access_token({"sub": str(admin.id)})}

r = c.get("/api/machines?active_only=true", headers=A)
check("/api/machines 200", r.status_code == 200, r.text[:200])
data = json.loads(r.text)
# Eski usul bilan solishtirish: oxirgi akt (act_date, id) bo'yicha
mismatch = 0
for m in data:
    acts = db.query(ActOfAcceptance).filter(ActOfAcceptance.machine_id == m["id"]).all()
    if not acts:
        if m["last_txk_entry_at"] is not None: mismatch += 1
        continue
    la = sorted(acts, key=lambda a: (a.act_date, a.id), reverse=True)[0]
    exp_exit = la.manager_approved_at or (la.shift.closed_at if la.shift else None)
    got = m["last_txk_exit_at"]
    if (exp_exit is None) != (got is None): mismatch += 1
check("oxirgi TXK kirish/chiqish vaqti eski natija bilan bir xil", mismatch == 0, mismatch)
check("/api/machines/paged 200", c.get("/api/machines/paged?page=1&page_size=10", headers=A).status_code == 200)
mid = data[0]["id"]
check("/api/machines/{id} 200", c.get(f"/api/machines/{mid}", headers=A).status_code == 200)
r = c.get("/api/reports/dashboard", headers=A)
check("/api/reports/dashboard 200", r.status_code == 200, r.text[:200])

# Toshkent vaqti
b = Brigade(name="TZ test brigada"); db.add(b); db.commit(); db.refresh(b)
diff = abs((b.created_at - now_tashkent()).total_seconds())
check("yangi yozuv created_at Toshkent vaqtida", diff < 60, b.created_at)
db.close()
check.finish()
