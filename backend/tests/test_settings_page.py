"""Tizim sozlamalari sahifasi (frontend/app/sozlamalar) ishlatadigan barcha API lar.

Frontend yuboradigan payloadlar aynan sahifadagidek yuboriladi (baza NUSXASIDA).
Ishga tushirish (backend papkasidan): myenv\\Scripts\\python.exe tests\\run_all.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # noqa: E402
prepare_test_db("test_settings_page")

from app.main import app  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import User, UserRole  # noqa: E402
from app.core.security import create_access_token  # noqa: E402

check = Checker()
db = SessionLocal()
c = TestClient(app)
tok = lambda u: {"Authorization": "Bearer " + create_access_token({"sub": str(u.id)})}  # noqa: E731
admin = db.query(User).filter(User.role == UserRole.ADMIN, User.is_active == True).first()  # noqa: E712
A = tok(admin)


def delete(url):
    return c._req("DELETE", url, headers=A)


def body(r):
    try:
        return json.loads(r.text)
    except Exception:
        return None


print("== GET: sahifa ochilganda yuklanadiganlar ==")
for url in ["/api/roles", "/api/professions", "/api/machines?active_only=true",
            "/api/workers?active_only=true", "/api/brigades?active_only=true",
            "/api/safety-measures", "/api/reasons?active_only=false", "/api/settings"]:
    r = c.get(url, headers=A)
    check(f"GET {url} 200", r.status_code == 200, f"{r.status_code} {r.text[:200]}")

print("== Rollar ==")
roles = body(c.get("/api/roles", headers=A)) or []
if roles:
    code = roles[0]["code"]
    r = c.patch(f"/api/roles/{code}", json={"name": roles[0]["name"], "description": roles[0].get("description") or ""}, headers=A)
    check("PATCH /api/roles/{code} 200", r.status_code == 200, r.text[:200])

print("== Kasblar ==")
r = c.post("/api/professions", json={"name": "Test kasb ZZ"}, headers=A)
check("POST /api/professions 201/200", r.status_code in (200, 201), r.text[:200])
pid = (body(r) or {}).get("id")
if pid:
    r = c.patch(f"/api/professions/{pid}", json={"name": "Test kasb ZZ2"}, headers=A)
    check("PATCH professions nom", r.status_code == 200, r.text[:200])
    r = c.patch(f"/api/professions/{pid}", json={"is_active": False}, headers=A)
    check("PATCH professions is_active", r.status_code == 200 and body(r)["is_active"] is False, r.text[:200])
    r = delete(f"/api/professions/{pid}")
    check("DELETE professions", r.status_code in (200, 204), r.text[:200])

print("== Texnikalar ==")
# Sahifa: yangi texnika formasi, moto-soat bo'sh qoldirilsa "" yuboriladi
form = {"garage_number": "T-ZZ1", "manufacturer": "BelAZ", "model": "7555B",
        "location": "TXK uchastkasi", "moto_hours": "", "is_active": True}
r = c.post("/api/machines", json=form, headers=A)
check("POST /api/machines (moto-soat bo'sh) qabul qilinadi", r.status_code in (200, 201), f"{r.status_code} {r.text[:300]}")
form["moto_hours"] = 100
form["garage_number"] = "T-ZZ2"
r = c.post("/api/machines", json=form, headers=A)
check("POST /api/machines (moto-soat bilan) 201", r.status_code in (200, 201), f"{r.status_code} {r.text[:300]}")
m = body(r) or {}
if m.get("id"):
    # Sahifa tahrirda faqat forma maydonlarini yuboradi; moto-soat maydoni o'chirilgan
    edited = {"garage_number": m["garage_number"], "manufacturer": m["manufacturer"],
              "model": m["model"], "location": "Yangi joy", "is_active": True}
    r = c.patch(f"/api/machines/{m['id']}", json=edited, headers=A)
    check("PATCH /api/machines 200", r.status_code == 200, f"{r.status_code} {r.text[:300]}")
    out = body(r) or {}
    check("PATCH: joy saqlandi", out.get("location") == "Yangi joy", out.get("location"))
    check("PATCH: moto-soat o'zgarmadi", out.get("moto_hours") == 100, out.get("moto_hours"))
    r = delete(f"/api/machines/{m['id']}")
    check("DELETE /api/machines", r.status_code in (200, 204), f"{r.status_code} {r.text[:200]}")

print("== Brigadalar ==")
r = c.post("/api/brigades", json={"name": "Test brigada ZZ", "leader_id": None}, headers=A)
check("POST /api/brigades", r.status_code in (200, 201), r.text[:200])
bid = (body(r) or {}).get("id")

print("== Xodimlar ==")
prof = (body(c.get("/api/professions", headers=A)) or [{"name": "Chilangar"}])[0]["name"]
payload = {"tabel_number": "ZZ9001", "full_name": "Test Xodim", "profession": prof, "rank": 3,
           "brigade_id": bid, "is_active": True, "is_field_worker": True, "rfid_card": None}
r = c.post("/api/workers", json=payload, headers=A)
check("POST /api/workers", r.status_code in (200, 201), f"{r.status_code} {r.text[:300]}")
wid = (body(r) or {}).get("id")
if wid:
    r = c.patch(f"/api/workers/{wid}", json={"rfid_card": "ZZRFID01"}, headers=A)
    check("PATCH workers rfid", r.status_code == 200, r.text[:200])
    r = c.patch(f"/api/workers/{wid}", json=dict(payload, full_name="Test Xodim 2"), headers=A)
    check("PATCH workers to'liq", r.status_code == 200, r.text[:200])
    acc = dict(payload, username="zz_test_user", password="Zz-test-12345", system_role="worker")
    r = c.patch(f"/api/workers/{wid}", json=acc, headers=A)
    check("PATCH workers + akkaunt", r.status_code == 200, f"{r.status_code} {r.text[:300]}")
    r = delete(f"/api/workers/{wid}")
    check("DELETE workers", r.status_code in (200, 204), r.text[:200])
if bid:
    r = c.patch(f"/api/brigades/{bid}", json={"name": "Test brigada ZZ2", "leader_id": None}, headers=A)
    check("PATCH brigades", r.status_code == 200, r.text[:200])
    r = delete(f"/api/brigades/{bid}")
    check("DELETE brigades", r.status_code in (200, 204), r.text[:200])

print("== Xavfsizlik qoidalari ==")
sm = {"code": None, "title": "Test qoida ZZ", "description": None,
      "content": "<p><b>Qoida</b> matni</p>", "hazard_group": 2}
r = c.post("/api/safety-measures", json=sm, headers=A)
check("POST /api/safety-measures", r.status_code in (200, 201), f"{r.status_code} {r.text[:300]}")
sid = (body(r) or {}).get("id")
if sid:
    r = c.patch(f"/api/safety-measures/{sid}", json=dict(sm, title="Test qoida ZZ2"), headers=A)
    check("PATCH safety-measures", r.status_code == 200, r.text[:200])
    r = delete(f"/api/safety-measures/{sid}")
    check("DELETE safety-measures", r.status_code in (200, 204), r.text[:200])

print("== Sabablar ==")
r = c.post("/api/reasons", json={"category": "master", "kind": "not_done", "name": "Test sabab ZZ"}, headers=A)
check("POST /api/reasons", r.status_code in (200, 201), f"{r.status_code} {r.text[:300]}")
rid = (body(r) or {}).get("id")
if rid:
    r = c.patch(f"/api/reasons/{rid}", json={"name": "Test sabab ZZ2"}, headers=A)
    check("PATCH reasons nom", r.status_code == 200, r.text[:200])
    r = c.patch(f"/api/reasons/{rid}", json={"is_active": False}, headers=A)
    check("PATCH reasons is_active", r.status_code == 200, r.text[:200])

print("== Umumiy sozlamalar ==")
s = body(c.get("/api/settings", headers=A)) or {}
r = c.post("/api/settings", json=s, headers=A)
check("POST /api/settings 200", r.status_code == 200, f"{r.status_code} {r.text[:300]}")

check.finish()
