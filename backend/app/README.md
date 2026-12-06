# UAT Monitoring — Backend

FastAPI + SQLAlchemy + Alembic. Baza: SQLite (`app.db`) yoki PostgreSQL.

## Tez boshlash (Windows)

```powershell
# 1. Virtual muhit
python -m venv myenv
myenv\Scripts\activate

# 2. Paketlar (oflayn bo'lsa: pip install --no-index --find-links python_wheels -r requirements.txt)
pip install -r requirements.txt

# 3. Sozlamalar
copy .env.example .env      # keyin .env ni to'ldiring

# 4. Baza sxemasi — FAQAT Alembic orqali
alembic upgrade head

# 5. Ishga tushirish
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Muhim qoidalar

- **Baza sxemasi faqat Alembic bilan o'zgaradi.** Model o'zgarsa:
  `alembic revision --autogenerate -m "izoh"` → tekshiring → `alembic upgrade head`.
  Server ishga tushganda baza oxirgi migratsiyada ekanligini tekshiradi
  (production'da mos kelmasa ishga tushmaydi).
- **Vaqt:** barcha vaqtlar Toshkent vaqtida (UTC+5) saqlanadi (`app/core/utils.py: now_tashkent`).
- **Moto-soat sinxronizatsiyasi** (MS SQL Taksirovka, 08:30 va 20:30) server ichida ishlaydi.
  `uvicorn --workers N` bilan ishlatilsa, faqat bitta jarayonda `SCHEDULER_ENABLED=true` qoldiring.
- **Production `.env`:** `ENVIRONMENT=production`, `DEBUG=false`, uzun tasodifiy `SECRET_KEY`,
  kuchli `ADMIN_PASSWORD`, `ALLOWED_ORIGINS` da server manzili.

## 24/7 ishlatish

- **Xizmat sifatida o'rnatish (Windows, NSSM):** `deploy\install-services.ps1` (Administrator).
  Backend va frontend Windows yonganda o'zi ishga tushadi, yiqilsa 5 soniyada qayta tushadi.
  Production'da `--reload` ISHLATILMAYDI.
- **Zaxira:** har kuni 03:00 da `backend\backups\app_YYYYMMDD_HHMM.db` (oxirgi 14 tasi saqlanadi).
  Tiklash: xizmatni to'xtating → nusxani `app.db` o'rniga qo'ying (`app.db-wal`, `app.db-shm` ni o'chiring) → ishga tushiring.
- **Loglar:** `backend\logs\app.log` (10 MB x 5), xizmat chiqishi `logs\` da.
- **Monitoring:** `GET /api/health` — baza ishlamasa 503 qaytaradi.

## Testlar

```powershell
myenv\Scripts\python.exe tests\run_all.py
```
Testlar `app.db` ning vaqtinchalik NUSXASIDA ishlaydi, haqiqiy bazaga tegmaydi.
Serverga yangi versiya qo'yishdan oldin har doim ishga tushiring.

## Xizmat skriptlari

- `scripts/backfill_shift_links.py` — eski topshiriq/dalolatnomalarni smena va brigadaga bog'lash
  (oddiy ishga tushirish faqat ko'rsatadi, `--apply` bazaga yozadi).

## Muhim fayllar

- `app/services/act_builder.py` — dalolatnoma yaratishning yagona joyi.
- `app/services/shift_link.py` — topshiriq/aktni smena va brigadaga bog'lash.
- `app/services/txk_cycle.py` — TXK sikli (keyingi TXK hisoblash).
- `app/core/deps.py` — autentifikatsiya va rol tekshiruvlari.
- `app/core/html_sanitize.py` — rich-text HTML ni tozalash (XSS himoyasi).
