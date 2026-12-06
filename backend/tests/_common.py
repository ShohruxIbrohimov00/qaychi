"""
Testlar uchun umumiy sozlama.

⚠️ Testlar HAQIQIY bazaga tegmaydi: app.db ning vaqtinchalik NUSXASI olinadi
(sqlite backup API — server ishlab turgan bo'lsa ham xavfsiz) va testlar o'shanda ishlaydi.
httpx o'rnatilmagan muhit uchun minimal ASGI klient ishlatiladi (lifespan ishga tushmaydi:
MS SQL sinxronizatsiyasi va zaxira joblari testda ishlamaydi).
"""
import asyncio
import json as _json
import os
import sqlite3
import sys
import tempfile
from urllib.parse import urlsplit

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_DB = os.environ.get("TEST_SOURCE_DB", os.path.join(BACKEND_DIR, "app.db"))


def prepare_test_db(name: str) -> str:
    """app.db nusxasini vaqtinchalik papkaga oladi va DATABASE_URL ni unga yo'naltiradi."""
    tmp_dir = os.path.join(tempfile.gettempdir(), "jurnal_tests")
    os.makedirs(tmp_dir, exist_ok=True)
    path = os.path.join(tmp_dir, f"{name}.db")
    for suffix in ("", "-wal", "-shm"):
        try:
            os.remove(path + suffix)
        except FileNotFoundError:
            pass
    src = sqlite3.connect(f"file:{SOURCE_DB}?mode=ro", uri=True)
    dst = sqlite3.connect(path)
    src.backup(dst)
    src.close()
    dst.close()
    os.environ["DATABASE_URL"] = "sqlite:///" + path.replace("\\", "/")
    os.environ["LOG_FILE"] = ""          # testlar log fayliga yozmasin
    os.chdir(BACKEND_DIR)
    if BACKEND_DIR not in sys.path:
        sys.path.insert(0, BACKEND_DIR)
    # Nusxa ham oxirgi migratsiyaga ko'tariladi (kod yangi sxemani kutadi)
    import subprocess
    alembic = os.path.join(os.path.dirname(sys.executable), "alembic.exe" if os.name == "nt" else "alembic")
    subprocess.run([alembic, "upgrade", "head"], cwd=BACKEND_DIR, env=os.environ.copy(),
                   check=True, capture_output=True)
    return path


class _Resp:
    def __init__(self, status, body):
        self.status_code = status
        self.text = body.decode("utf-8", "ignore")


class TestClient:
    """Minimal ASGI klient."""

    def __init__(self, app):
        self.app = app

    def _req(self, method, url, json=None, headers=None, raw=None, content_type="application/json"):
        parts = urlsplit(url)
        body = raw if raw is not None else (_json.dumps(json).encode() if json is not None else b"")
        hdrs = [(b"host", b"test"), (b"content-type", content_type.encode())]
        for k, v in (headers or {}).items():
            hdrs.append((k.lower().encode(), v.encode()))
        scope = {
            "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": method,
            "scheme": "http", "path": parts.path, "raw_path": parts.path.encode(),
            "query_string": parts.query.encode(), "headers": hdrs,
            "client": ("10.0.0.1", 5000), "server": ("test", 80), "root_path": "",
        }
        out = {"status": 0, "body": b""}
        sent = {"done": False}

        async def receive():
            if not sent["done"]:
                sent["done"] = True
                return {"type": "http.request", "body": body, "more_body": False}
            return {"type": "http.disconnect"}

        async def send(msg):
            if msg["type"] == "http.response.start":
                out["status"] = msg["status"]
            elif msg["type"] == "http.response.body":
                out["body"] += msg.get("body", b"")

        asyncio.run(self.app(scope, receive, send))
        return _Resp(out["status"], out["body"])

    def get(self, url, headers=None):
        return self._req("GET", url, headers=headers)

    def post(self, url, json=None, headers=None):
        return self._req("POST", url, json=json, headers=headers)

    def patch(self, url, json=None, headers=None):
        return self._req("PATCH", url, json=json, headers=headers)

    def post_files(self, url, fields: dict, files: dict, headers=None):
        """multipart/form-data: fields={"nom": "qiymat"}, files={"file": ("a.pdf", b"...", "application/pdf")}"""
        boundary = "----testboundary7MA4YWxkTrZu0gW"
        chunks = []
        for k, v in fields.items():
            chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for k, (fname, data, ctype) in files.items():
            chunks.append(
                f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{fname}"\r\n'
                f"Content-Type: {ctype}\r\n\r\n".encode() + data + b"\r\n"
            )
        chunks.append(f"--{boundary}--\r\n".encode())
        return self._req("POST", url, headers=headers, raw=b"".join(chunks),
                         content_type=f"multipart/form-data; boundary={boundary}")


class Checker:
    def __init__(self):
        self.ok = 0
        self.fail = 0

    def __call__(self, name, cond, extra=""):
        if cond:
            self.ok += 1
            print("  PASS", name)
        else:
            self.fail += 1
            print("  FAIL", name, extra)

    def finish(self):
        print(f"\nNATIJA: {self.ok} PASS, {self.fail} FAIL")
        sys.exit(1 if self.fail else 0)
