# app/routers/workers.py
import datetime as dt
from datetime import datetime, date, time
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, false

from app.database import get_db
from app.models import (
    Worker, User, UserRole, Brigade,
    WorkOrder, WorkStatus, ActOfAcceptance, ActStatus,
    ShiftRoster, Shift,
)
from app.schemas.worker import (
    WorkerCreate, WorkerUpdate, WorkerOut,
    WorkerHistoryOut, WorkerHistoryItemOut,
)
from app.core.security import get_password_hash
from app.core.deps import get_current_user, require_head_or_admin
# ✅ SOF TOSHKENT VAQTI STANDARTI IMPORT QILINDI
from app.core.utils import now_tashkent

router = APIRouter(prefix="/api/workers", tags=["workers"])


def _check_account_rights(
    current_user: User,
    target_user: User | None = None,
    new_role: UserRole | None = None,
) -> None:
    """
    Huquqni oshirishdan himoya:
      * Admin bo'lmagan foydalanuvchi faqat WORKER rolidagi akkauntni yarata/o'zgartira oladi.
      * Boshqa roldagi (usta, muhandis, admin...) akkauntning login/paroli/rolini faqat admin o'zgartiradi.
    """
    if current_user.role == UserRole.ADMIN:
        return
    if new_role is not None and new_role != UserRole.WORKER:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Ishchidan boshqa tizim rolini faqat Administrator bera oladi",
        )
    if target_user is not None and target_user.role != UserRole.WORKER:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Bu akkaunt ishchi akkaunti emas — uni faqat Administrator o'zgartira oladi",
        )


# RFID karta UID si — maxfiy: uni bilgan odam kartasiz kioskda boshqa ishchi nomidan ish boshlashi mumkin.
RFID_VIEW_ROLES = {UserRole.ADMIN, UserRole.ENGINEER, UserRole.MANAGER, UserRole.CHIEF}


def _can_see_rfid(user: User | None) -> bool:
    return user is not None and user.role in RFID_VIEW_ROLES


def _to_out(w: Worker, show_rfid: bool = True) -> WorkerOut:
    """Worker -> WorkerOut (show_rfid=False bo'lsa RFID UID yashiriladi)"""
    username = None
    system_role = None
    if w.user:
        username = w.user.username
        system_role = w.user.role.value if hasattr(w.user.role, "value") else str(w.user.role)

    brigade_name = None
    if w.brigade:
        brigade_name = w.brigade.name

    return WorkerOut(
        id=w.id,
        tabel_number=w.tabel_number,
        full_name=w.full_name,
        profession=w.profession,
        rfid_card=w.rfid_card if show_rfid else None,
        position=w.position,
        department=w.department,
        rank=w.rank,
        shift_pattern=w.shift_pattern,
        shift_start_date=w.shift_start_date,
        brigade_id=w.brigade_id,
        user_id=w.user_id,
        is_field_worker=w.is_field_worker,
        is_active=w.is_active,
        created_at=w.created_at,
        brigade_name=brigade_name,
        username=username,
        system_role=system_role,
    )


