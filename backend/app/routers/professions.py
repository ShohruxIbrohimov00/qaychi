from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Profession, Worker
from app.schemas.profession import ProfessionCreate, ProfessionOut

# Ruxsatlar
from app.core.deps import get_current_user, require_head_or_admin

router = APIRouter(
    prefix="/api/professions",
    tags=["Professions"],
)


@router.get("", response_model=list[ProfessionOut])
def list_professions(
    active_only: bool = Query(True, description="Faqat faol kasblar"),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),  # ✅ Tizimdagi barcha kirgan foydalanuvchilar ro'yxatni ko'ra oladi
):
    """Kasblar ro'yxatini olish"""
    stmt = select(Profession).order_by(Profession.name)

    if active_only:
        stmt = stmt.where(Profession.is_active.is_(True))

    return db.scalars(stmt).all()


@router.post(
    "",
    response_model=ProfessionOut,
    status_code=status.HTTP_201_CREATED,
)
def create_profession(
    body: ProfessionCreate,
    db: Session = Depends(get_db),
    _user=Depends(require_head_or_admin),  # Faqat admin yoki boshliq yaratadi
):
    """Yangi kasb qo'shish"""
    name = body.name.strip()

    if len(name) < 2:
        raise HTTPException(
            status_code=422,
            detail="Kasb nomi kamida 2 ta belgidan iborat bo‘lishi kerak.",
        )

    existing = db.scalar(
        select(Profession).where(
            Profession.name.ilike(name)
        )
    )

    if existing:
        if existing.is_active:
            raise HTTPException(
                status_code=409,
                detail=f"'{name}' nomli kasb allaqachon mavjud.",
            )

        # Oldin arxivlangan kasb qayta faollashtiriladi
        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return existing

    profession = Profession(name=name, is_active=True)
    db.add(profession)

    try:
        db.commit()
        db.refresh(profession)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Kasbni saqlab bo‘lmadi. Nomi takrorlangan bo‘lishi mumkin.",
        )

    return profession


# ═════════════════════════════════════════════════════════════════
# ✅ YANGI QO'SHILDI: TAHRIRLASH VA FAOLLIKNI O'ZGARTIRISH (PATCH)
# ═════════════════════════════════════════════════════════════════
@router.patch("/{profession_id}", response_model=ProfessionOut)
def update_profession(
    profession_id: int,
    body: dict,  # {"name": "...", "is_active": true/false}
    db: Session = Depends(get_db),
    _user=Depends(require_head_or_admin),
):
    """Kasb nomini yoki faollik holatini tahrirlash"""
    profession = db.get(Profession, profession_id)
    if profession is None:
        raise HTTPException(
            status_code=404,
            detail="Kasb topilmadi.",
        )

    # 1. Nom o'zgarayotgan bo'lsa
    if "name" in body and body["name"]:
        new_name = str(body["name"]).strip()
        if len(new_name) < 2:
            raise HTTPException(
                status_code=422,
                detail="Kasb nomi kamida 2 ta belgidan iborat bo'lishi kerak.",
            )

        # Takrorlanmaslik tekshiruvi
        if new_name.lower() != profession.name.lower():
            existing = db.scalar(
                select(Profession).where(
                    Profession.name.ilike(new_name),
                    Profession.id != profession_id
                )
            )
            if existing:
                raise HTTPException(
                    status_code=409,
                    detail=f"'{new_name}' nomli kasb allaqachon mavjud.",
                )
        
        # Agar kasb nomi o'zgarsa, ushbu kasbdagi xodimlarning ham nomini yangilash kerak bo'lishi mumkin:
        old_name = profession.name
        profession.name = new_name
        
        # Xodimlardagi kasb nomini sinxronlash
        workers = db.scalars(select(Worker).where(Worker.profession == old_name)).all()
        for w in workers:
            w.profession = new_name

    # 2. Faollik holati o'zgarayotgan bo'lsa
    if "is_active" in body and body["is_active"] is not None:
        profession.is_active = bool(body["is_active"])

    try:
        db.commit()
        db.refresh(profession)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Kasbni yangilashda xatolik yuz berdi.",
        )

    return profession


@router.delete("/{profession_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_profession(
    profession_id: int,
    db: Session = Depends(get_db),
    _user=Depends(require_head_or_admin),
):
    """Kasbni o'chirish (agar xodimlarga biriktirilmagan bo'lsa)"""
    profession = db.get(Profession, profession_id)

    if profession is None:
        raise HTTPException(
            status_code=404,
            detail="Kasb topilmadi.",
        )
    if not profession.is_active:
        return None  # allaqachon arxivlangan — takroriy so'rov xato emas

    # Faol xodimlardan birortasi shu kasbga biriktirilgan bo'lsa o'chirilmaydi
    used_by_worker = db.scalar(
        select(Worker.id)
        .where(Worker.profession == profession.name, Worker.is_active.is_(True))
        .limit(1)
    )

    if used_by_worker is not None:
        raise HTTPException(
            status_code=409,
            detail=(
                "Ushbu kasbga biriktirilgan faol xodimlar mavjud. "
                "Avval xodimlarning kasbini o‘zgartiring."
            ),
        )

    # Soft delete (arxivlash)
    profession.is_active = False
    db.commit()

    return None