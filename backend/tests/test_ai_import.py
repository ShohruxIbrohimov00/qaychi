"""AI (Gemini) orqali reglament yuklash — Gemini SOXTA javob bilan (internet va kalit kerak emas)."""
import io, json, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _common import prepare_test_db, TestClient, Checker
TEST_DB = prepare_test_db("test_ai_import")

from app.main import app
from app.database import SessionLocal
from app.models import User, UserRole, Reglament, ReglamentSection, ReglamentWork
from app.core.security import create_access_token
from app.config import get_settings
from app.services import ai_reglament as ai

check = Checker()
db = SessionLocal()
c = TestClient(app)
tok = lambda u: {"Authorization": "Bearer " + create_access_token({"sub": str(u.id), "tv": u.token_version or 0})}
admin = db.query(User).filter(User.role == UserRole.ADMIN, User.is_active == True).first()
master = db.query(User).filter(User.role == UserRole.MASTER, User.is_active == True).first()
A = tok(admin)

print("== Ruxsat va sozlama ==")
if master:
    r = c.get("/api/ai-import/status", headers=tok(master))
    check("usta AI import qila olmaydi", r.status_code == 403, r.status_code)
r = c.get("/api/ai-import/status", headers=A)
check("status 200", r.status_code == 200, r.text[:200])
settings = get_settings()
settings.GEMINI_API_KEY = ""
r = c.post_files("/api/ai-import/reglament/analyze", {"manufacturer": "TESTAI", "model": "X1"},
                 {"file": ("a.pdf", b"%PDF-1.4 test", "application/pdf")}, headers=A)
check("kalit yo'q — 503", r.status_code == 503, r.status_code)
settings.GEMINI_API_KEY = "test-key"

print("== Fayl tekshiruvi ==")
def raises(fn):
    try: fn(); return False
    except ai.AiImportError: return True
check(".doc rad etiladi", raises(lambda: ai.build_parts("a.doc", b"\xd0\xcf\x11\xe0")))
check("imzo mos kelmasa rad etiladi", raises(lambda: ai.build_parts("a.pdf", b"MZ\x90\x00 exe")))
check(".exe rad etiladi", raises(lambda: ai.build_parts("a.exe", b"MZ")))
p = ai.build_parts("a.pdf", b"%PDF-1.4 x")
check("PDF inline_data bo'lib ketadi", p and p[0]["inline_data"]["mime_type"] == "application/pdf")

def make_docx(rows):
    W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    cells = "".join("<w:tr>" + "".join(f"<w:tc><w:p><w:r><w:t>{c}</w:t></w:r></w:p></w:tc>" for c in r) + "</w:tr>" for r in rows)
    doc = f'<?xml version="1.0"?><w:document {W}><w:body><w:p><w:r><w:t>Регламент ТО каждые 250 м/ч для техники</w:t></w:r></w:p><w:tbl>{cells}</w:tbl></w:body></w:document>'
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("word/document.xml", doc)
        z.writestr("[Content_Types].xml", "<Types/>")
    return buf.getvalue()
docx = make_docx([["№", "Работа", "Материал"], ["1", "Замена масла ДВС", "Масло 40 л"]])
p = ai.build_parts("r.docx", docx)
check("Word jadvali matnga aylanadi", "Замена масла ДВС | Масло 40 л" in p[0]["text"], p[0]["text"][:200])

print("== Gemini soxta javobi bilan tahlil ==")
existing_work = (db.query(ReglamentWork).join(ReglamentSection).join(Reglament)
                 .filter(ReglamentWork.is_active == True, Reglament.is_active == True).first())
ex_sec = existing_work.section if existing_work else None
ex_reg = db.get(Reglament, ex_sec.reglament_id) if ex_sec else None

FAKE = {
    "cycle_hours": 2000,
    "sections": [
        {"hour": 250, "section_type": "recurring", "title": "ТО-250", "works": [
            {"item_number": "7", "name": "Замена  масла ДВС", "work_type": "replace", "norm_hours": 1.5,
             "description": None, "parts": [{"name": "Масло ДВС 15W40", "quantity": 40, "unit": "л", "consumable_type": "oil"},
                                            {"name": "", "quantity": 1, "unit": "dona", "consumable_type": "filter"}]},
            {"item_number": None, "name": "Смазка шарниров", "work_type": "grease_it", "norm_hours": "0.4",
             "description": "все точки", "parts": [{"name": "Литол-24", "quantity": None, "unit": "kg", "consumable_type": "grease"}]},
        ]},
        {"hour": 8, "section_type": "recurring", "title": "Ежесменное", "works": [
            {"name": "Осмотр", "work_type": "check", "parts": []}]},
        {"hour": 250, "section_type": "recurring", "title": "dup", "works": [
            {"name": "Проверка уровня ОЖ", "work_type": "check", "parts": []}]},
    ],
    "warnings": ["Davriylik 'ежесменно' topildi"],
}
calls = []
def fake_gemini(parts, prompt):
    calls.append((parts, prompt))
    return json.loads(json.dumps(FAKE))
ai.call_gemini = fake_gemini

r = c.post_files("/api/ai-import/reglament/analyze", {"manufacturer": "TESTAI", "model": "X1"},
                 {"file": ("r.docx", docx, "application/octet-stream")}, headers=A)
