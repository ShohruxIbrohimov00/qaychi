"""TXK jadvali — moto-soat hisoblagichi bo'yicha (app/services/txk_cycle.py).

Ishga tushirish (backend papkasidan): myenv\\Scripts\\python.exe tests\\run_all.py
"""
import json
import os
import sys
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker  # noqa: E402
prepare_test_db("test_txk_cycle")

from app.main import app  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import Machine, User, UserRole  # noqa: E402
from app.core.security import create_access_token  # noqa: E402
from app.services.txk_cycle import (  # noqa: E402
    CalibrationError, apply_txk_performed, calibrate_cycle, due_txk, last_served_point, schedule_for,
)

check = Checker()


def mach(hours, moto, extra=()):
    secs = [N(id=i, hour=h, txk_type=f"TXK-{h}", section_type="recurring", sort_order=0) for i, h in enumerate(hours)]
    secs += [N(id=100 + i, hour=h, txk_type=t, section_type=k, sort_order=0) for i, (h, t, k) in enumerate(extra)]
    return N(moto_hours=moto, reglament=N(sections=secs), last_txk_hours=None, last_txk_type=None,
             last_txk_date=None, next_txk_hours=None, next_txk_type=None)


def seq(m, upto):
    s = schedule_for(m)
    return " ".join(s.point_type(p)[4:] for p in range(250, upto + 1, 250))


def nxt(m):
    return (m.next_txk_type, m.next_txk_hours)


print("== Nuqta turi: eng katta bo'luvchi reglament bo'limi ==")
check("1000-reglament", seq(mach([250, 500, 1000], 0), 2000) == "250 500 250 1000 250 500 250 1000")
check("1500 bo'limi chiqadi", seq(mach([250, 500, 1000, 1500, 2000, 6000], 0), 6000).split()[5] == "1500")
check("3000 -> TXK-3000 (4000-reglament)", seq(mach([250, 500, 1000, 2000, 3000, 4000], 0), 3000).split()[-1] == "3000")
check("8000 / 15000 bo'limlari", schedule_for(mach([250, 500, 1000, 2000, 4000, 8000, 15000], 0)).point_type(8000) == "TXK-8000"
      and schedule_for(mach([250, 500, 1000, 2000, 4000, 8000, 15000], 0)).point_type(15000) == "TXK-15000")
check("reglament bo'lmasa 250/500/1000", seq(N(moto_hours=0, reglament=None), 1000) == "250 500 250 1000")
m = mach([250, 500, 1000], 0, extra=[(50, "TXK-50", "recurring"), (250, "TXK-250-Dastlabki", "initial")])
check("50 va Dastlabki jadvalga kirmaydi", seq(m, 1000) == "250 500 250 1000")
check("TXK-250 yo'q reglament: 250 da TXK yo'q", seq(mach([500, 1000], 0), 1000).startswith("500") if False else
      schedule_for(mach([500, 1000], 0)).point_type(250) is None)

print("== Hisoblagich: kechikish/erta bajarish jadvalni surmaydi ==")
g = [250, 500, 1000, 1500, 2000, 6000]
m = mach(g, 1300); calibrate_cycle(m, 1300)
check("1300 kiritildi -> oxirgi TXK-250 (1250), keyingi TXK-1500 @1500", (m.last_txk_type, last_served_point(m), *nxt(m)) == ("TXK-250", 1250, "TXK-1500", 1500.0), (m.last_txk_type, nxt(m)))
m.moto_hours = 1530; apply_txk_performed(m, "TXK-1500", 1530, None)
check("TXK-1500 kech (1530) -> keyingi baribir 1750", nxt(m) == ("TXK-250", 1750.0), nxt(m))
apply_txk_performed(m, "TXK-1500", 1538, None)
check("o'sha TXK akt bilan (1538) — jadval o'zgarmaydi", nxt(m) == ("TXK-250", 1750.0) and m.last_txk_hours == 1538.0, (nxt(m), m.last_txk_hours))
check("eski TXK (1260) qo'llanmaydi", apply_txk_performed(m, "TXK-250", 1260, None) is False and nxt(m) == ("TXK-250", 1750.0))
m.moto_hours = 1700; apply_txk_performed(m, "TXK-250", 1700, None)
check("TXK-250 erta (1700) -> 1750 nuqtasi, keyingi 2000", (last_served_point(m), *nxt(m)) == (1750, "TXK-2000", 2000.0), (last_served_point(m), nxt(m)))

print("== Bir nechta TXK o'tkazib yuborilsa ==")
m = mach([250, 500, 1000], 1000); calibrate_cycle(m, 1000); m.moto_hours = 1830
d = due_txk(m)
check("1250/1500/1750 o'tkazildi -> kerakli TXK-500 (1500), kechikish 580", (d.txk_type, d.hours, d.overdue_by) == ("TXK-500", 1500, 580.0), d)
apply_txk_performed(m, d.txk_type, 1830, None)
check("  bajarilgach keyingi TXK-1000 @2000 (oradagi 250 lar qoplandi)", nxt(m) == ("TXK-1000", 2000.0), nxt(m))

