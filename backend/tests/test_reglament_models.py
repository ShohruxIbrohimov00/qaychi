"""Reglament = marka/model: nomlarni bir xil qilish, avtomatik bog'lanish, model ro'yxati.

Ishga tushirish (backend papkasidan): myenv\\Scripts\\python.exe tests\\run_all.py
"""
import os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # tests/_common.py
TEST_DB = prepare_test_db("test_reglament_models")

from app.core.model_key import model_key, canonical_brand, canonical_model
from app.main import app
from app.database import SessionLocal
from app.models import Machine, Reglament, User, UserRole
from app.core.security import create_access_token

check = Checker()

print("== model_key ==")
check("BelAZ = БелАЗ", model_key("BelAZ", "7555B") == model_key("БелАЗ", "7555В"))
check("CAT = САТ, '-D10 T2' = 'D10T2'", model_key("САТ", "-D10 T2") == model_key("CAT", "D10T2"))
check("L-150 = L150", model_key("Volvo", "L-150") == model_key("VOLVO", "L150"))
check("D10T != D10T2", model_key("CAT", "D10T") != model_key("CAT", "D10T2"))
check("ruscha model nomi buzilmaydi", canonical_model("МА-12-ОП") == "МА-12-ОП")
check("marka sinonimi", canonical_brand("БелАЗ") == "BelAZ" and canonical_brand("Komatsu") == "KOMATSU")

print("== Ma'lumotlarni tuzatish skripti (NUSXADA) ==")
env = dict(os.environ, PYTHONIOENCODING="utf-8")
r = subprocess.run([sys.executable, "scripts/fix_reglament_models.py", "--apply"], capture_output=True, text=True, env=env, encoding="utf-8")
check("skript xatosiz ishladi", r.returncode == 0, r.stderr[-500:])

db = SessionLocal()
machines = db.query(Machine).filter(Machine.is_active == True).all()
regs = {model_key(x.manufacturer, x.model): x for x in db.query(Reglament).filter(Reglament.is_active == True).all()}
wrong = [m for m in machines if model_key(m.manufacturer, m.model) in regs and m.reglament_id != regs[model_key(m.manufacturer, m.model)].id]
check("reglamenti bor har bir texnika o'z reglamentiga bog'langan", not wrong, [(m.garage_number, m.model) for m in wrong[:5]])
keys = [model_key(x.manufacturer, x.model) for x in db.query(Reglament).filter(Reglament.is_active == True).all()]
check("bir modelga faqat bitta faol reglament", len(keys) == len(set(keys)))
d10 = [m for m in machines if model_key(m.manufacturer, m.model) == model_key("CAT", "D10T2")]
check("CAT D10T2 texnikalari (19 ta) reglamentga bog'landi", d10 and all(m.reglament_id for m in d10), len(d10))

admin = db.query(User).filter(User.role == UserRole.ADMIN).first()
A = {"Authorization": "Bearer " + create_access_token({"sub": str(admin.id)})}
c = TestClient(app)

print("== /api/reglaments/models ==")
r = c.get("/api/reglaments/models", headers=A)
check("200", r.status_code == 200, r.text[:200])
models = json.loads(r.text)
mkeys = [m["key"] for m in models]
check("har bir model bitta qator (dublikat yo'q)", len(mkeys) == len(set(mkeys)))
machine_keys = {model_key(m.manufacturer, m.model) for m in machines}
check("parkdagi barcha modellar ro'yxatda", machine_keys <= set(mkeys), len(machine_keys - set(mkeys)))

print("== Bo'sh modelga davriylik qo'shish (reglament avtomatik) ==")
empty = next((m for m in models if m["reglament_id"] is None and m["has_machines"]), None)
if empty:
    r = c.post("/api/reglaments", json={"manufacturer": empty["manufacturer"], "model": empty["model"]}, headers=A)
    check("ensure 200", r.status_code == 200, r.text[:200])
    rid = json.loads(r.text)["id"]
    r2 = c.post("/api/reglaments", json={"manufacturer": empty["manufacturer"].lower(), "model": empty["model"]}, headers=A)
    check("qayta chaqirish o'sha reglamentni qaytaradi (dublikat yaratmaydi)", json.loads(r2.text)["id"] == rid)
    r = c.post(f"/api/reglaments/{rid}/sections", json={"txk_type": "TXK-250", "hour": 250, "title": "Har 250 soatda", "section_type": "recurring", "works": []}, headers=A)
    check("bo'lim qo'shildi", r.status_code == 201, r.text[:200])
    db.expire_all()
    linked = db.query(Machine).filter(Machine.reglament_id == rid).count()
    check("shu modeldagi texnikalar reglamentga avtomatik bog'landi", linked == empty["machines_count"], (linked, empty["machines_count"]))

print("== Import qilingan nostandart davriylik (5000 soat) tahrirlanadi ==")
sec = c.get("/api/reglaments/models", headers=A)
rid = next(m["reglament_id"] for m in json.loads(sec.text) if m["key"] == model_key("CAT", "D10T2"))
detail = json.loads(c.get(f"/api/reglaments/{rid}", headers=A).text)
s5000 = next((s for s in detail["sections"] if s["hour"] == 5000), None)
if s5000:
    r = c.post(f"/api/reglaments/sections/{s5000['id']}/works", json={"item_number": "1", "name": "Test ishi", "work_type": "check", "norm_hours": 0.5}, headers=A)
    check("5000 soatlik bo'limga ish qo'shish mumkin", r.status_code == 201, r.text[:200])

print("== Yangi texnika avtomatik bog'lanadi ==")
r = c.post("/api/machines", json={"garage_number": "TEST-999", "manufacturer": "БелАЗ", "model": "7555В"}, headers=A)
check("texnika yaratildi", r.status_code == 201, r.text[:200])
if r.status_code == 201:
    d = json.loads(r.text)
    check("marka/model toza yozildi va reglamentga bog'landi",
          d["manufacturer"] == "BelAZ" and d["model"] == "7555B" and d["reglament_id"] == regs[model_key("BelAZ", "7555B")].id, (d["manufacturer"], d["model"], d["reglament_id"]))

db.close()
check.finish()
