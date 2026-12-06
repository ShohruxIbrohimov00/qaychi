# app/routers/shift_rosters.py
import datetime as dt
from datetime import datetime, date, time
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import ShiftRoster, Shift, Worker, ShiftStatus, ShiftType, WorkOrder, WorkStatus, User, UserRole
from app.schemas.shift_roster import ShiftRosterCreate, ShiftRosterOut, ShiftRosterAbsence
from app.core.deps import get_current_user
# ✅ SOF TOSHKENT VAQTI STANDARTI IMPORT QILINDI
from app.core.utils import now_tashkent

router = APIRouter(prefix="/api/shift-rosters", tags=["shift-rosters"])


def _require_master_or_admin(user: User):
    """Davomatni faqat usta, smena boshlig'i yoki admin boshqara oladi"""
    role_val = getattr(user.role, "value", user.role)
    if role_val not in ["admin", "master", "chief", "manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Davomatni o'zgartirish huquqi faqat usta yoki adminga berilgan"
        )


def _to_out(r: ShiftRoster) -> ShiftRosterOut:
    """ShiftRoster -> ShiftRosterOut"""
    worker_name = None
    worker_profession = None
    if r.worker:
        worker_name = r.worker.full_name
        worker_profession = r.worker.profession

    replacement_worker_name = None
    if r.replacement_worker:
        replacement_worker_name = r.replacement_worker.full_name

    return ShiftRosterOut(
        id=r.id,
        shift_id=r.shift_id,
        worker_id=r.worker_id,
        brigade_id=r.brigade_id,
        tabel_number=r.tabel_number,
        is_present=r.is_present,
        absence_reason=r.absence_reason,
        replacement_worker_id=r.replacement_worker_id,
        created_at=r.created_at,
        worker_name=worker_name,
        worker_profession=worker_profession,
        replacement_worker_name=replacement_worker_name,
    )