# ═══════ Ro'yxat ═══════
@router.get("", response_model=list[WorkerOut])
def list_workers(
    active_only: bool = Query(True, description="Faqat faol ishchilar"),
    field_workers_only: bool = Query(False, description="Faqat topshiriq oladigan ishchilar"),
    brigade_id: int | None = Query(None, description="Brigada bo'yicha filtrlash"),
    search: str | None = Query(None, description="Ism yoki tabel raqami bo'yicha qidiruv"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Ishchilar ro'yxati"""
    show_rfid = _can_see_rfid(current_user)
    q = db.query(Worker).options(
        joinedload(Worker.brigade),
        joinedload(Worker.user),
    )

    if active_only:
        q = q.filter(Worker.is_active == True)
    if field_workers_only:
        q = q.filter(Worker.is_field_worker == True)
    if brigade_id:
        q = q.filter(Worker.brigade_id == brigade_id)
    if search and search.strip():
        like = f"%{search.strip().lower()}%"
        q = q.filter(
            (Worker.full_name.ilike(like))
            | (Worker.tabel_number.ilike(like))
            | (Worker.profession.ilike(like))
            | ((Worker.rfid_card.ilike(like)) if show_rfid else false())
        )

    rows = q.order_by(Worker.full_name).all()
    return [_to_out(w, show_rfid) for w in rows]


# ═══════ Ishchi kabineti ═══════
# ⚠️ "/me/..." marshruti "/{worker_id}/..." dan OLDIN e'lon qilinishi shart,
# aks holda "me" so'zi worker_id sifatida qabul qilinib 422 xato beradi.
@router.get("/me/history", response_model=WorkerHistoryOut)
def my_history(
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """O'z ish tarixingizni ko'rish"""
    user_role = getattr(current_user.role, "value", current_user.role)
    if user_role != "worker" or not current_user.worker:
        raise HTTPException(403, "Bu endpoint faqat ishchilar uchun")

    return worker_history(
        worker_id=current_user.worker.id,
        year=year,
        month=month,
        db=db,
        current_user=current_user,
    )


@router.get("/{worker_id}", response_model=WorkerOut)
def get_worker(worker_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Bitta ishchi ma'lumoti"""
    w = db.query(Worker).options(
        joinedload(Worker.brigade),
        joinedload(Worker.user),
    ).filter(Worker.id == worker_id).first()
    if not w:
        raise HTTPException(404, "Ishchi topilmadi")
    return _to_out(w, _can_see_rfid(current_user))


# ═══════ Yaratish (akkaunt bilan) ═══════
@router.post("", response_model=WorkerOut, status_code=status.HTTP_201_CREATED)
def create_worker(
    body: WorkerCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_head_or_admin),
):
    """Yangi ishchi yaratish (ixtiyoriy tizim akkaunti va RFID bilan)"""
    clean_tabel = body.tabel_number.strip()
    if db.query(Worker).filter(Worker.tabel_number == clean_tabel).first():
        raise HTTPException(400, f"Ushbu [{clean_tabel}] tabel raqami allaqachon mavjud")
    
    # RFID karta band emasligini tekshirish
    if body.rfid_card and body.rfid_card.strip():
        clean_rfid = body.rfid_card.strip()
        existing_rfid = db.query(Worker).filter(Worker.rfid_card == clean_rfid).first()
        if existing_rfid:
            raise HTTPException(
                status_code=400, 
                detail=f"Ushbu RFID karta ({clean_rfid}) allaqachon boshqa xodimga ({existing_rfid.full_name}) biriktirilgan!"
            )

    # Brigada mavjudligini tekshirish
    if body.brigade_id:
        brigade = db.query(Brigade).filter(
            Brigade.id == body.brigade_id,
            Brigade.is_active == True
        ).first()
        if not brigade:
            raise HTTPException(400, "Brigada topilmadi yoki nofaol")

    user_id = None
    now = now_tashkent()

    # user_id berilgan bo'lsa - mavjud akkauntga ulash
    if body.user_id:
        existing_user = db.query(User).filter(User.id == body.user_id).first()
        if not existing_user:
            raise HTTPException(400, "Ko'rsatilgan foydalanuvchi topilmadi")
        _check_account_rights(current_user, target_user=existing_user)

        other_worker = db.query(Worker).filter(
            Worker.user_id == body.user_id
        ).first()
        if other_worker:
            raise HTTPException(400, "Bu foydalanuvchi allaqachon boshqa ishchiga biriktirilgan")
        user_id = body.user_id

    # username + password berilgan bo'lsa - yangi akkaunt ochish
    elif body.username and body.password:
        clean_username = body.username.strip()
        if db.query(User).filter(User.username == clean_username).first():
            raise HTTPException(400, "Ushbu login (username) allaqachon band")

        user_role = body.system_role or UserRole.WORKER
        _check_account_rights(current_user, new_role=user_role)

        new_user = User(
            username=clean_username,
            password_hash=get_password_hash(body.password),
            full_name=body.full_name.strip(),
            role=user_role,
            is_active=True,
            created_at=now,
        )
        db.add(new_user)
        db.flush()
        user_id = new_user.id

    # Worker yaratish (Toshkent vaqti bilan)
    worker_data = body.model_dump(exclude={"username", "password", "system_role", "user_id"})
    worker_data["tabel_number"] = clean_tabel
    worker_data["full_name"] = body.full_name.strip()
    if body.rfid_card:
        worker_data["rfid_card"] = body.rfid_card.strip()

    w = Worker(**worker_data, user_id=user_id, created_at=now)
    db.add(w)
    db.commit()
    db.refresh(w)
    return _to_out(w)


# ═══════ Tahrirlash ═══════
@router.patch("/{worker_id}", response_model=WorkerOut)
def update_worker(
    worker_id: int,
    body: WorkerUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_head_or_admin),
):
    """Ishchini tahrirlash (akkaunt ma'lumotlari va RFID ham)"""
    w = db.query(Worker).filter(Worker.id == worker_id).first()
    if not w:
        raise HTTPException(404, "Ishchi topilmadi")

    # 0. Huquqni oshirishdan himoya: ishchi BO'LMAGAN akkauntga (admin, usta, muhandis...) bog'langan
    #    kartochkaning shaxsni aniqlovchi maydonlarini (RFID, tabel, F.I.Sh., faollik) faqat admin o'zgartiradi.
    #    Brigada, lavozim, smena jadvali kabi tashkiliy maydonlar ochiq qoladi.
    if current_user.role != UserRole.ADMIN and w.user_id:
        linked = db.get(User, w.user_id)
        if linked and linked.role != UserRole.WORKER:
            def _norm(v):
                return (v.strip() or None) if isinstance(v, str) else v
            protected = {"rfid_card", "tabel_number", "full_name", "is_active"}
            for field in protected & body.model_fields_set:
                if _norm(getattr(body, field)) != _norm(getattr(w, field)):
                    raise HTTPException(
                        status.HTTP_403_FORBIDDEN,
                        "Bu xodim tizim akkauntiga (ishchi emas) bog'langan — uning RFID, tabel raqami, "
                        "F.I.Sh. va faolligini faqat Administrator o'zgartira oladi",
                    )

    # 1. Tabel raqami unikal tekshiruvi
    if body.tabel_number and body.tabel_number.strip() != w.tabel_number:
        clean_tabel = body.tabel_number.strip()
        existing_tabel = db.query(Worker).filter(
            Worker.tabel_number == clean_tabel,
            Worker.id != w.id
        ).first()
        if existing_tabel:
            raise HTTPException(400, f"Ushbu [{clean_tabel}] tabel raqami boshqa ishchida mavjud")

    # 2. RFID unikalik tekshiruvi
    if body.rfid_card is not None:
        clean_rfid = body.rfid_card.strip() if isinstance(body.rfid_card, str) else None
        
        if clean_rfid == "":
            body.rfid_card = None
        elif clean_rfid != w.rfid_card:
            existing_rfid_worker = db.query(Worker).filter(
                Worker.rfid_card == clean_rfid,
                Worker.id != w.id
            ).first()
            if existing_rfid_worker:
                raise HTTPException(
                    status_code=400,
                    detail=f"Ushbu RFID karta ({clean_rfid}) allaqachon boshqa xodimga ({existing_rfid_worker.full_name}) biriktirilgan!"
                )
            body.rfid_card = clean_rfid

    # 3. Brigada tekshiruvi
    if body.brigade_id and body.brigade_id != w.brigade_id:
        brigade = db.query(Brigade).filter(
            Brigade.id == body.brigade_id,
            Brigade.is_active == True
        ).first()
        if not brigade:
            raise HTTPException(400, "Brigada topilmadi yoki nofaol")

    # 4. Akkaunt bilan ishlash
    if body.username or body.password or body.system_role:
        if w.user_id:
            user = db.query(User).filter(User.id == w.user_id).first()
            if user:
                _check_account_rights(current_user, target_user=user, new_role=body.system_role)
                if body.username and body.username.strip() != user.username:
                    clean_username = body.username.strip()
                    if db.query(User).filter(
                        User.username == clean_username,
                        User.id != user.id
                    ).first():
                        raise HTTPException(400, "Bu login allaqachon band")
                    user.username = clean_username
                if body.password and body.password.strip():
                    user.password_hash = get_password_hash(body.password.strip())
                if body.system_role:
                    user.role = body.system_role
                if body.full_name:
                    user.full_name = body.full_name.strip()
        else:
            if body.username and body.password:
                _check_account_rights(current_user, new_role=body.system_role or UserRole.WORKER)
                clean_username = body.username.strip()
                if db.query(User).filter(User.username == clean_username).first():
                    raise HTTPException(400, "Bu login allaqachon band")
                new_user = User(
                    username=clean_username,
                    password_hash=get_password_hash(body.password.strip()),
                    full_name=body.full_name or w.full_name,
                    role=body.system_role or UserRole.WORKER,
                    is_active=True,
                    created_at=now_tashkent(),
                )
                db.add(new_user)
                db.flush()
                w.user_id = new_user.id

    # 5. Worker maydonlarini yangilash
    update_dict = body.model_dump(
        exclude_unset=True,
        exclude={"username", "password", "system_role", "user_id"}
    )
    for k, v in update_dict.items():
        setattr(w, k, v)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Saqlashda xato: Karta yoki tabel raqami takrorlangan bo'lishi mumkin."
        )

    db.refresh(w)
    return _to_out(w)


# ═══════ Soft delete ═══════
@router.delete("/{worker_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_worker(
    worker_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_head_or_admin),
):
    """Ishchini o'chirish (soft delete)"""
    w = db.query(Worker).filter(Worker.id == worker_id).first()
    if not w:
        raise HTTPException(404, "Ishchi topilmadi")

    active_orders = db.query(WorkOrder).filter(
        WorkOrder.worker_id == worker_id,
        WorkOrder.status.in_([
            WorkStatus.ASSIGNED,
            WorkStatus.IN_PROGRESS,
            WorkStatus.DONE_BY_WORKER,
            WorkStatus.CHECKED_BY_MASTER,
        ])
    ).count()
    if active_orders > 0:
        raise HTTPException(
            400,
            f"Ishchida {active_orders} ta bajarilayotgan topshiriq bor. Avval ularni tugating yoki qayta taqsimlang."
        )

    w.is_active = False

    if w.user_id:
        u = db.query(User).filter(User.id == w.user_id).first()
        if u:
            _check_account_rights(current_user, target_user=u)
            u.is_active = False

    db.commit()


