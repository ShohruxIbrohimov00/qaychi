"""
ZKTeco C3-400 → klaviatura ko'prigi.

C3-400 dan (PullSDK, GetRTLog) karta voqealarini o'qiydi va karta raqamini
fokusdagi oynaga klaviaturadan yozilgandek kiritib, Enter bosadi. Sayt
(frontend/lib/use-rfid.ts) buni oddiy USB-skaner sifatida qabul qiladi.

Talablar:
  * 32-bit Python (PullSDK DLL'lari 32-bit). Qo'shimcha paket kerak emas.
  * plcommpro.dll va unga bog'liq DLL'lar (ZKAccess papkasidan) --sdk-dir da.
  * ZKAccess dasturi YOPIQ bo'lsin (kontroller ikkinchi ulanishni qabul qilmaydi).
  * Brauzer ochiq turgan kompyuterda, foydalanuvchi sessiyasida ishga tushiring
    (Windows xizmati sifatida emas — xizmat ekranga yoza olmaydi).

Misollar:
  py -3-32 c3_rfid_bridge.py --ip 192.168.1.67
  py -3-32 c3_rfid_bridge.py --ip 192.168.1.67 --no-type      # faqat ekranga chiqaradi
"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import struct
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ctypes import wintypes
from datetime import datetime

# ─────────────────────────── Klaviatura (SendInput) ───────────────────────────

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
VK_RETURN = 0x0D

ULONG_PTR = ctypes.c_size_t


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]


class _INPUTUNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", _INPUTUNION)]


def _key(vk: int = 0, scan: int = 0, flags: int = 0) -> INPUT:
    inp = INPUT(type=INPUT_KEYBOARD)
    inp.u.ki = KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=flags, time=0, dwExtraInfo=0)
    return inp


def type_text_and_enter(text: str) -> None:
    """Matnni bir zumda (skaner kabi) yozadi va Enter bosadi."""
    # Raqam/lotin harflar oddiy tugma (virtual key) sifatida bosiladi — brauzer keydown'da
    # e.key = "1" ni ko'radi (UNICODE usulida Chrome e.key ni bermaydi va sayt skanerni tanimaydi).
    # Yuqori qatordagi raqam tugmalari har qanday klaviatura tartibida (EN/RU/UZ) bir xil.
    events: list[INPUT] = []
    for ch in text:
        if ch.isdigit() or ("A" <= ch <= "Z"):
            vk = ord(ch)
            events.append(_key(vk=vk))
            events.append(_key(vk=vk, flags=KEYEVENTF_KEYUP))
        else:
            events.append(_key(scan=ord(ch), flags=KEYEVENTF_UNICODE))
            events.append(_key(scan=ord(ch), flags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP))
    events.append(_key(vk=VK_RETURN))
    events.append(_key(vk=VK_RETURN, flags=KEYEVENTF_KEYUP))
    arr = (INPUT * len(events))(*events)
    sent = ctypes.windll.user32.SendInput(len(events), arr, ctypes.sizeof(INPUT))
    if sent != len(events):
        log(f"⚠️  Klaviaturaga yozib bo'lmadi (SendInput {sent}/{len(events)}). "
            "Ekran qulflanganmi yoki skript administrator oynasiga yozyaptimi?")


# ─────────────────────────────── PullSDK ───────────────────────────────

# Voqea turlari (C3 hujjatidan, eng keraklilari)
EVENT_NAMES = {
    0: "kirish ruxsat etildi",
    1: "kirish (normal open vaqti)",
    20: "juda tez qayta tekkizildi",
    21: "eshik faol emas",
    22: "vaqt jadvalidan tashqari",
    23: "kirish rad etildi",
    27: "ro'yxatda yo'q karta",
    29: "karta muddati tugagan",
    255: "holat",
}


def log(msg: str) -> None:
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)


class C3Device:
    def __init__(self, sdk_dir: str, ip: str, port: int, password: str, timeout_ms: int):
        sdk_dir = os.path.abspath(sdk_dir)
        dll_path = os.path.join(sdk_dir, "plcommpro.dll")
        if not os.path.isfile(dll_path):
            raise SystemExit(f"❌ {dll_path} topilmadi. ZKAccess papkasidagi DLL'larni shu yerga ko'chiring "
                             "yoki --sdk-dir bilan yo'lini bering.")
        # Bog'liq DLL'lar (pltcpcomm.dll va h.k.) shu papkadan yuklanishi uchun
        os.add_dll_directory(sdk_dir)
        os.environ["PATH"] = sdk_dir + os.pathsep + os.environ.get("PATH", "")
        os.chdir(sdk_dir)
        self.sdk = ctypes.WinDLL(dll_path)
        self.sdk.Connect.argtypes = [ctypes.c_char_p]
        self.sdk.Connect.restype = ctypes.c_void_p
        self.sdk.Disconnect.argtypes = [ctypes.c_void_p]
        self.sdk.GetRTLog.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
        self.sdk.GetRTLog.restype = ctypes.c_int
        self.sdk.PullLastError.restype = ctypes.c_int
        self.params = (f"protocol=TCP,ipaddress={ip},port={port},"
                       f"timeout={timeout_ms},passwd={password}").encode("ascii")
        self.handle = None
        self.buf = ctypes.create_string_buffer(256 * 1024)

    def connect(self) -> bool:
        h = self.sdk.Connect(self.params)
        if not h:
            log(f"❌ Ulanib bo'lmadi, xato kodi: {self.sdk.PullLastError()} "
                "(ZKAccess yopiqmi? IP/parol to'g'rimi?)")
            return False
        self.handle = h
        return True

    def disconnect(self) -> None:
        if self.handle:
            try:
                self.sdk.Disconnect(self.handle)
            except OSError:
                pass
        self.handle = None

    def read_events(self) -> list[dict] | None:
        """Yangi voqealar ro'yxati; aloqa uzilgan bo'lsa None."""
        ret = self.sdk.GetRTLog(self.handle, self.buf, len(self.buf))
        if ret < 0:
            log(f"⚠️  GetRTLog xatosi: {ret}")
            return None
        text = self.buf.value.decode("ascii", errors="ignore")
        return [e for e in (parse_rtlog_line(ln) for ln in text.splitlines()) if e]


def parse_rtlog_line(line: str) -> dict | None:
    """'vaqt,pin,karta,eshik,voqea,kirish/chiqish,usul' qatorini ajratadi."""
    parts = [p.strip() for p in line.strip().split(",")]
    if len(parts) < 7:
        return None
    try:
        event_type = int(parts[4])
    except ValueError:
        return None
    return {
        "time": parts[0],
        "pin": parts[1],
        "card": parts[2],
        "door": parts[3],
        "event_type": event_type,
        "inout": parts[5],
        "verify": parts[6],
    }


def event_seconds(ev: dict) -> float | None:
    """Qurilma vaqti (soniyada) — bir paketda kelgan voqealarni to'g'ri ajratish uchun."""
    try:
        return datetime.strptime(ev["time"], "%Y-%m-%d %H:%M:%S").timestamp()
    except ValueError:
        return None


def is_card_event(ev: dict) -> bool:
    card = ev["card"]
    return ev["event_type"] != 255 and card.isdigit() and int(card) > 0


class StaleFilter:
    """Tarmoq uzilib qolganda qurilmada to'planib, keyin birdaniga kelgan eski
    karta voqealarini aniqlaydi.

    Qurilma soati kompyuter soatidan farq qilishi mumkin, shuning uchun
    farq (kompyuter − qurilma) kuzatib boriladi: 255 (holat) qatori doim
    qurilmaning joriy vaqtini beradi — u to'g'ridan-to'g'ri olinadi; karta
    voqealaridan esa eng kichik farq olinadi (kechikish faqat farqni oshiradi).
    """

    def __init__(self, max_age: float):
        self.max_age = max_age
        self.offset: float | None = None

    def reset(self) -> None:
        self.offset = None

    def observe(self, ev: dict) -> None:
        dev_t = event_seconds(ev)
        if dev_t is None:
            return
        sample = time.time() - dev_t
        if ev["event_type"] == 255 or self.offset is None or sample < self.offset:
            self.offset = sample

    def age(self, ev: dict) -> float | None:
        """Voqea necha soniya oldin bo'lgan (aniqlab bo'lmasa None)."""
        dev_t = event_seconds(ev)
        if dev_t is None or self.offset is None:
            return None
        return time.time() - (dev_t + self.offset)

    def is_stale(self, ev: dict) -> bool:
        a = self.age(ev)
        return a is not None and a > self.max_age


# ──────────────────────── Holat serveri (sayt uchun) ────────────────────────

class BridgeStatus:
    """Sayt (barchaishlar) shu ma'lumotga qarab "RFID qurilma ulanmagan" ogohlantirishini chiqaradi."""

    # GetRTLog shuncha soniyadan beri muvaffaqiyatli o'qilmagan bo'lsa — ulanmagan deb hisoblanadi
    # (aloqa "osilib" qolganda handle bor, lekin o'qish kelmaydi)
    STALE_AFTER = 8.0

    def __init__(self, ip: str):
        self.ip = ip
        self.started = time.time()
        self.last_ok: float | None = None
        self.connected = False
        self.lock = threading.Lock()

    def ok(self) -> None:
        with self.lock:
            self.connected = True
            self.last_ok = time.time()

    def down(self) -> None:
        with self.lock:
            self.connected = False

    def snapshot(self) -> dict:
        with self.lock:
            now = time.time()
            fresh = self.last_ok is not None and now - self.last_ok < self.STALE_AFTER
            return {
                "bridge": "c3_rfid_bridge",
                "device_ip": self.ip,
                "connected": bool(self.connected and fresh),
                "last_ok_seconds_ago": None if self.last_ok is None else round(now - self.last_ok, 1),
                "uptime_seconds": round(now - self.started),
            }


