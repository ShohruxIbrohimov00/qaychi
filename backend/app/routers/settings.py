# app/routers/settings.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import AppSettings
from app.schemas.settings import AppSettingsSchema, WorkTypeSchema
from app.core.deps import require_head_or_admin

router = APIRouter(prefix="/api/settings", tags=["settings"])

# Standart dastlabki qiymatlar (Frontend bilan 100% mos)
DEFAULT_WORK_TYPES = [
    {"key": "check", "label": "Tekshirish", "color": "text-emerald-700", "bg": "bg-emerald-50", "dot": "bg-emerald-500", "icon": "check"},
    {"key": "lubricate", "label": "Moylash", "color": "text-amber-700", "bg": "bg-amber-50", "dot": "bg-amber-500", "icon": "droplet"},
    {"key": "replace", "label": "Almashtirish", "color": "text-red-700", "bg": "bg-red-50", "dot": "bg-red-500", "icon": "refresh"},
    {"key": "clean", "label": "Tozalash", "color": "text-sky-700", "bg": "bg-sky-50", "dot": "bg-sky-500", "icon": "sparkles"},
    {"key": "adjust", "label": "Sozlash", "color": "text-violet-700", "bg": "bg-violet-50", "dot": "bg-violet-500", "icon": "settings"},
]


def _get_or_create_settings(db: Session) -> AppSettings:
    """Sozlamalar yo'q bo'lsa, xavfsiz tarzda default qiymatlar bilan yaratadi"""
    settings = db.query(AppSettings).filter(AppSettings.id == 1).first()
    if not settings:
        try:
            settings = AppSettings(
                id=1,
                work_types_json=DEFAULT_WORK_TYPES,
                near_limit=30.0,
                to_interval=250.0
            )
            db.add(settings)
            db.commit()
            db.refresh(settings)
        except IntegrityError:
            db.rollback()
            settings = db.query(AppSettings).filter(AppSettings.id == 1).first()
    return settings


@router.get("", response_model=AppSettingsSchema)
def get_settings(db: Session = Depends(get_db)):
    """
    Global interfeys sozlamalarini olish.
    Frontenddagi SettingsProvider har doim (hatto login qilinmaganda ham) 
    xatosiz ishlashi uchun ruxsat talab qilmaydi.
    """
    settings = _get_or_create_settings(db)
    
    return AppSettingsSchema(
        workTypes=settings.work_types_json or DEFAULT_WORK_TYPES,
        nearLimit=settings.near_limit if settings.near_limit is not None else 30.0,
        toInterval=settings.to_interval if settings.to_interval is not None else 250.0
    )


@router.post("", response_model=AppSettingsSchema)
def update_settings(
    body: AppSettingsSchema, 
    db: Session = Depends(get_db), 
    _=Depends(require_head_or_admin)  # ✅ Faqat admin yoki rahbar o'zgartira oladi
):
    """Global sozlamalarni yangilash (Xavfsiz sonlar tekshiruvi bilan)"""
    
    # 🛑 Matematik xatoliklarning oldini olish (ZeroDivisionError va h.k.)
    if body.toInterval <= 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="TXK davriyligi (toInterval) 0 dan katta musbat son bo'lishi shart!"
        )

    if body.nearLimit < 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Ogohlantirish zonasi (nearLimit) manfiy bo'lishi mumkin emas!"
        )

    settings = _get_or_create_settings(db)
    
    # Pydantic obyektlarini dict ga o'tkazamiz
    work_types_list = [
        wt.model_dump() if hasattr(wt, "model_dump") else dict(wt) 
        for wt in body.workTypes
    ]

    settings.work_types_json = work_types_list
    settings.near_limit = float(body.nearLimit)
    settings.to_interval = float(body.toInterval)
    
    try:
        db.commit()
        db.refresh(settings)
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Sozlamalarni saqlashda xatolik yuz berdi"
        )
    
    return AppSettingsSchema(
        workTypes=settings.work_types_json,
        nearLimit=settings.near_limit,
        toInterval=settings.to_interval
    )