# ═══════ TZ 3.17: Ishchining elektron ish tarixi ═══════
@router.get("/{worker_id}/history", response_model=WorkerHistoryOut)
def worker_history(
    worker_id: int,
    year: int = Query(..., ge=2000, le=2100),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Ishchining oylik elektron ish tarixi"""
    if current_user.role == UserRole.WORKER and (
        not current_user.worker or current_user.worker.id != worker_id
    ):
        raise HTTPException(403, "Faqat o'zingizning ish tarixingizni ko'rishingiz mumkin")

    worker =db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(404, "Ishchi topilmadi")

    shifts_count = (
        db.query(ShiftRoster)
        .join(Shift, ShiftRoster.shift_id == Shift.id)
        .filter(
            ShiftRoster.worker_id == worker_id,
            func.extract('year', Shift.shift_date) == year,
            func.extract('month', Shift.shift_date) == month,
            ShiftRoster.is_present == True,
        )
        .count()
    )

    orders = (
        db.query(WorkOrder)
        .options(joinedload(WorkOrder.machine), joinedload(WorkOrder.act))
        .filter(
            WorkOrder.worker_id == worker_id,
            func.extract('year', WorkOrder.work_date) == year,
            func.extract('month', WorkOrder.work_date) == month,
        )
        .order_by(WorkOrder.work_date.desc(), WorkOrder.id.desc())
        .all()
    )

    machines = set()
    total_norm = 0.0
    items = []

    for o in orders:
        if o.machine:
            machines.add(o.machine.garage_number)

        is_countable = (
            o.status == WorkStatus.ACCEPTED
            and o.act is not None
            and o.act.status == ActStatus.APPROVED
        )
        if is_countable:
            total_norm += (o.norm_hours or 0.0)

        items.append(WorkerHistoryItemOut(
            work_order_id=o.id,
            work_date=o.work_date,
            shift_type=o.shift_type,
            garage_number=o.garage_number,
            txk_type=o.txk_type,
            item_number=o.item_number,
            work_name=o.work_name,
            norm_hours=o.norm_hours or 0.0,
            status=o.status,
            rejection_count=o.rejection_count,
            rejection_reason=o.rejection_reason,
        ))

    return WorkerHistoryOut(
        worker_id=worker.id,
        tabel_number=worker.tabel_number,
        full_name=worker.full_name,
        shifts_count=shifts_count,
        machines=sorted(list(machines)),
        total_norm_hours=round(total_norm, 2),
        items=items,
    )










