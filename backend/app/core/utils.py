# app/core/utils.py
import datetime as dt
from datetime import timedelta, timezone

# Windows va Linux'da 100% birdek ishlaydigan Toshkent vaqti (UTC+5):
TASHKENT_TZ = timezone(timedelta(hours=5))

def now_tashkent() -> dt.datetime:
    """Doimo O'zbekiston/Toshkentning ayni soniyadagi mahalliy vaqtini beradi."""
    return dt.datetime.now(TASHKENT_TZ).replace(tzinfo=None)

def today_tashkent() -> dt.date:
    """Toshkent vaqti bo'yicha bugungi sanani beradi."""
    return dt.datetime.now(TASHKENT_TZ).date()