m = mach(g, 1500); calibrate_cycle(m, 1500); m.moto_hours = 3100
d = due_txk(m)
check("1750..3000 o'tkazildi -> kerakli TXK-2000", (d.txk_type, d.hours) == ("TXK-2000", 2000), d)
apply_txk_performed(m, "TXK-2000", 3100, None)
check("  TXK-2000 3000 dagi TXK-1500 ni qoplamaydi -> keyingi TXK-1500 @3000", nxt(m) == ("TXK-1500", 3000.0), nxt(m))
apply_txk_performed(m, "TXK-1500", 3150, None)
check("  TXK-1500 bajarilgach -> TXK-250 @3250", nxt(m) == ("TXK-250", 3250.0), nxt(m))

m = mach(g, 4100)
d = due_txk(m)
check("kiritilmagan texnika: hisoblagich bo'yicha taxmin 4250", (d.txk_type, d.hours, d.is_forecast) == ("TXK-250", 4250, True), d)

print("== Qo'lda kiritish tekshiruvlari ==")
for args, label in [((5000,), "joriydan katta soat"), ((1300, "TXK-9999"), "jadvalda yo'q tur"), ((1300, "TXK-6000"), "turi soatga to'g'ri kelmaydi")]:
    try:
        calibrate_cycle(mach(g, 1400), *args); ok = False
    except CalibrationError:
        ok = True
    check(f"xato: {label}", ok)
m = mach(g, 1600); calibrate_cycle(m, 1490, "TXK-1500")
check("tur qo'lda: TXK-1500 @1490 (erta) -> 1500 nuqtasi", (last_served_point(m), *nxt(m)) == (1500, "TXK-250", 1750.0), (last_served_point(m), nxt(m)))

print("== API ==")
db = SessionLocal()
c = TestClient(app)
admin = db.query(User).filter(User.role == UserRole.ADMIN, User.is_active == True).first()  # noqa: E712
A = {"Authorization": "Bearer " + create_access_token({"sub": str(admin.id)})}
mm = db.query(Machine).filter(Machine.is_active == True, Machine.moto_hours > 1500).first()  # noqa: E712
moto = mm.moto_hours
hours = float(int((moto - 600) // 250) * 250 + 10)

r = c.post(f"/api/machines/{mm.id}/calibrate?dry_run=true", json={"hours": hours}, headers=A)
check("dry_run 200", r.status_code == 200, r.text[:300])
db.expire_all()
check("dry_run bazaga yozmaydi", db.get(Machine, mm.id).last_txk_hours != hours)

r = c.post(f"/api/machines/{mm.id}/calibrate", json={"hours": hours}, headers=A)
d = json.loads(r.text) if r.status_code == 200 else {}
check("calibrate 200", r.status_code == 200, r.text[:300])
check("keyingi TXK hisoblagich nuqtasida (250 ga karrali)", d.get("next_txk_hours", 1) % 250 == 0, d.get("next_txk_hours"))
check("kechikkan va kerakli TXK ko'rsatiladi", d.get("is_txk_overdue") is True and d.get("due_txk_type"), (d.get("is_txk_overdue"), d.get("due_txk_type")))
check("txk_schedule qaytadi", len(d.get("txk_schedule") or []) >= 1)

r = c.post(f"/api/machines/{mm.id}/calibrate", json={"hours": moto + 100}, headers=A)
check("kelajakdagi soat -> 400", r.status_code == 400, r.text[:200])
r = c.patch(f"/api/machines/{mm.id}", json={"next_txk_hours": 1, "location": "X"}, headers=A)
d2 = json.loads(r.text) if r.status_code == 200 else {}
check("PATCH sikl maydonlarini o'zgartira olmaydi", d2.get("next_txk_hours") == d.get("next_txk_hours"), d2.get("next_txk_hours"))

r = c.post(f"/api/machines/{mm.id}/calibrate", json={"hours": None}, headers=A)
d = json.loads(r.text) if r.status_code == 200 else {}
check("bo'sh -> moslash bekor, taxmin ko'rsatiladi", r.status_code == 200 and d.get("last_txk_hours") is None and d.get("next_txk_is_forecast") is True, r.text[:200])

worker = db.query(User).filter(User.role == UserRole.WORKER, User.is_active == True).first()  # noqa: E712
if worker:
    W = {"Authorization": "Bearer " + create_access_token({"sub": str(worker.id)})}
    r = c.post(f"/api/machines/{mm.id}/calibrate", json={"hours": hours}, headers=W)
    check("ishchi moslay olmaydi -> 403", r.status_code == 403, r.status_code)

r = c.get("/api/maintenance-plans/engineer/cabinet", headers=A)
check("muhandis kabineti 200", r.status_code == 200, r.text[:300])

check.finish()
