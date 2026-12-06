# C3-400 RFID ko'prigi — boshqa kompyuterga o'rnatish

Ko'prik **serverda emas**, "Barcha ishlar" sahifasi ochiq turadigan kompyuterda ishlaydi.
U C3-400 dan karta raqamini oladi va klaviaturadan yozilgandek oldinda turgan oynaga yozib Enter bosadi.

## O'rnatish (bir marta)

1. Shu `c3_rfid` papkasini o'sha kompyuterga ko'chiring, masalan `C:\C3RFID`.
2. `python-3.11.9-32bit.exe` ni ishga tushiring → **Install Now**.
   ("Add python.exe to PATH" shart emas.)
3. ZKAccess dasturi bu kompyuterda ochiq bo'lmasin (o'rnatilmagan bo'lsa ham bo'ladi).
4. Qurilma IP'si boshqa bo'lsa, `c3_rfid_bridge.bat` ichidagi `192.168.1.67` ni o'zgartiring.
5. Tekshirish (PowerShell):
   ```
   py -3-32 C:\C3RFID\c3_rfid_bridge.py --ip 192.168.1.67 --no-type
   ```
   Karta tekkizilganda `🎯 Karta: ...` chiqishi kerak. Ctrl+C bilan to'xtating.
6. Avtomatik ishga tushish: `Win+R` → `shell:startup` → ochilgan papkaga
   `c3_rfid_bridge.bat` ning yorlig'ini qo'ying (yorliq xususiyatlarida "Окно: Свернутое").

## Ishlatish

* Kompyuterga kirilganda ko'prik o'zi ishga tushadi (kichraytirilgan qora oyna — yopmang).
* Chrome'da "Barcha ishlar" sahifasi doim oldinda tursin — raqam aynan oldindagi oynaga yoziladi.
* Ko'prik bir vaqtda faqat bitta kompyuterda ishlasin: C3 ikkinchi ulanishni qabul qilmaydi.

## Xatolar

* `Ulanib bo'lmadi, xato kodi: -307` — ZKAccess yoki boshqa ko'prik ulanib turibdi, yoki IP/tarmoq noto'g'ri.
* `32-bit Python kerak` — 2-qadam bajarilmagan.
* `plcommpro.dll topilmadi` / DLL yuklanmadi — DLL'lar `.py` bilan bir papkada bo'lishi kerak.
