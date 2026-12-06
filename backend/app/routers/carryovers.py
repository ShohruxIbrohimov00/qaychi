# app/routers/carryovers.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.utils import now_tashkent
from app.database import get_db
from app.models import CarryoverStatus, MachineCarryoverWork
from app.schemas.carryover import CarryoverCancel, MachineCarryoverOut

router = APIRouter(prefix="/api/carryovers", tags=["carryovers"])


@router.get("", response_model=list[MachineCarryoverOut])
def list_carryovers(
    machine_id: int | None = Query(None),
    status_filter: CarryoverStatus | None = Query(None, alias="status"),
    active_only: bool = Query(True, description="Faqat ochiq va rejaga qo'shilgan qarzlar"),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Mashinalarning bajarilmay qolgan (ehtiyot qismli) ishlari ro'yxati."""
    q = db.query(MachineCarryoverWork)
    if machine_id:
        q = q.filter(MachineCarryoverWork.machine_id == machine_id)
    if status_filter:
        q = q.filter(MachineCarryoverWork.status == status_filter)
    elif active_only:
        q = q.filter(MachineCarryoverWork.status.in_(
            [CarryoverStatus.OPEN, CarryoverStatus.ASSIGNED]
        ))
    return q.order_by(MachineCarryoverWork.machine_id, MachineCarryoverWork.id).all()


@router.post("/{carryover_id}/cancel", response_model=MachineCarryoverOut)
def cancel_carryover(
    carryover_id: int,
    body: CarryoverCancel,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Muhandis qarzni qo'lda bekor qiladi (masalan, ish endi kerak emas)."""
    role = getattr(current_user.role, "value", current_user.role)
    if role not in {"admin", "engineer"}:
        raise HTTPException(403, "Faqat muhandis yoki admin bekor qila oladi")

    co = db.get(MachineCarryoverWork, carryover_id)
    if not co:
        raise HTTPException(404, "Qarz topilmadi")
    if co.status != CarryoverStatus.OPEN:
        raise HTTPException(400, "Faqat ochiq qarzni bekor qilish mumkin (rejaga qo'shilgani bekor bo'lmaydi)")

    co.status = CarryoverStatus.CANCELLED
    co.closed_at = now_tashkent()
    co.reason = f"Bekor qilindi ({current_user.full_name}): {body.reason}"
    db.commit()
    db.refresh(co)
    return co