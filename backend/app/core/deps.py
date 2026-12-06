import logging
import re
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.core.security import decode_access_token
from app.models import User, UserRole, Worker

logger = logging.getLogger("uat")

# ✅ auto_error=False: token yo'q bo'lsa 403 emas, 401 qaytaramiz
security = HTTPBearer(auto_error=False)
DB = Annotated[Session, Depends(get_db)]


# ═══════════════════════════════════════════════════════════
# 🖥️ KIOSK AKKAUNTI: faqat "Barcha ishlar" sahifasi uchun kerakli so'rovlar
# Boshqa hamma endpointga 403 qaytariladi (get_current_user ishlatadigan har qanday endpoint uchun).
# ═══════════════════════════════════════════════════════════
KIOSK_ALLOWED: tuple[tuple[str, re.Pattern], ...] = (
    ("GET",  re.compile(r"^/api/auth/me/?$")),
    ("POST", re.compile(r"^/api/auth/logout/?$")),
    ("GET",  re.compile(r"^/api/maintenance-plans/?$")),
    ("GET",  re.compile(r"^/api/work-orders/?$")),
    ("POST", re.compile(r"^/api/work-orders/\d+/action/?$")),   # start/finish (RFID bilan; work_orders.py da tekshiriladi)
    ("POST", re.compile(r"^/api/work-orders/batch-action/?$")), # guruhli start/finish (faqat RFID bilan — kartasiz 403)
    ("POST", re.compile(r"^/api/work-orders/resolve-briefing/?$")),  # TB yo'riqnomasi (faqat o'qish)
    ("POST", re.compile(r"^/api/work-orders/identify-card/?$")),    # karta egasini aniqlash (faqat o'qish)
    ("GET",  re.compile(r"^/api/shifts/current/active/?$")),
    ("GET",  re.compile(r"^/api/settings/?$")),                 # interfeys sozlamalari (faqat o'qish)
    ("GET",  re.compile(r"^/api/reasons/?$")),                  # chilangar sabablari ("Bajara olmadim" oynasi uchun)
)


def _kiosk_allows(method: str, path: str) -> bool:
    return any(m == method and rx.match(path) for m, rx in KIOSK_ALLOWED)


def get_current_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
    db: DB,
) -> User:
    """
    Token orqali joriy foydalanuvchini aniqlaydi.
    ⚠️ MUHIM: User.worker relationship ham yuklanadi — ishchi kabineti uchun kerak.
    KIOSK roli faqat KIOSK_ALLOWED ro'yxatidagi so'rovlarni bajara oladi.
    """
    # Token umuman yuborilmagan bo'lsa -> 401
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token topilmadi. Iltimos, tizimga kiring.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = decode_access_token(credentials.credentials)
    except Exception as e:
        logger.warning("Token parse xatosi: %s", e)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token muddati tugagan yoki yaroqsiz",
            headers={"WWW-Authenticate": "Bearer"},
        )

    sub_value = payload.get("sub") if isinstance(payload, dict) else None
    if sub_value is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Yaroqsiz token: sub mavjud emas",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        user_id = int(sub_value)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Yaroqsiz token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # ⬇️ MUHIM: worker relationship ham yuklanadi (ishchi kabineti uchun)
    user = (
        db.query(User)
        .options(joinedload(User.worker))
        .filter(User.id == user_id)
        .first()
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Foydalanuvchi bazadan topilmadi",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Foydalanuvchi hisobi nofaol (bloklangan)",
        )

    # Token versiyasi: chiqish, parol/rol almashganidan keyin eski tokenlar ishlamaydi.
    # (Eski tokenlarda "tv" yo'q — 0 deb qabul qilinadi, birinchi o'zgarishgacha amal qiladi.)
    try:
        token_tv = int(payload.get("tv", 0))
    except (TypeError, ValueError):
        token_tv = -1
    if token_tv != (user.token_version or 0):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sessiya tugagan (parol yoki huquq o'zgargan). Iltimos, qaytadan kiring.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 🖥️ KIOSK: faqat ruxsat etilgan so'rovlar
    if user.role == UserRole.KIOSK and not _kiosk_allows(request.method, request.url.path):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Kiosk akkaunti uchun bu amal ruxsat etilmagan",
        )

    return user


# ✅ 2. Rahbariyat huquqlari (Admin, Mas'ul rahbar, Smena boshlig'i va Muhandis uchun)
def require_head_or_admin(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """
    Reglament, brigada, hisobotlar va boshqa boshqaruv amallari uchun.
    Ruxsat: ADMIN, MANAGER, CHIEF, ENGINEER
    """
    allowed_roles = (UserRole.ADMIN, UserRole.MANAGER, UserRole.CHIEF, UserRole.ENGINEER)
    if current_user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu amalni bajarish uchun Rahbariyat yoki Muhandis bo'lishingiz kerak",
        )
    return current_user


# ✅ 3. Muhandis yoki Admin huquqi (Kunlik TXK rejalari uchun)
def require_engineer_or_admin(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """
    TXK rejalari, reglamentlar va muhandis amallari uchun.
    Ruxsat: ADMIN, ENGINEER, MANAGER
    """
    allowed_roles = (UserRole.ADMIN, UserRole.ENGINEER, UserRole.MANAGER)
    if current_user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu amalni faqat Texnik bo'lim muhandisi yoki Admin bajara oladi",
        )
    return current_user


# ✅ 4. Usta yoki Admin huquqi (Naryad topshiriqlari berish uchun)
def require_master_or_admin(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """
    Topshiriqlar, smenalar va usta amallari uchun.
    Ruxsat: ADMIN, MASTER, CHIEF, MANAGER
    """
    allowed_roles = (UserRole.ADMIN, UserRole.MASTER, UserRole.CHIEF, UserRole.MANAGER)
    if current_user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu amalni faqat TXK Ustasi yoki Admin bajara oladi",
        )
    return current_user


# ✅ 5. Faqat Admin huquqi (tizim sozlamalari uchun)
def require_admin(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """
    Tizim sozlamalari, foydalanuvchilar va boshqa faqat admin uchun amallar.
    Ruxsat: faqat ADMIN
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu amalni faqat Administrator bajara oladi",
        )
    return current_user


# ✅ 6. Ishchi huquqi (ishchi kabineti uchun)
def require_worker(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    """
    Ishchi kabineti, o'z topshiriqlarini ko'rish va boshqarish uchun.
    Ruxsat: WORKER (va worker relationship mavjud bo'lishi kerak)
    """
    if current_user.role != UserRole.WORKER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu amalni faqat Ishchi bajara oladi",
        )
    if not current_user.worker:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sizning akkauntingizga ishchi profili biriktirilmagan",
        )
    return current_user