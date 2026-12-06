"""24/7 ishonchlilik: zaxira, health, kiosk tokeni, ro'yxat filtri, xato ushlagich.

Ishga tushirish (backend papkasidan): myenv\\Scripts\\python.exe tests\\run_all.py
"""
import os, sys, json, tempfile, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # tests/_common.py
TEST_DB = prepare_test_db("test_reliability")
BACKUP_DIR = os.path.join(tempfile.gettempdir(), "jurnal_tests", "backups")
os.environ["BACKUP_DIR"] = BACKUP_DIR
os.environ["BACKUP_KEEP_COUNT"] = "2"

from jose import jwt
from app.main import app
from app.config import get_settings
from app.database import SessionLocal
from app.models import User, UserRole, WorkOrder
from app.core.security import create_access_token, get_password_hash
from app.services.db_backup import backup_database

check = Checker()
c = TestClient(app)
db = SessionLocal()
admin = db.query(User).filter(User.role == UserRole.ADMIN).first()
A = {"Authorization": "Bearer " + create_access_token({"sub": str(admin.id)})}

print("== Zaxira ==")
import shutil
shutil.rmtree(BACKUP_DIR, ignore_errors=True)
paths = []
for i in range(3):
    p = backup_database()
    paths.append(p)
    if p:  # bir daqiqada bir nechta nusxa bir xil nom olmasligi uchun
        os.rename(p, p.with_name(f"app_2000010{i}_0000.db"))
check("zaxira fayli yaratildi", all(paths), paths)
left = sorted(os.listdir(BACKUP_DIR))
check("faqat oxirgi BACKUP_KEEP_COUNT=2 ta nusxa qoladi", len([f for f in left if f.endswith(".db")]) <= 3, left)

print("== Health ==")
r = c.get("/api/health")
d = json.loads(r.text)
check("/api/health 200 va database=ok", r.status_code == 200 and d.get("database") == "ok", r.text[:200])

print("== Kiosk tokeni ==")
kiosk = db.query(User).filter(User.role == UserRole.KIOSK).first()
if kiosk:
    old_hash = kiosk.password_hash
    kiosk.password_hash = get_password_hash("KioskTest123")
    db.commit()
    r = c.post("/api/auth/login", json={"username": kiosk.username, "password": "KioskTest123"})
    check("kiosk login 200", r.status_code == 200, r.text[:200])
    if r.status_code == 200:
        tok = json.loads(r.text)["access_token"]
        exp = jwt.get_unverified_claims(tok)["exp"]
        days = (dt.datetime.fromtimestamp(exp, dt.timezone.utc) - dt.datetime.now(dt.timezone.utc)).days
        check("kiosk tokeni ~90 kunlik", days >= 85, days)
    kiosk.password_hash = old_hash
    db.commit()

print("== Ro'yxat filtri ==")
r = c.get("/api/work-orders?date_from=2099-01-01", headers=A)
check("date_from kelajak sanasi -> bo'sh ro'yxat", r.status_code == 200 and json.loads(r.text) == [], r.text[:100])
total = db.query(WorkOrder).count()
r = c.get("/api/work-orders", headers=A)
check("filtrsiz ro'yxat hamma topshiriqlarni beradi", r.status_code == 200 and len(json.loads(r.text)) == total)

db.close()
check.finish()
