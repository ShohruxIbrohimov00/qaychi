import threading
import time
from collections import defaultdict, deque

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from datetime import timedelta

from app.config import get_settings
from app.database import get_db
from app.models import User, UserRole
from app.schemas.auth import LoginRequest, LoginResponse
from app.schemas.user import UserOut
from app.core.security import verify_password, create_access_token
from app.core.deps import get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


# ═══════ Parolni tanlab topishdan (brute-force) himoya ═══════
# Bitta IP + login uchun LOGIN_WINDOW_SEC ichida LOGIN_MAX_FAILS marta xato bo'lsa vaqtincha bloklanadi.
LOGIN_MAX_FAILS = 5
LOGIN_WINDOW_SEC = 5 * 60

_failed_logins: dict[str, deque] = defaultdict(deque)
_failed_lock = threading.Lock()


def _login_key(request: Request, username: str) -> str:
    ip = request.client.host if request.client else "unknown"
    return f"{ip}|{username.lower()}"


def _recent_fails(key: str, now: float) -> deque:
    attempts = _failed_logins[key]
    while attempts and now - attempts[0] > LOGIN_WINDOW_SEC:
        attempts.popleft()
    return attempts


# ── Boshqa kirish nuqtalari (admin panel) ham shu cheklovdan foydalanadi ──
def login_rate_key(request: Request, username: str) -> str:
    return _login_key(request, username)


def login_is_blocked(key: str) -> bool:
    with _failed_lock:
        return len(_recent_fails(key, time.monotonic())) >= LOGIN_MAX_FAILS


def login_register_fail(key: str) -> None:
    with _failed_lock:
        _recent_fails(key, time.monotonic()).append(time.monotonic())


def login_clear_fails(key: str) -> None:
    with _failed_lock:
        _failed_logins.pop(key, None)


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
    """Foydalanuvchi tizimga kirishi"""
    username = body.username.strip() if body.username else ""
    key = _login_key(request, username)
    now = time.monotonic()

    with _failed_lock:
        attempts = _recent_fails(key, now)
        if len(attempts) >= LOGIN_MAX_FAILS:
            wait_min = max(1, int((LOGIN_WINDOW_SEC - (now - attempts[0])) // 60) + 1)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Juda ko'p noto'g'ri urinish. {wait_min} daqiqadan keyin qayta urinib ko'ring.",
            )

    user = db.query(User).filter(User.username == username).first()

    if not user or not verify_password(body.password, user.password_hash):
        with _failed_lock:
            _recent_fails(key, now).append(now)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login yoki parol noto'g'ri",
        )

    with _failed_lock:
        _failed_logins.pop(key, None)

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Foydalanuvchi akkaunti nofaol yoki bloklangan"
        )

    # Token yaratish - sub qat'iy string bo'lishi shart.
    # Kiosk kompyuterlari 24/7 ishlaydi: ular har kuni qayta kirmasligi uchun uzoq muddatli token.
    expires = None
    if user.role == UserRole.KIOSK:
        expires = timedelta(minutes=get_settings().KIOSK_TOKEN_EXPIRE_MINUTES)
    token = create_access_token({
        "sub": str(user.id),
        "role": user.role.value if hasattr(user.role, "value") else str(user.role),
        "username": user.username,
        "tv": user.token_version or 0,
    }, expires_delta=expires)

    return LoginResponse(
        access_token=token,
        token_type="bearer",
        user=UserOut.model_validate(user),
    )


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    """Joriy foydalanuvchi ma'lumotlari"""
    return UserOut.model_validate(current_user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Chiqish: foydalanuvchining token versiyasi oshiriladi — shu paytgacha berilgan barcha
    tokenlari (boshqa qurilmalardagi ham) yaroqsiz bo'ladi.
    ⚠️ KIOSK bundan mustasno: bitta kiosk akkaunti bir nechta kompyuterda ishlashi mumkin,
    bittasidan chiqish qolganlarini to'xtatib qo'ymasligi kerak.
    """
    if current_user.role != UserRole.KIOSK:
        user = db.get(User, current_user.id)
        if user:
            user.token_version = (user.token_version or 0) + 1
            db.commit()
    return None
