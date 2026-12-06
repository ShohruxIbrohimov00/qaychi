# Serverga yangi versiyani qo'yish (Windows Server, proxy ortida)

Serverda internet (proxy) muammosi bo'lgani uchun **hamma narsa shu kompyuterda tayyorlanadi**,
serverga faqat fayllar ko'chiriladi. Serverda `npm install` ham, internetdan `pip install` ham kerak emas.

| Nima | Qayerda tayyor | Serverda qayerga |
|---|---|---|
| Frontend (statik sayt) | `frontend\out\` | `jurnal.mkb.dev` papkasi (sayt ildizi) |
| Backend kodi | `backend\` (pastdagi ro'yxat) | `jurnalbackend` papkasi |
| Python kutubxonalari (offline) | `deploy\python_wheels\` (49 ta, ~21 MB) | istalgan joy, masalan `jurnalbackend\python_wheels` |

---

## 0-qadam. Serverdagi bazani nusxalash (menga berish uchun)

Baza ishlab turganda nusxa olsangiz, oxirgi yozuvlar `app.db-wal` faylida qolib ketishi mumkin. Shuning uchun:

1. Backendni **qisqa vaqtga** to'xtating (NSSM xizmati bo'lsa):
   ```powershell
   Stop-Service JurnalBackend
   ```
   (Agar backend oddiy oynada ishlayotgan bo'lsa — o'sha oynada `Ctrl+C`.)
2. `jurnalbackend\app.db` ni nusxalang. Yonida `app.db-wal` / `app.db-shm` bo'lsa, ularni ham nusxalang.
3. Backendni qayta yoqing: `Start-Service JurnalBackend`.
4. Nusxani shu kompyuterga qo'ying: `D:\jurnal.mkb.dev\_server_db\app.db`.

> ❗ Serverda hozir **migratsiya qilmang**. Eski kod yangi sxema bilan ishlamasligi mumkin.
> Migratsiyani men nusxada qilib, tekshirib beraman. Serverda esa u yangi kod bilan **bir vaqtda** qilinadi (4-qadam).

Nusxani olgan paytingizdan boshlab serverga kiritilgan yangi ma'lumotlar (topshiriqlar, smenalar) yo'qolmasligi uchun
men tayyor bazani emas, **ko'chirish skriptini** beraman: u yangilash kuni serverdagi joriy bazaga qo'llanadi.

---

## 1-qadam. Zaxira (yangilash kuni, eng birinchi)

```powershell
Stop-Service JurnalBackend
$d = Get-Date -Format "yyyyMMdd_HHmm"
Copy-Item -Recurse "D:\server\www\jurnalbackend" "D:\_zaxira\jurnalbackend_$d"
Copy-Item -Recurse "D:\server\www\jurnal.mkb.dev" "D:\_zaxira\jurnal.mkb.dev_$d"
```
(Papka yo'llarini o'zingiznikiga moslang.) Biror narsa chiqmasa — shu zaxirani qaytarib qo'yasiz.

## 2-qadam. Backend kodini almashtirish

`jurnalbackend` ichiga **faqat** shularni ko'chiring (ustidan yozib):

- `app\`
- `alembic\`
- `alembic.ini`
- `requirements.txt`
- `scripts\`
- `tests\`

**TEGMANG (ustidan yozmang, o'chirmang):** `.env`, `app.db` (va `-wal`, `-shm`), `myenv\`, `logs\`, `backups\`, `uploads\`.

## 3-qadam. Kutubxonalar (internetsiz)

`deploy\python_wheels` papkasini serverga ko'chiring, keyin:

```powershell
cd D:\server\www\jurnalbackend
myenv\Scripts\python.exe --version
myenv\Scripts\python.exe -m pip install --no-index --find-links D:\server\www\jurnalbackend\python_wheels -r requirements.txt
```

- Python versiyasi **3.11.x** bo'lishi kerak (paketlar 3.11 uchun yig'ilgan). Boshqa versiya chiqsa, menga ayting.
- `--no-index` — internetga umuman chiqmaydi, proxy xalaqit bermaydi.
- Agar baribir internetdan o'rnatish kerak bo'lsa: `pip install --proxy http://PROXY_MANZIL:PORT -r requirements.txt`.

