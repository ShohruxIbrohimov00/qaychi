"""Ehtiyot qismlar: katalog (takrorlarsiz), ko'p modelga biriktirish, reglamentga ulanish.

Ishga tushirish (backend papkasidan): myenv\\Scripts\\python.exe tests\\run_all.py
"""
import os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # tests/_common.py
TEST_DB = prepare_test_db("test_consumables")

from app.main import app
from app.database import SessionLocal
from app.models import Consumable, ConsumableModel, MachineConsumable, PartItem, User, UserRole, Machine
from app.core.security import create_access_token
from app.core.model_key import model_key

check = Checker()
env = dict(os.environ, PYTHONIOENCODING="utf-8")

print("== Eski ma'lumotni ko'chirish ==")
r = subprocess.run([sys.executable, "scripts/migrate_consumables.py", "--apply"], capture_output=True, text=True, env=env, encoding="utf-8")
check("ko'chirish xatosiz", r.returncode == 0, r.stderr[-400:])
db = SessionLocal()
old = db.query(MachineConsumable).count()
items = db.query(Consumable).count()
links = db.query(ConsumableModel).count()
print(f"   eski: {old} yozuv -> katalog: {items}, bog'lanish: {links}")
if old >= 500:
    # Eski jadval har bir texnikaga nusxalangan bazada (lokal) katalog ancha ixcham bo'lishi kerak
    check("katalog eski yozuvlardan ancha kichik (takrorlar yo'q)", 0 < items < old / 5, (items, old))
else:
    # Kichik eski jadval (masalan server): katalog import bilan to'ldirilgan bo'lishi mumkin — takror nom yo'qligini tekshiramiz
    from app.services.consumables import _n as _cn
    keys = [(_cn(c.name), c.consumable_type, _cn(c.brand), _cn(c.part_number)) for c in db.query(Consumable).all()]
    check("katalogda takror yozuv yo'q", items > 0 and len(keys) == len(set(keys)), (items, len(set(keys))))
dups = db.execute(__import__("sqlalchemy").text(
    "select count(*) from (select consumable_id, model_key, interval_hours, count(*) c from consumable_models group by 1,2,3 having c>1)"
)).scalar()
check("qism × model × davriylik takrorlanmaydi", dups == 0, dups)
r2 = subprocess.run([sys.executable, "scripts/migrate_consumables.py", "--apply"], capture_output=True, text=True, env=env, encoding="utf-8")
db.expire_all()
check("qayta ishga tushirish hech narsa qo'shmaydi", db.query(Consumable).count() == items and db.query(ConsumableModel).count() == links)
linked_parts = db.query(PartItem).filter(PartItem.consumable_id.isnot(None)).count()
check("reglament materiallarining ko'pchiligi katalogga ulandi", linked_parts > db.query(PartItem).count() * 0.9, linked_parts)

print("== Bir xil nomli qismlarni birlashtirish ==")
r = subprocess.run([sys.executable, "scripts/merge_consumables.py", "--apply"], capture_output=True, text=True, env=env, encoding="utf-8")
check("birlashtirish xatosiz", r.returncode == 0, r.stderr[-400:])
db.expire_all()
from app.services.consumables import _n
names = [_n(i.name) for i in db.query(Consumable).all()]
check("katalogda bir xil nomli qism qolmadi", len(names) == len(set(names)), len(names) - len(set(names)))
check("brendlarda texnika markasi qolmadi (hammasi bo'sh)", db.query(Consumable).filter(Consumable.brand.isnot(None)).count() == 0)
dups = db.execute(__import__("sqlalchemy").text(
    "select count(*) from (select consumable_id, model_key, interval_hours, count(*) c from consumable_models group by 1,2,3 having c>1)"
)).scalar()
check("birlashtirilgandan keyin ham bog'lanishlar takrorlanmaydi", dups == 0, dups)
n_items = db.query(Consumable).count()
r = subprocess.run([sys.executable, "import_793D.py"], capture_output=True, text=True, env=env, encoding="utf-8")
db.expire_all()
check("import qayta ishlaganda brend bo'yicha nusxa YARATMAYDI", r.returncode == 0 and db.query(Consumable).count() == n_items, (n_items, db.query(Consumable).count(), r.stderr[-300:]))

admin = db.query(User).filter(User.role == UserRole.ADMIN).first()
A = {"Authorization": "Bearer " + create_access_token({"sub": str(admin.id)})}
c = TestClient(app)

