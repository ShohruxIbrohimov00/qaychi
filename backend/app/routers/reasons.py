# app/routers/reasons.py
"""
Sabablar ma'lumotnomasi (ish bajarilmadi / noto'g'ri bajarildi).

Qoidalar:
  * Sabab HECH QACHON o'chirilmaydi (tarix saqlanishi uchun). Faqat is_active=False qilinadi.
  * Kategoriya va tur yaratilgandan keyin o'zgartirilmaydi (eski yozuvlar ma'nosi buzilmasin).
  * Nomi o'zgartirilsa ham tarix buzilmaydi: topshiriqda sabab nomi snapshot sifatida saqlanadi.
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models import ReasonCategory, ReasonKind, WorkReason
from app.schemas.reason import WorkReasonCreate, WorkReasonOut, WorkReasonUpdate

router = APIRouter(prefix="/api/reasons", tags=["reasons"])


def _require_editor(user) -> None:
    role = getattr(user.role, "value", user.role)
    if role not in {"admin", "engineer"}:
        raise HTTPException(403, "Faqat muhandis yoki admin sabablarni boshqara oladi")


def _find_duplicate(
    db: Session,
    category: ReasonCategory,
    kind: ReasonKind,
    name: str,
    exclude_id: int | None = None,
) -> WorkReason | None:
    q = db.query(WorkReason).filter(
        WorkReason.category == category,
        WorkReason.kind == kind,
        func.lower(WorkReason.name) == name.lower(),
    )
    if exclude_id:
        q = q.filter(WorkReason.id != exclude_id)
    return q.first()


@router.get("", response_model=list[WorkReasonOut])
def list_reasons(
    category: ReasonCategory | None = Query(None),
    kind: ReasonKind | None = Query(None),
    active_only: bool = Query(True, description="Faqat faol sabablar"),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(WorkReason)
    if category:
        q = q.filter(WorkReason.category == category)
    if kind:
        q = q.filter(WorkReason.kind == kind)
    if active_only:
        q = q.filter(WorkReason.is_active == True)
    return q.order_by(
        WorkReason.category, WorkReason.kind, WorkReason.sort_order, WorkReason.id
    ).all()


@router.post("", response_model=WorkReasonOut, status_code=status.HTTP_201_CREATED)
def create_reason(
    body: WorkReasonCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    _require_editor(current_user)
    name = body.name.strip()

    existing = _find_duplicate(db, body.category, body.kind, name)
    if existing:
        if existing.is_active:
            raise HTTPException(400, "Bu sabab ushbu ro'yxatda allaqachon mavjud")
        # nofaol bo'lib qolgan bo'lsa, qayta faollashtiramiz (tarix saqlanadi)
        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return existing

    sort_order = body.sort_order
    if not sort_order:
        last = db.query(func.max(WorkReason.sort_order)).filter(
            WorkReason.category == body.category,
            WorkReason.kind == body.kind,
        ).scalar()
        sort_order = (last or 0) + 1

    reason = WorkReason(
        category=body.category,
        kind=body.kind,
        name=name,
        sort_order=sort_order,
        is_active=True,
    )
    db.add(reason)
    db.commit()
    db.refresh(reason)
    return reason


@router.patch("/{reason_id}", response_model=WorkReasonOut)
def update_reason(
    reason_id: int,
    body: WorkReasonUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    _require_editor(current_user)

    reason = db.get(WorkReason, reason_id)
    if not reason:
        raise HTTPException(404, "Sabab topilmadi")

    data = body.model_dump(exclude_unset=True)

    if "name" in data and data["name"] is not None:
        name = data["name"].strip()
        if _find_duplicate(db, reason.category, reason.kind, name, exclude_id=reason.id):
            raise HTTPException(400, "Bu nomdagi sabab ushbu ro'yxatda allaqachon bor")
        reason.name = name

    if "sort_order" in data and data["sort_order"] is not None:
        reason.sort_order = data["sort_order"]

    if "is_active" in data and data["is_active"] is not None:
        reason.is_active = data["is_active"]

    db.commit()
    db.refresh(reason)
    return reason


# DIQQAT: DELETE endpoint ataylab yo'q. Sabablar tarix uchun saqlanadi, faqat nofaol qilinadi.