## 4-qadam. Baza: migratsiya va ma'lumotlarni ko'chirish (bitta skript)

> Avval 5-qadamdagi `.env` ni tekshirib oling — skript oxirida backendni yoqadi.

Serverdagi bazaning nusxasida (2026-11-23) to'liq sinalgan. Topilgan holat:
serverda noma'lum `360827986822` migratsiya belgisi va yarim qolgan `_alembic_tmp_machines` jadvali bor —
sxema aslida `ed7862ae73a9` ga mos, skript buni o'zi to'g'rilaydi.

Serverga ko'chiring:
- `deploy\upgrade_server.ps1` → istalgan joyga (masalan `D:\server\www\jurnalbackend\upgrade_server.ps1`)
- `deploy\catalog_export.json` → `D:\server\www\jurnalbackend\catalog_export.json`
  (reglamentlar, ehtiyot qismlar, sabablar; shu kompyuterda reglamentni o'zgartirsangiz, qayta yarating:
  `cd backend ; myenv\Scripts\python.exe scripts\export_catalog.py`)

Administrator PowerShell:
```powershell
cd D:\server\www\jurnalbackend
powershell -ExecutionPolicy Bypass -File .\upgrade_server.ps1 -BackendDir D:\server\www\jurnalbackend -DryRun
```
`-DryRun` — bazaning NUSXASIDA hammasini bajarib natijani ko'rsatadi, asl bazaga tegmaydi.
Xato bo'lmasa, haqiqiysi:
```powershell
powershell -ExecutionPolicy Bypass -File .\upgrade_server.ps1 -BackendDir D:\server\www\jurnalbackend
```
Skript: xizmatni to'xtatadi → `backups\before_upgrade_<sana>\` ga zaxira oladi → migratsiya → 6 ta ma'lumot skripti →
reglament/ehtiyot qism importi → baza butunligi tekshiruvi → xizmatni yoqib `/api/health` ni tekshiradi.
Biror qadam xato bersa — o'sha joyda to'xtaydi va zaxira qayerdaligini yozadi.

Kutiladigan natija (18-noyabrgacha bo'lgan nusxada, WAL bilan): 64 ta yangi reglament, 3185 ta ish, 157 ta ehtiyot qism,
13 ta sabab; reglamentga bog'langan texnika 77 → 286. Serverdagi KOMATSU 830E-1AC / 860E-1K va BelAZ 75310 reglamentlari,
topshiriqlar, dalolatnomalar, smenalar, foydalanuvchilarga tegilmaydi.

Sabablar: serverda kiritilgan 4 ta sabab ham qoladi (jami 17 ta). Ma'nosi bir xillarini (masalan "materiallar yuq" va
"Ehtiyot qism yuq") keyin "Tizim sozlamalari → Sabablar" da nofaol qilib qo'yishingiz mumkin.

Serverdagi xavfsizlik qoidasi №12 matni ("dfdsf") o'zgartirilmaydi. Uni bizdagi
"Gidravlika tizimi bilan bog'liq xavfsizliklar" bilan almashtirish kerak bo'lsa, keyin alohida:
`myenv\Scripts\python.exe scripts\import_catalog.py catalog_export.json --update-safety --apply`

## 5-qadam. `.env` ni tekshirish

`jurnalbackend\.env` da quyidagilar bo'lishi shart. Aks holda production'da server **ishga tushmaydi**, ataylab shunday qilingan:

```
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=<uzun tasodifiy kalit, standart emas>
ADMIN_PASSWORD=<standart "Admin123!" emas>
ALLOWED_ORIGINS=https://jurnal.mkb.dev
```

## 6-qadam. Backendni tekshirish

