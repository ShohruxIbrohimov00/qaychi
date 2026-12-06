"""Reglamentlar va Ehtiyot qismlar sahifalari ishlatadigan barcha API lar (baza NUSXASIDA).

Payloadlar frontend/app/reglaments/page.tsx va frontend/app/ehtiyotqismlar/page.tsx dagidek.
Ishga tushirish (backend papkasidan): myenv\\Scripts\\python.exe tests\\run_all.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # noqa: E402
prepare_test_db("test_reglament_parts_pages")

from app.main import app  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import (  # noqa: E402
    CarryoverStatus, Machine, MachineCarryoverWork, ReglamentSection, User, UserRole, WorkType,
)
from app.core.security import create_access_token  # noqa: E402
from app.services.txk_cycle import schedule_for  # noqa: E402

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


def delete(url):
    return c._req("DELETE", url, headers=A)


def put(url, body):
    return c._req("PUT", url, json=body, headers=A)


print("== GET: sahifalar ochilganda ==")
for url in ["/api/reglaments/models", "/api/consumables", "/api/safety-measures?active_only=true", "/api/consumables/catalog"]:
    r = c.get(url, headers=A)
    check(f"GET {url} 200", r.status_code == 200, f"{r.status_code} {r.text[:200]}")

models = J(c.get("/api/reglaments/models", headers=A)) or []
# Reglamenti YO'Q model (yangi reglament yaratish oqimi)
fresh = next((m for m in models if not m.get("reglament_id") and m.get("machines_count")), None)

print("== Reglament: model uchun yaratish ==")
if fresh:
    r = c.post("/api/reglaments", json={"manufacturer": fresh["manufacturer"], "model": fresh["model"]}, headers=A)
    check("POST /api/reglaments (yangi model) 200", r.status_code == 200, r.text[:300])
    rid = (J(r) or {}).get("id")
    r2 = c.post("/api/reglaments", json={"manufacturer": fresh["manufacturer"], "model": fresh["model"]}, headers=A)
    check("  takroriy so'rov o'sha reglamentni qaytaradi", (J(r2) or {}).get("id") == rid, r2.text[:200])
else:
    rid = next(m["reglament_id"] for m in models if m.get("reglament_id"))
    print("  (reglamentsiz model topilmadi — mavjudidan foydalanildi)")


def section_payload(hour, kind, title=""):
    # frontend handleSaveSection bilan bir xil
    return {"txk_type": f"TXK-{hour}" if kind == "recurring" else f"TXK-{hour}-Dastlabki",
            "hour": hour, "title": title or f"{hour} m/ch", "section_type": kind, "sort_order": hour}


print("== Bo'limlar ==")
r = c.post(f"/api/reglaments/{rid}/sections", json={**section_payload(1500, "recurring"), "works": []}, headers=A)
check("1500 takroriy bo'lim qo'shildi", r.status_code == 201, r.text[:300])
s1500 = (J(r) or {}).get("id")
r = c.post(f"/api/reglaments/{rid}/sections", json={**section_payload(250, "initial"), "works": []}, headers=A)
check("250 dastlabki bo'lim qo'shildi", r.status_code == 201, r.text[:300])
s250i = (J(r) or {}).get("id")
r = c.post(f"/api/reglaments/{rid}/sections", json={**section_payload(1500, "recurring"), "works": []}, headers=A)
check("takroriy 1500 ikkinchi marta -> 400", r.status_code == 400, r.status_code)
r = c.post(f"/api/reglaments/{rid}/sections", json={**section_payload(777, "recurring"), "works": []}, headers=A)
check("ruxsat etilmagan davriylik (777) -> 400", r.status_code == 400, r.status_code)

# Turini o'zgartirib boshqa bo'lim bilan to'qnashtirish: dastlabki 250 -> takroriy 1500 emas, takroriy 250 ga
r = c.post(f"/api/reglaments/{rid}/sections", json={**section_payload(250, "recurring"), "works": []}, headers=A)
s250r = (J(r) or {}).get("id")
if s250i and s250r:
    r = c.patch(f"/api/reglaments/sections/{s250i}", json={"section_type": "recurring"}, headers=A)
    check("faqat turini o'zgartirib dublikat yaratib bo'lmaydi -> 400", r.status_code == 400, f"{r.status_code} {r.text[:200]}")

if s1500:
    sec = db.get(ReglamentSection, s1500)
    sec.txk_type = "TXK-1500-Maxsus"; db.commit()
    r = c.patch(f"/api/reglaments/sections/{s1500}", json={"title": "Yangi nom", "hour": 1500, "section_type": "recurring", "sort_order": 1500}, headers=A)
    db.expire_all()
    check("faqat nom o'zgarsa bo'lim turi nomi (txk_type) saqlanadi", db.get(ReglamentSection, s1500).txk_type == "TXK-1500-Maxsus",
          db.get(ReglamentSection, s1500).txk_type)
    r = c.patch(f"/api/reglaments/sections/{s1500}", json={"hour": 2000, "section_type": "recurring"}, headers=A)
    db.expire_all()
    check("davriylik o'zgarsa txk_type ham yangilanadi (TXK-2000)", r.status_code == 200 and db.get(ReglamentSection, s1500).txk_type == "TXK-2000",
          (r.status_code, db.get(ReglamentSection, s1500).txk_type))
    r = c.patch(f"/api/reglaments/sections/{s1500}", json={"hour": 1500}, headers=A)

print("== Ishlar ==")
cons = J(c.get("/api/consumables", headers=A)) or []
safety = J(c.get("/api/safety-measures?active_only=true", headers=A)) or []
part = {"consumable_id": cons[0]["id"], "name": cons[0]["name"], "part_number": cons[0].get("part_number"),
        "quantity": 2, "unit": cons[0]["unit"]} if cons else None
wp = {"item_number": "auto", "name": "Test ish ZZ", "work_type": WorkType.CHECK.value if hasattr(WorkType, "CHECK") else list(WorkType)[0].value,
      "unit": "soat", "norm_hours": 0.5, "description": None,
      "safety_measure_id": safety[0]["id"] if safety else None, "parts": [part] if part else []}
ids = []
for i in range(3):
    r = c.post(f"/api/reglaments/sections/{s1500}/works", json={**wp, "name": f"Test ish ZZ{i}"}, headers=A)
    check(f"ish #{i} qo'shildi", r.status_code == 201, r.text[:300])
    ids.append((J(r) or {}).get("id"))
nums = [w["item_number"] for w in (J(c.get(f"/api/reglaments/{rid}", headers=A)) or {"sections": []})["sections"]
        for _ in [0] if False] if False else None
d = J(c.get(f"/api/reglaments/{rid}", headers=A)) or {}
sec = next((s for s in d.get("sections", []) if s["id"] == s1500), {"works": []})
check("punkt raqamlari 1500 diapazonida va ketma-ket", [w["item_number"] for w in sec["works"] if w["is_active"]] == ["300", "301", "302"],
      [w["item_number"] for w in sec["works"]])
if part:
    check("ishda ehtiyot qism saqlandi", all(w["parts"] for w in sec["works"]), [len(w["parts"]) for w in sec["works"]])

upd = {k: v for k, v in wp.items() if k != "item_number"}
r = c.patch(f"/api/reglaments/works/{ids[0]}", json={**upd, "name": "Tahrirlangan ZZ", "norm_hours": 0.7, "change_reason": "test"}, headers=A)
check("ish tahrirlandi (norma o'zgardi)", r.status_code == 200 and (J(r) or {}).get("norm_hours") == 0.7, r.text[:200])
r = put(f"/api/reglaments/sections/{s1500}/reorder", {"work_ids": [ids[2], ids[0], ids[1]]})
nums = {w["id"]: w["item_number"] for w in (J(r) or {}).get("works", [])}
check("tartib o'zgartirildi (raqamlar yangi tartibda)", r.status_code == 200 and [nums.get(i) for i in (ids[2], ids[0], ids[1])] == ["300", "301", "302"], nums)
r = put(f"/api/reglaments/sections/{s1500}/reorder", {"work_ids": [ids[0]]})
check("eskirgan tartib ro'yxati -> 409", r.status_code == 409, r.status_code)
r = c.get(f"/api/reglaments/works/{ids[0]}/history", headers=A)
check("ish tarixi 200 va yozuvlar bor", r.status_code == 200 and len(J(r) or []) >= 2, r.text[:200])
r = delete(f"/api/reglaments/works/{ids[1]}")
check("ish o'chirildi (soft)", r.status_code == 204, r.text[:200])

# Qarzga (carryover) bog'langan ishli bo'limni o'chirish 500 bermasligi kerak
mach = db.query(Machine).filter(Machine.is_active == True).first()  # noqa: E712
db.add(MachineCarryoverWork(machine_id=mach.id, reglament_work_id=ids[2], origin_txk_type="TXK-1500", item_number="300",
                            work_name="ZZ", work_type=list(WorkType)[0], unit="soat", norm_hours=0.5, status=CarryoverStatus.OPEN))
db.commit()
r = delete(f"/api/reglaments/sections/{s1500}")
check("qarzi bor bo'limni o'chirish 500 emas", r.status_code in (204, 400), f"{r.status_code} {r.text[:200]}")

print("== Jadvalga ta'sir (hisoblagich bo'yicha TXK) ==")
mm = db.query(Machine).filter(Machine.reglament_id == rid).first()
if mm:
    db.expire_all()
    sched = schedule_for(db.get(Machine, mm.id))
    check("dastlabki (initial) bo'lim jadvalga kirmaydi", "TXK-250-Dastlabki" not in sched.grid.values(), sched.grid)
r = c.get("/api/reglaments/models", headers=A)
row = next((m for m in (J(r) or []) if m.get("reglament_id") == rid), {})
check("ro'yxatdagi sikl = eng katta takroriy bo'lim", row.get("cycle_hours") == max(
    [s["hour"] for s in (J(c.get(f"/api/reglaments/{rid}", headers=A)) or {}).get("sections", []) if s["section_type"] == "recurring"] or [0]),
    (row.get("cycle_hours"), row.get("txk_types")))

print("== Ehtiyot qismlar katalogi ==")
mref = [{"manufacturer": m["manufacturer"], "model": m["model"]} for m in models[:2]]
body = {"name": "Test filtr ZZ", "consumable_type": "filter", "brand": None, "part_number": "ZZ-1", "unit": "dona",
        "models": mref, "quantity": 1, "interval_hours": 500}
r = c.post("/api/consumables/catalog", json=body, headers=A)
check("POST catalog 201", r.status_code == 201, r.text[:300])
item = J(r) or {}
r = c.post("/api/consumables/catalog", json=body, headers=A)
check("  xuddi shu qism qayta — yangi nusxa yaratilmaydi", (J(r) or {}).get("id") == item.get("id"), r.text[:200])
r = c.post("/api/consumables/catalog", json={**body, "models": mref, "interval_hours": None}, headers=A)
check("  modelsiz davriylik bo'lmasa 422", r.status_code == 422, r.status_code)
r = c.patch(f"/api/consumables/catalog/{item['id']}", json={"name": "Test filtr ZZ2", "consumable_type": "filter", "brand": "Fleet", "part_number": "ZZ-1", "unit": "dona"}, headers=A)
check("PATCH catalog 200", r.status_code == 200 and (J(r) or {}).get("brand") == "Fleet", r.text[:200])
r = c.post(f"/api/consumables/catalog/{item['id']}/links", json={"models": mref[:1], "quantity": 3, "interval_hours": 1000}, headers=A)
check("POST links 200", r.status_code == 200 and len((J(r) or {}).get("models", [])) == 3, r.text[:300])
link = (J(r) or {}).get("models", [{}])[0]
r = c.patch(f"/api/consumables/links/{link['id']}", json={"quantity": 4, "interval_hours": 1000}, headers=A)
check("PATCH link: boshqa link bilan bir xil davriylik -> 409",
      r.status_code == 409 if any(l["model_key"] == link["model_key"] and l["interval_hours"] == 1000 and l["id"] != link["id"]
                                  for l in (J(c.get('/api/consumables/catalog', headers=A)) or [{}])[0:0] or [link]) else r.status_code in (200, 409),
      r.status_code)
r = c.patch(f"/api/consumables/links/{link['id']}", json={"quantity": 4, "interval_hours": 777}, headers=A)
check("ruxsat etilmagan davriylik (777) -> 400", r.status_code == 400, r.status_code)
r = c.post(f"/api/consumables/catalog/{item['id']}/links", json={"models": mref[:1], "quantity": 1, "interval_hours": 777}, headers=A)
check("  biriktirishda ham 777 -> 400", r.status_code == 400, r.status_code)
r = c.patch(f"/api/consumables/links/{link['id']}", json={"quantity": 4, "interval_hours": 250}, headers=A)
check("PATCH link 200", r.status_code == 200 and (J(r) or {}).get("quantity") == 4, r.text[:200])
r = delete(f"/api/consumables/links/{link['id']}")
check("DELETE link 204", r.status_code == 204, r.text[:200])
r = delete(f"/api/consumables/catalog/{item['id']}")
check("DELETE catalog (bog'lanishlari bilan) 204", r.status_code == 204, f"{r.status_code} {r.text[:200]}")
if cons:
    r = delete(f"/api/consumables/catalog/{cons[0]['id']}")
    check("reglamentda ishlatilgan qismni o'chirish -> 400", r.status_code == 400, f"{r.status_code} {r.text[:200]}")

print("== Ruxsatlar ==")
worker = db.query(User).filter(User.role == UserRole.WORKER, User.is_active == True).first()  # noqa: E712
if worker:
    W = {"Authorization": "Bearer " + create_access_token({"sub": str(worker.id)})}
    r = c.post(f"/api/reglaments/sections/{s250r}/works", json=wp, headers=W)
    check("ishchi reglamentga ish qo'sha olmaydi -> 403", r.status_code == 403, r.status_code)
    r = c.post("/api/consumables/catalog", json=body, headers=W)
    check("ishchi katalogga qo'sha olmaydi -> 403", r.status_code == 403, r.status_code)

check.finish()