check("analyze 200", r.status_code == 200, r.text[:300])
out = json.loads(r.text) if r.status_code == 200 else {}
d = out.get("draft", {})
secs = d.get("sections", [])
s250 = next((s for s in secs if s["hour"] == 250), None)
check("bir xil bo'limlar birlashtirildi", s250 and len(s250["works"]) == 3, s250 and len(s250["works"]))
w0 = s250["works"][0] if s250 else {}
check("ism tozalandi", w0.get("name") == "Замена масла ДВС", w0.get("name"))
check("bo'sh material tashlandi, 'л' -> litr", len(w0.get("parts", [])) == 1 and w0["parts"][0]["unit"] == "litr", w0.get("parts"))
w1 = s250["works"][1] if s250 else {}
check("noma'lum ish turi -> check, grease -> sapol, qty null -> 1",
      w1.get("work_type") == "check" and w1["parts"][0]["consumable_type"] == "sapol" and w1["parts"][0]["quantity"] == 1, w1)
check("prompt ichida marka/model bor", calls and "TESTAI X1" in calls[-1][1])
prev = out.get("preview", {})
check("ruxsat etilmagan davriylik (8) xato sifatida ko'rsatiladi", any("8 soat" in p for p in prev.get("problems", [])), prev.get("problems"))
check("yangi model — reglament hali yo'q", prev.get("reglament_exists") is False)

print("== Saqlash ==")
r = c.post("/api/ai-import/reglament/apply", json={"manufacturer": "TESTAI", "model": "X1", "draft": d}, headers=A)
check("noto'g'ri davriylik bilan saqlanmaydi", r.status_code == 400, r.status_code)
for s in d["sections"]:
    if s["hour"] == 8:
        for w in s["works"]:
            w["include"] = False
r = c.post("/api/ai-import/reglament/apply", json={"manufacturer": "TESTAI", "model": "X1", "draft": d}, headers=A)
check("saqlash 200", r.status_code == 200, r.text[:300])
res = json.loads(r.text) if r.status_code == 200 else {}
reg = db.get(Reglament, res.get("reglament_id")) if res.get("reglament_id") else None
check("reglament yaratildi", reg is not None and reg.cycle_hours == 2000, res)
if reg:
    db.expire_all()
    works = [w for s in reg.sections for w in s.works]
    check("3 ta ish yozildi (8 soatlik tashlandi)", len(works) == 3 and all(s.hour == 250 for s in reg.sections), len(works))
    nums = sorted(int(w.item_number) for w in works)
    check("punkt raqamlari 250 diapazonida (1..99)", all(1 <= n <= 99 for n in nums) and 7 in nums, nums)
    hist = [h for w in works for h in w.history] if hasattr(works[0], "history") else []
    w_oil = next(w for w in works if w.name == "Замена масла ДВС")
    check("materiallar yozildi", len(w_oil.parts) == 1 and w_oil.parts[0].quantity == 40, [(p.name, p.quantity) for p in w_oil.parts])

r = c.post("/api/ai-import/reglament/preview", json={"manufacturer": "TESTAI", "model": "X1", "draft": d}, headers=A)
pv = json.loads(r.text)
check("qayta ko'rishda hammasi 'same'", pv["totals"]["same"] == 3 and pv["totals"]["new"] == 0, pv["totals"])
d2 = json.loads(json.dumps(d))
s250b = next(s for s in d2["sections"] if s["hour"] == 250)
s250b["works"][0]["norm_hours"] = 2.0
r = c.post("/api/ai-import/reglament/preview", json={"manufacturer": "TESTAI", "model": "X1", "draft": d2}, headers=A)
pv = json.loads(r.text)
check("me'yor farqi 'changed' deb ko'rinadi", pv["totals"]["changed"] == 1, pv["totals"])
r = c.post("/api/ai-import/reglament/apply", json={"manufacturer": "TESTAI", "model": "X1", "draft": d2}, headers=A)
db.expire_all()
w_oil = db.query(ReglamentWork).join(ReglamentSection).filter(ReglamentSection.reglament_id == reg.id, ReglamentWork.name == "Замена масла ДВС").first()
check("yangilash tanlanmasa mavjud ish o'zgarmaydi", r.status_code == 200 and w_oil.norm_hours == 1.5, w_oil.norm_hours)
r = c.post("/api/ai-import/reglament/apply", json={"manufacturer": "TESTAI", "model": "X1", "draft": d2, "update_existing": True}, headers=A)
db.expire_all()
w_oil = db.query(ReglamentWork).join(ReglamentSection).filter(ReglamentSection.reglament_id == reg.id, ReglamentWork.name == "Замена масла ДВС").first()
check("yangilash tanlansa me'yor o'zgaradi", r.status_code == 200 and w_oil.norm_hours == 2.0, w_oil.norm_hours)

if ex_reg and existing_work:
    st = getattr(ex_sec.section_type, "value", ex_sec.section_type)
    dd = {"cycle_hours": None, "warnings": [], "sections": [{"hour": ex_sec.hour, "section_type": st, "title": "x", "works": [
        {"name": existing_work.name, "work_type": getattr(existing_work.work_type, "value", existing_work.work_type),
         "norm_hours": existing_work.norm_hours, "parts": []}]}]}
    r = c.post("/api/ai-import/reglament/preview", json={"manufacturer": ex_reg.manufacturer, "model": ex_reg.model, "draft": dd}, headers=A)
    pv = json.loads(r.text)
    check("mavjud reglamentdagi ish 'same' deb topiladi", r.status_code == 200 and pv["reglament_exists"] and pv["totals"]["same"] == 1, pv.get("totals"))

db.close()
check.finish()