`upgrade_server.ps1` xizmatni o'zi yoqadi. Qo'lda tekshirish:
```powershell
Get-Service JurnalBackend
Invoke-RestMethod http://127.0.0.1:8000/api/health
```
`status = ok` chiqishi kerak. Chiqmasa: `jurnalbackend\logs\app.log` va NSSM loglarini ko'ring.

## 7-qadam. Frontend

1. Shu kompyuterda (men yig'ib qo'yganman, keyingi safar o'zingiz):
   ```powershell
   cd D:\jurnal.mkb.dev\frontend
   npm run build:out
   ```
   Natija: `frontend\out\`.
2. Serverda `jurnal.mkb.dev` papkasidagi eski fayllarni o'chirib, `out\` ichidagini qo'ying.
   - ❗ IIS bo'lsa: papkadagi **`web.config` ni o'chirmang** (unda `/api` backendga yo'naltirilgan).
   - nginx bo'lsa: nginx konfiguratsiyasi alohida joyda, papkani bemalol almashtiring.
3. Brauzerda `Ctrl+F5`. Foydalanuvchilar qayta kirishi shart emas.

## Agar muammo chiqsa (orqaga qaytish)

```powershell
Stop-Service JurnalBackend
Remove-Item -Recurse D:\server\www\jurnalbackend ; Copy-Item -Recurse D:\_zaxira\jurnalbackend_<sana> D:\server\www\jurnalbackend
Remove-Item -Recurse D:\jurnal.mkb.dev ; Copy-Item -Recurse D:\_zaxira\jurnal.mkb.dev_<sana> D:\jurnal.mkb.dev
Start-Service JurnalBackend
```

---

## Reglamentni AI (Gemini) bilan yuklash — sozlash

Funksiya "TXK Reglamentlari" sahifasida **"AI bilan yuklash"** tugmasi sifatida chiqadi (faqat admin va muhandisga).
Kalit qo'yilmaguncha tugma bor, lekin oynada "sozlanmagan" deb yozadi. Qo'shimcha Python paketi **kerak emas**.

**1. Kalit olish.** https://aistudio.google.com → "Get API key" (shu kompyuterdan, internet bor joyda).

**2. Serverdan Gemini'ga yo'l borligini tekshirish** (PowerShell, serverda):
```powershell
# Proxy'siz:
curl.exe -s -o NUL -w "%{http_code}`n" https://generativelanguage.googleapis.com/
# Proxy orqali (manzil/portni o'zingiznikiga almashtiring):
curl.exe -s -o NUL -w "%{http_code}`n" -x http://PROXY_MANZIL:PORT https://generativelanguage.googleapis.com/
```
Qandaydir raqam (masalan `404`) chiqsa — yo'l bor. `000` yoki xato chiqsa — proxy administratoridan
`generativelanguage.googleapis.com` (443-port) ga ruxsat so'rang.

**3. `jurnalbackend\.env` ga qo'shing** (kalitni chatga yoki boshqa joyga yozmang):
```
GEMINI_API_KEY=<AI Studio dan olingan kalit>
GEMINI_MODEL=gemini-2.5-flash
GEMINI_PROXY=http://PROXY_MANZIL:PORT        # proxy'siz chiqsa — bo'sh qoldiring
AI_IMPORT_DAILY_LIMIT=30
AI_IMPORT_MAX_MB=15
```
Keyin `Restart-Service JurnalBackend`.

**4. Ishlatish.** Reglamentlar → model tanlanadi → "AI bilan yuklash" → fayl (PDF / rasm / .docx / .xlsx) →
"Tahlil qilish" (30–120 soniya) → qoralamani tekshirish/tuzatish → "Saqlash".
- Bazaga **faqat "Saqlash" dan keyin** yoziladi; har bir ish tarixida "AI import: <ism>" deb qoladi.
- Bazada bor ishlar sukut bo'yicha o'zgarmaydi; "Bazadagi mavjud ishlarni ham yangilash" belgilansa — yangilanadi.
- Ruxsat etilmagan davriylik (masalan "har smenada") bo'lsa — saqlashdan oldin tuzatish yoki belgini olib tashlash kerak.

**Xatolar:** "kalit yaroqsiz yoki hududda ruxsat yo'q" — kalitni tekshiring; "ulanib bo'lmadi" — proxy (2-qadam);
"chegara tugadi" — Gemini bepul limiti yoki kunlik `AI_IMPORT_DAILY_LIMIT`; "hujjat juda katta" — faylni bo'lib yuklang.
Batafsil: `jurnalbackend\logs\app.log` (`uat.ai` qatorlari).

> nginx: `/api/` uchun `client_max_body_size 20m;` va `proxy_read_timeout 300s;` bo'lishi kerak —
> aks holda katta fayl `413` beradi yoki uzoq tahlil `504` bilan uziladi.

---

## PWA — jurnalni kompyuter/telefonga ilova sifatida o'rnatish

Yangi frontendda PWA bor: Chrome/Edge da manzil satri yonida "O'rnatish" belgisi va sayt pastida
"Jurnalni kompyuterga ilova sifatida o'rnatish" tugmasi chiqadi. O'rnatilgach — ish stolida/Start menyuda
**TXN** ikonkasi, alohida oynada ochiladi (brauzer satrisiz). Telefonda: Chrome → ⋮ → "Bosh ekranga qo'shish".

- **Faqat HTTPS da ishlaydi** (`https://jurnal.mkb.dev`). `http://IP-manzil` orqali kirilsa sayt odatdagidek ishlaydi,
  lekin ilova o'rnatilmaydi — bu brauzer qoidasi.
- Yangi versiya qo'yilganda foydalanuvchida "Dasturning yangi versiyasi tayyor → Yangilash" chiqadi;
  kiosk ekrani o'zi yangilanadi (har 30 daqiqada tekshiradi).
- Keshga faqat sahifalar, JS/CSS, ikonlar tushadi. `/api/` (ma'lumot, token) **hech qachon keshlanmaydi**.
- Server/internet uzilsa — ochilgan sahifalar keshdan ochiladi, ma'lumot so'ralganda "aloqa yo'q" chiqadi.

**nginx** (`server { ... }` ichiga, sayt `location /` dan oldin):
```nginx
# Service worker va manifest doim yangisi olinsin (aks holda yangilanish kechikadi)
location = /sw.js {
    add_header Cache-Control "no-cache" always;
    add_header X-Content-Type-Options "nosniff" always;
}
location = /manifest.webmanifest {
    default_type application/manifest+json;
    add_header Cache-Control "no-cache" always;
}
# Xeshli fayllar hech qachon o'zgarmaydi — uzoq kesh
location /_next/static/ {
    add_header Cache-Control "public, max-age=31536000, immutable" always;
    add_header X-Content-Type-Options "nosniff" always;
}
# Next.js ichki navigatsiyasi "/sahifa.txt" ni so'raydi, statik eksportda u "/sahifa/index.txt" da turadi
location ~ ^(/.+)\.txt$ {
    try_files $uri $1/index.txt =404;
}
```
> nginx da ichki `location` ichida `add_header` yozilsa, tashqaridagi `add_header` lar o'sha joyda ishlamaydi —
> shuning uchun yuqorida `X-Content-Type-Options` qayta yozilgan. HTML sahifalarga `Cache-Control: no-cache` qo'yish ham tavsiya etiladi.

---

## Qo'shimcha: statik sayt uchun xavfsizlik headerlari

Statik `out` da Next.js headerlari ishlamaydi, ularni veb-server berishi kerak (`/api` uchun backend o'zi beradi).

**nginx** (`server { ... }` ichiga):
```nginx
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header Referrer-Policy "same-origin" always;
```

**IIS** (`web.config` dagi `<system.webServer>` ichiga):
```xml
<httpProtocol>
  <customHeaders>
    <add name="X-Frame-Options" value="SAMEORIGIN" />
    <add name="X-Content-Type-Options" value="nosniff" />
    <add name="Referrer-Policy" value="same-origin" />
  </customHeaders>
</httpProtocol>
```