def start_status_server(status: BridgeStatus, port: int) -> None:
    class Handler(BaseHTTPRequestHandler):
        def _headers(self, code: int, length: int = 0) -> None:
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            # Sayt boshqa manzildan (jurnal serveri) so'raydi — CORS va Chrome'ning
            # lokal tarmoq ruxsati (Private/Local Network Access) uchun
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "*")
            self.send_header("Access-Control-Allow-Private-Network", "true")
            self.send_header("Content-Length", str(length))
            self.end_headers()

        def do_OPTIONS(self) -> None:  # noqa: N802
            self._headers(204)

        def do_GET(self) -> None:  # noqa: N802
            if self.path.split("?")[0].rstrip("/") not in ("", "/status"):
                self._headers(404)
                return
            body = json.dumps(status.snapshot()).encode("utf-8")
            self._headers(200, len(body))
            self.wfile.write(body)

        def log_message(self, *args) -> None:  # har so'rovni konsolga yozmasin
            pass

    try:
        srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError as exc:
        log(f"⚠️  Holat serveri {port}-portda ochilmadi ({exc}). Sayt ulanish holatini ko'rmaydi.")
        return
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    log(f"📡 Holat: http://127.0.0.1:{port}/status")


# ─────────────────────────────── Asosiy sikl ───────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(description="ZKTeco C3-400 → klaviatura ko'prigi")
    ap.add_argument("--ip", required=True, help="Kontroller IP manzili")
    ap.add_argument("--port", type=int, default=4370)
    ap.add_argument("--password", default="", help="ZKAccess'dagi comm password (bo'lsa)")
    ap.add_argument("--sdk-dir", default=os.path.dirname(os.path.abspath(__file__)),
                    help="plcommpro.dll turgan papka (sukut: skript papkasi)")
    ap.add_argument("--interval", type=float, default=0.3, help="So'rov oralig'i, soniya")
    ap.add_argument("--repeat-gap", type=float, default=1.5,
                    help="Bir xil karta shu soniya ichida qayta kelsa e'tiborsiz qoldiriladi")
    ap.add_argument("--max-age", type=float, default=10.0,
                    help="Shundan eski (soniya) karta voqeasi yozilmaydi — tarmoq uzilib, "
                         "keyin birdaniga kelgan kartalar saytga tushib ketmasin")
    ap.add_argument("--status-port", type=int, default=17890,
                    help="Sayt ulanish holatini so'raydigan lokal port (0 — o'chirilgan)")
    ap.add_argument("--no-type", action="store_true", help="Klaviaturaga yozmaydi, faqat ekranga chiqaradi")
    ap.add_argument("--verbose", action="store_true", help="Qurilmadan kelgan barcha voqealarni ko'rsatadi")
    args = ap.parse_args()

    if struct.calcsize("P") != 4:
        raise SystemExit("❌ 32-bit Python kerak (PullSDK DLL'lari 32-bit). Masalan: py -3-32 c3_rfid_bridge.py ...")

    dev = C3Device(args.sdk_dir, args.ip, args.port, args.password, timeout_ms=4000)
    last_card, last_time = "", 0.0
    stale = StaleFilter(args.max_age)
    status = BridgeStatus(args.ip)
    if args.status_port:
        start_status_server(status, args.status_port)

    while True:
        try:
            if not dev.handle:
                status.down()
                log(f"🔌 {args.ip} ga ulanmoqda...")
                if not dev.connect():
                    time.sleep(5)
                    continue
                stale.reset()
                # Ulanmagan paytda qurilmada to'planib qolgan eski voqealar saytga yozilmasin.
                # Ular bir nechta paketda kelishi mumkin — karta voqeasi qolmaguncha o'qiymiz.
                dropped = 0
                for _ in range(50):
                    backlog = dev.read_events()
                    if not backlog:
                        break
                    for ev in backlog:
                        stale.observe(ev)
                    old = sum(1 for ev in backlog if is_card_event(ev))
                    if not old:
                        break
                    dropped += old
                    time.sleep(0.1)
                if dropped:
                    log(f"🗑  Ulanishdan oldingi {dropped} ta eski karta voqeasi tashlab yuborildi.")
                log("🚀 C3-400 ulandi. Kartani tekkizing.")

            events = dev.read_events()
            if events is None:
                dev.disconnect()
                status.down()
                log("Aloqa uzildi, 5 soniyadan keyin qayta ulanadi.")
                time.sleep(5)
                continue
            status.ok()

            # Avval butun paketdan soat farqini yangilaymiz, keyin eskilarini ajratamiz
            for ev in events:
                stale.observe(ev)

            # Bir paketda bir xil karta bir necha marta kelsa (aloqa sekinlashganda ishchi
            # "ishlamayapti" deb qayta-qayta tekkizgan) — faqat eng oxirgisi qoldiriladi
            last_idx = {ev["card"]: i for i, ev in enumerate(events) if is_card_event(ev)}

            skipped = 0
            for i, ev in enumerate(events):
                if is_card_event(ev) and last_idx[ev["card"]] != i:
                    skipped += 1
                    continue
                if args.verbose and ev["event_type"] != 255:
                    log(f"   voqea: {ev}")
                if not is_card_event(ev):
                    continue
                if stale.is_stale(ev):
                    skipped += 1
                    if args.verbose:
                        log(f"   eski voqea ({stale.age(ev):.0f} s oldin), yozilmadi: {ev['card']}")
                    continue
                card = ev["card"]
                now = event_seconds(ev) or time.monotonic()
                if card == last_card and abs(now - last_time) < args.repeat_gap:
                    continue
                last_card, last_time = card, now
                name = EVENT_NAMES.get(ev["event_type"], f"voqea {ev['event_type']}")
                log(f"🎯 Karta: {card}  (eshik {ev['door']}, {name})")
                if not args.no_type:
                    type_text_and_enter(card)

            if skipped:
                log(f"🗑  Aloqa tiklanganda kelgan {skipped} ta eski/takroriy karta voqeasi yozilmadi.")

            time.sleep(args.interval)
        except KeyboardInterrupt:
            log("To'xtatildi.")
            break
        except Exception as exc:  # kutilmagan xato — skript o'lmasin
            log(f"⚠️  Xato: {exc!r}")
            dev.disconnect()
            status.down()
            time.sleep(5)

    dev.disconnect()


if __name__ == "__main__":
    main()