@router.get("", response_model=list[ShiftRosterOut])
def list_rosters(
    shift_id: int | None = Query(None, description="Smena ID bo'yicha filtrlash"),
    shift_date: date | None = Query(None, description="Sana bo'yicha filtrlash"),
    shift_type: ShiftType | None = Query(None, description="Smena turi: day/night"),
    brigade_id: int | None = Query(None, description="Brigada ID bo'yicha filtrlash"),
    is_present: bool | None = Query(None, description="Haqiqatan ham kelganlar"),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Smena tarkibi ro'yxati"""
    q = db.query(ShiftRoster).options(
        joinedload(ShiftRoster.worker),
        joinedload(ShiftRoster.replacement_worker),
        joinedload(ShiftRoster.shift),
    )

    if shift_id:
        q = q.filter(ShiftRoster.shift_id == shift_id)
    if shift_date:
        q = q.join(Shift).filter(Shift.shift_date == shift_date)
    if shift_type:
        q = q.join(Shift).filter(Shift.shift_type == shift_type)
    if brigade_id:
        q = q.filter(ShiftRoster.brigade_id == brigade_id)
    if is_present is not None:
        q = q.filter(ShiftRoster.is_present == is_present)

    rows = q.order_by(ShiftRoster.shift_id, ShiftRoster.id).all()
    return [_to_out(r) for r in rows]


@router.get("/by-shift/{shift_id}", response_model=list[ShiftRosterOut])
def list_by_shift(shift_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Bitta smena tarkibi"""
    shift = db.query(Shift).filter(Shift.id == shift_id).first()
    if not shift:
        raise HTTPException(404, "Smena topilmadi")

    rows = (
        db.query(ShiftRoster)
        .options(
            joinedload(ShiftRoster.worker),
            joinedload(ShiftRoster.replacement_worker),
        )
        .filter(ShiftRoster.shift_id == shift_id)
        .order_by(ShiftRoster.id)
        .all()
    )
    return [_to_out(r) for r in rows]


@router.post("", response_model=ShiftRosterOut, status_code=status.HTTP_201_CREATED)
def add_to_roster(
    body: ShiftRosterCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Smena tarkibiga yangi ishchi qo'shish (Usta yoki Admin)"""
    _require_master_or_admin(current_user)

    shift = db.query(Shift).filter(Shift.id == body.shift_id).first()
    if not shift:
        raise HTTPException(404, "Smena topilmadi")
    if shift.status != ShiftStatus.OPEN:
        raise HTTPException(400, "Faqat ochiq smenaga ishchi qo'shish mumkin")

    worker = db.query(Worker).filter(
        Worker.id == body.worker_id,
        Worker.is_active == True
    ).first()
    if not worker:
        raise HTTPException(400, "Ishchi topilmadi yoki faol emas")

    existing = db.query(ShiftRoster).filter(
        ShiftRoster.shift_id == body.shift_id,
        ShiftRoster.worker_id == body.worker_id,
    ).first()
    if existing:
        raise HTTPException(400, f"'{worker.full_name}' allaqachon shu smenada ro'yxatda bor")

    if body.replacement_worker_id:
        replacement = db.query(Worker).filter(
            Worker.id == body.replacement_worker_id,
            Worker.is_active == True
        ).first()
        if not replacement:
            raise HTTPException(400, "Almashtiruvchi ishchi topilmadi yoki faol emas")

    r = ShiftRoster(
        shift_id=body.shift_id,
        worker_id=body.worker_id,
        brigade_id=shift.brigade_id,
        tabel_number=worker.tabel_number,
        is_present=body.is_present,
        absence_reason=body.absence_reason,
        replacement_worker_id=body.replacement_worker_id,
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return _to_out(r)


# ✅ USTA VA ADMIN KELMAGANLIKNI BELGILAY OLADI
@router.post("/{roster_id}/absence", response_model=ShiftRosterOut)
def mark_absence(
    roster_id: int,
    body: ShiftRosterAbsence,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Ishchini kelmadi deb belgilash (Usta yoki Admin)"""
    _require_master_or_admin(current_user)

    r = db.query(ShiftRoster).options(
        joinedload(ShiftRoster.shift),
        joinedload(ShiftRoster.worker)
    ).filter(ShiftRoster.id == roster_id).first()
    if not r:
        raise HTTPException(404, "Roster topilmadi")

    if r.shift and r.shift.status != ShiftStatus.OPEN:
        raise HTTPException(400, "Yopiq smenada davomatni o'zgartirib bo'lmaydi")

    # 🛑 XAVFSIZLIK: Agar bu chilangarda bajarilayotgan (in_progress) ish bo'lsa, kelmadi qilishga yo'l qo'ymaymiz!
    active_order = db.query(WorkOrder).filter(
        WorkOrder.shift_id == r.shift_id,
        WorkOrder.worker_id == r.worker_id,
        WorkOrder.status.in_([WorkStatus.IN_PROGRESS, WorkStatus.ASSIGNED])
    ).first()
    if active_order:
        worker_name = r.worker.full_name if r.worker else "Ishchi"
        raise HTTPException(
            status_code=400,
            detail=f"{worker_name} nomida #{active_order.garage_number} texnikasida faol topshiriq mavjud! Avval o'sha topshiriqni boshqa chilangarga o'tkazing."
        )

    # Replacement ishchi tekshiruvi
    if body.replacement_worker_id:
        replacement = db.query(Worker).filter(
            Worker.id == body.replacement_worker_id,
            Worker.is_active == True
        ).first()
        if not replacement:
            raise HTTPException(400, "Almashtiruvchi ishchi topilmadi yoki faol emas")

        existing_replacement = db.query(ShiftRoster).filter(
            ShiftRoster.shift_id == r.shift_id,
            ShiftRoster.worker_id == body.replacement_worker_id,
            ShiftRoster.id != roster_id,
        ).first()
        if not existing_replacement:
            new_roster = ShiftRoster(
                shift_id=r.shift_id,
                worker_id=body.replacement_worker_id,
                brigade_id=r.brigade_id,
                tabel_number=replacement.tabel_number,
                is_present=True,
            )
            db.add(new_roster)

    r.is_present = False
    r.absence_reason = body.absence_reason.strip() if body.absence_reason else "Sababsiz"
    r.replacement_worker_id = body.replacement_worker_id

    db.commit()
    db.refresh(r)
    return _to_out(r)


# ✅ USTA VA ADMIN KELDI DEB QAYTARA OLADI
@router.post("/{roster_id}/present", response_model=ShiftRosterOut)
def mark_present(
    roster_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Ishchini kelgan deb belgilash (Usta yoki Admin)"""
    _require_master_or_admin(current_user)

    r = db.query(ShiftRoster).options(
        joinedload(ShiftRoster.shift)
    ).filter(ShiftRoster.id == roster_id).first()
    if not r:
        raise HTTPException(404, "Roster topilmadi")

    if r.shift and r.shift.status != ShiftStatus.OPEN:
        raise HTTPException(400, "Yopiq smenada davomatni o'zgartirib bo'lmaydi")

    r.is_present = True
    r.absence_reason = None
    r.replacement_worker_id = None

    db.commit()
    db.refresh(r)
    return _to_out(r)


@router.delete("/{roster_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_roster(
    roster_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Ishchini smena tarkibidan o'chirish"""
    _require_master_or_admin(current_user)

    r = db.query(ShiftRoster).options(
        joinedload(ShiftRoster.shift)
    ).filter(ShiftRoster.id == roster_id).first()
    if not r:
        raise HTTPException(404, "Roster topilmadi")

    if r.shift and r.shift.status != ShiftStatus.OPEN:
        raise HTTPException(400, "Yopiq smenadan o'chirib bo'lmaydi")

    # Bajarilayotgan topshiriqlari bo'lsa o'chirmaymiz
    has_orders = db.query(WorkOrder).filter(
        WorkOrder.shift_id == r.shift_id,
        WorkOrder.worker_id == r.worker_id,
        WorkOrder.status.in_([WorkStatus.IN_PROGRESS, WorkStatus.ASSIGNED])
    ).first()
    if has_orders:
        raise HTTPException(
            status_code=400,
            detail="Ushbu ishchiga biriktirilgan topshiriqlar mavjud. Avval ishlarni boshqaga o'tkazing."
        )

    db.delete(r)
    db.commit()