print("== Katalog API ==")
r = c.post("/api/consumables/catalog", json={
    "name": "Test filtr  XYZ", "consumable_type": "filter", "brand": "TestBrand", "part_number": "TB-1", "unit": "dona",
    "models": [{"manufacturer": "БелАЗ", "model": "7555В"}, {"manufacturer": "CAT", "model": "793D"}],
    "quantity": 2, "interval_hours": 500,
}, headers=A)
check("yangi qism + 2 ta modelga biriktirish (201)", r.status_code == 201, r.text[:300])
item = json.loads(r.text)
check("2 ta model bog'lanishi", len(item["models"]) == 2, item["models"])
check("marka/model toza yozildi", any(l["manufacturer"] == "BelAZ" and l["model"] == "7555B" for l in item["models"]))

r = c.post("/api/consumables/catalog", json={"name": "test filtr xyz", "consumable_type": "filter", "brand": "testbrand", "part_number": "TB-1",
                                             "models": [{"manufacturer": "KOMATSU", "model": "HD785-7"}], "interval_hours": 500}, headers=A)
again = json.loads(r.text)
check("xuddi shu qism qayta kiritilsa yangi nusxa YARATILMAYDI", again["id"] == item["id"] and len(again["models"]) == 3, (again["id"], item["id"]))

r = c.post(f"/api/consumables/catalog/{item['id']}/links", json={"models": [{"manufacturer": "CAT", "model": "793D"}], "quantity": 5, "interval_hours": 500}, headers=A)
d = json.loads(r.text)
check("mavjud bog'lanishga qayta biriktirish takrorlamaydi, faqat miqdorni yangilaydi",
      len(d["models"]) == 3 and any(l["model"] == "793D" and l["quantity"] == 5 for l in d["models"]))

r = c.get("/api/consumables?manufacturer=BelAZ&model=7555B", headers=A)
rows = json.loads(r.text)
check("model bo'yicha tekis ro'yxat (yozilish farqiga qaramay)", any(x["id"] == item["id"] for x in rows), r.status_code)

r = c.patch(f"/api/consumables/catalog/{item['id']}", json={"name": "Test filtr YANGI"}, headers=A)
check("nomni o'zgartirish barcha modellarda bitta joyda", r.status_code == 200 and json.loads(r.text)["name"] == "Test filtr YANGI")

link_id = next(l["id"] for l in d["models"] if l["model"] == "HD785-7")
check("modeldan uzish", c._req("DELETE", f"/api/consumables/links/{link_id}", headers=A).status_code == 204)

print("== Reglament punktiga material: katalogga ulanadi va modelga avtomatik bog'lanadi ==")
reg_models = json.loads(c.get("/api/reglaments/models", headers=A).text)
target = next(m for m in reg_models if m["reglament_id"] and m["key"] == model_key("CAT", "793D"))
detail = json.loads(c.get(f"/api/reglaments/{target['reglament_id']}", headers=A).text)
sec = next(s for s in detail["sections"] if s["hour"] == 1000) if any(s["hour"] == 1000 for s in detail["sections"]) else detail["sections"][0]
new_item = json.loads(c.post("/api/consumables/catalog", json={"name": "Faqat test moyi", "consumable_type": "oil", "unit": "litr"}, headers=A).text)
r = c.post(f"/api/reglaments/sections/{sec['id']}/works", json={
    "item_number": "1", "name": "Test ish materiali bilan", "work_type": "replace", "norm_hours": 1,
    "parts": [{"consumable_id": new_item["id"], "name": "x", "quantity": 7, "unit": "litr"}],
}, headers=A)
check("ish materiali bilan qo'shildi", r.status_code == 201, r.text[:300])
part = json.loads(r.text)["parts"][0]
check("material katalog qismiga ulandi (nomi katalogdan)", part["consumable_id"] == new_item["id"] and part["name"] == "Faqat test moyi", part)
cat_item = next(i for i in json.loads(c.get("/api/consumables/catalog", headers=A).text) if i["id"] == new_item["id"])
check("qism shu modelga bo'lim davriyligi bilan avtomatik biriktirildi",
      any(l["model_key"] == target["key"] and l["interval_hours"] == sec["hour"] and l["quantity"] == 7 for l in cat_item["models"]), cat_item["models"])
r = c._req("DELETE", f"/api/consumables/catalog/{new_item['id']}", headers=A)
check("reglamentda ishlatilgan qismni o'chirib bo'lmaydi", r.status_code == 400, r.status_code)

print("== Muhandis kabineti: texnika o'z modelining qismlarini oladi ==")
r = c.get("/api/maintenance-plans/engineer/cabinet", headers=A)
check("kabinet 200", r.status_code == 200, r.text[:200])

db.close()
check.finish()
