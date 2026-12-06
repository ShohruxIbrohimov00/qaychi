# app/services/db_backup.py
"""
SQLite bazaning avtomatik zaxira nusxasi (24/7 ishlaydigan tizim uchun).

* sqlite3 "backup API" ishlatiladi — server ishlab turgan paytda ham izchil nusxa oladi.
* Nusxa yaxlitligi (PRAGMA integrity_check) tekshiriladi.
* Eng oxirgi BACKUP_KEEP_COUNT ta nusxa saqlanadi, eskilari o'chiriladi.
PostgreSQL uchun bu ishlamaydi (u yerda pg_dump ishlatiladi).
"""
from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

from app.config import get_settings
from app.core.utils import now_tashkent

log = logging.getLogger("uat.backup")
BACKEND_DIR = Path(__file__).resolve().parents[2]


def _sqlite_path(url: str) -> Path | None:
    if not url.startswith("sqlite:///"):
        return None
    p = Path(url[len("sqlite:///"):])
    return p if p.is_absolute() else (Path.cwd() / p)


def backup_database() -> Path | None:
    settings = get_settings()
    db_path = _sqlite_path(settings.DATABASE_URL)
    if db_path is None:
        log.info("Zaxira: SQLite emas — o'tkazib yuborildi (PostgreSQL uchun pg_dump ishlating)")
        return None
    if not db_path.exists():
        log.error("Zaxira: baza fayli topilmadi: %s", db_path)
        return None

    backup_dir = Path(settings.BACKUP_DIR)
    if not backup_dir.is_absolute():
        backup_dir = BACKEND_DIR / backup_dir
    backup_dir.mkdir(parents=True, exist_ok=True)

    target = backup_dir / f"app_{now_tashkent():%Y%m%d_%H%M}.db"
    tmp = target.with_suffix(".db.part")

    src = sqlite3.connect(str(db_path), timeout=60)
    dst = sqlite3.connect(str(tmp))
    try:
        src.backup(dst)
        result = dst.execute("PRAGMA integrity_check").fetchone()[0]
    finally:
        dst.close()
        src.close()

    if result != "ok":
        tmp.unlink(missing_ok=True)
        log.error("Zaxira: nusxa yaxlitlik tekshiruvidan o'tmadi: %s", result)
        return None

    tmp.replace(target)
    _rotate(backup_dir, settings.BACKUP_KEEP_COUNT)
    log.info("Zaxira olindi: %s (%.1f MB)", target.name, target.stat().st_size / 1_048_576)
    return target


def _rotate(backup_dir: Path, keep: int) -> None:
    files = sorted(backup_dir.glob("app_*.db"), key=lambda f: f.name, reverse=True)
    for old in files[max(1, keep):]:
        try:
            old.unlink()
        except OSError:
            log.warning("Eski zaxirani o'chirib bo'lmadi: %s", old)
