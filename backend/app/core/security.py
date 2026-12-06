# app/core/security.py
import datetime as dt
from datetime import datetime, timedelta, timezone  # ✅ datetime va timezone qo'shildi
import logging
import bcrypt
from jose import ExpiredSignatureError, JWTError, jwt

from app.config import get_settings
from app.core.utils import now_tashkent

settings = get_settings()
logger = logging.getLogger(__name__)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Oddiy parolni bazadagi hashlangan parol bilan solishtiradi.
    Xatolik bo'lsa, False qaytaradi va terminalga log yozadi.
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )
    except Exception as e:
        # ⚠️ Hash qiymatini logga yozmaymiz (maxfiy ma'lumot)
        logger.error("❌ Parolni tekshirishda xatolik (bcrypt): %s", type(e).__name__)
        return False


def get_password_hash(password: str) -> str:
    """
    Oddiy parolni qabul qilib, uni xavfsiz hash ko'rinishiga o'tkazadi.
    bcrypt 72 byte chegarasini hisobga oladi.
    """
    try:
        password_bytes = password.encode("utf-8")[:72]
        hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt(rounds=12))
        return hashed.decode("utf-8")
    except Exception as e:
        logger.error(f"❌ Parolni shifrlashda xatolik: {e}")
        raise ValueError("Parolni shifrlashda xatolik yuz berdi")


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    JWT token yaratadi.
    Tokenning xalqaro muddati (exp) standart bo'yicha UTC da hisoblanadi.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> dict:
    """
    JWT tokenni decode qiladi.
    Muddati o'tgan yoki yaroqsiz token uchun ValueError ko'taradi.
    """
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except ExpiredSignatureError:
        logger.warning("⚠️ Token muddati tugagan")
        raise ValueError("Token muddati tugagan")
    except JWTError as e:
        logger.error(f"❌ JWT xatosi: {e}")
        raise ValueError("Invalid token")