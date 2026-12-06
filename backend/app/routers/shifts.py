# app/routers/shifts.py
import datetime as dt
from datetime import datetime, date, time
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import (
    Shift, ShiftStatus, ShiftType, ShiftRoster,
    Brigade, Worker, User, UserRole,
    WorkOrder, WorkStatus, MaintenancePlan, PlanStatus,
    ActOfAcceptance, ActStatus, ActItem, ActItemResult, ActHistory,
)
from app.schemas.shift import ShiftOpen, ShiftClose, ShiftOut, ShiftCloseOut
from app.schemas.shift_roster import ShiftRosterOut
from sqlalchemy import and_, or_

from app.core.deps import get_current_user
from app.services.act_builder import ActNotReady, build_act_for_plan
# ✅ SOF TOSHKENT VAQTI STANDARTI IMPORT QILINDI
from app.core.utils import now_tashkent, today_tashkent

from app.services.shift_link import current_open_shift, stale_open_shifts

router = APIRouter(prefix="/api/shifts", tags=["shifts"])


def _roster_to_out(r: ShiftRoster) -> ShiftRosterOut:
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


def _to_out(s: Shift) -> ShiftOut:
    """Shift -> ShiftOut"""
    brigade_name = None
    if s.brigade:
        brigade_name = s.brigade.name

    master_name = None
    if s.master_id:
        master = s.master
        master_name = master.full_name if master else None

    roster_out = [_roster_to_out(r) for r in s.roster]

    return ShiftOut(
        id=s.id,
        shift_date=s.shift_date,
        shift_type=s.shift_type,
        brigade_id=s.brigade_id,
        master_id=s.master_id,
        status=s.status,
        opened_at=s.opened_at,
        closed_at=s.closed_at,
        planned_end_at=s.planned_end_at,
        notes=s.notes,
        created_at=s.created_at,
        present_workers_count=s.present_workers_count,
        brigade_name=brigade_name,
        master_name=master_name,
        roster=roster_out,
    )


# ═══════ Ro'yxat ═══════
@router.get("", response_model=list[ShiftOut])
def list_shifts(
    shift_date: date | None = Query(None),
    shift_type: ShiftType | None = Query(None),
    brigade_id: int | None = Query(None),
    status_filter: ShiftStatus | None = Query(None, alias="status"),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Smenalar ro'yxati"""
    q = db.query(Shift).options(
        joinedload(Shift.brigade),
        joinedload(Shift.master),
        joinedload(Shift.roster).joinedload(ShiftRoster.worker),
        joinedload(Shift.roster).joinedload(ShiftRoster.replacement_worker),
    )

    if shift_date:
        q = q.filter(Shift.shift_date == shift_date)
    if shift_type:
        q = q.filter(Shift.shift_type == shift_type)
    if brigade_id:
        q = q.filter(Shift.brigade_id == brigade_id)
    if status_filter:
        q = q.filter(Shift.status == status_filter)

    # Bir sanada bir nechta smena bo'lsa — OCHIQ smena birinchi (sahifa aynan uni ko'rsatadi)
    rows = q.order_by(Shift.shift_date.desc(), Shift.shift_type,
                      (Shift.status == ShiftStatus.OPEN).desc(), Shift.opened_at.desc()).all()
    return [_to_out(s) for s in rows]


# ═══════ Yopilmay qolib ketgan (eskirgan) ochiq smenalar ═══════
@router.get("/stale", response_model=list[ShiftOut])
def list_stale_shifts(db: Session = Depends(get_db), _=Depends(get_current_user)):
    """16 soatdan ortiq ochiq turgan smenalar — "Smena" sahifasida ogohlantirish va yopish uchun."""
    return [_to_out(s) for s in stale_open_shifts(db)]


@router.get("/{shift_id}", response_model=ShiftOut)
def get_shift(shift_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Bitta smena ma'lumoti"""
    s = db.query(Shift).options(
        joinedload(Shift.brigade),
        joinedload(Shift.master),
        joinedload(Shift.roster).joinedload(ShiftRoster.worker),
        joinedload(Shift.roster).joinedload(ShiftRoster.replacement_worker),
    ).filter(Shift.id == shift_id).first()

    if not s:
        raise HTTPException(404, "Smena topilmadi")
    return _to_out(s)


# ✅ SMENANI OCHISH (Sof Toshkent vaqti va sanasi bilan)
@router.post("/open", response_model=ShiftOut, status_code=status.HTTP_201_CREATED)
def open_shift(
    body: ShiftOpen,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Usta smenani ochadi (Toshkent vaqti bo'yicha qat'iy nazorat bilan)"""
    if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
        raise HTTPException(403, "Faqat usta yoki admin smena ochishi mumkin")

    # 1. SANA TEKSHIRUVI: Toshkent sanasi bilan tekshiramiz (UTC xatosi yo'qotildi!)
    today = today_tashkent()
    if body.shift_date < today:
        raise HTTPException(400, "O'tgan sanalar uchun yangi smena ochish mumkin emas.")
    
    if body.shift_date > today:
        raise HTTPException(400, "Faqat joriy kun uchun smena ochish mumkin.")

    # 2. VAQT TEKSHIRUVI: Aynan Toshkent soatini tekshiramiz
    now_time = now_tashkent().time()
    
    if body.shift_type == ShiftType.DAY:
        # Kunduzgi: 06:00 dan 14:00 gacha
        if not (time(6, 0) <= now_time <= time(14, 0)):
            raise HTTPException(
                400, 
                f"Kunduzgi smenani faqat 06:00 dan 14:00 gacha ochish mumkin. Hozirgi Toshkent vaqti: {now_time.strftime('%H:%M')}"
            )
    elif body.shift_type == ShiftType.NIGHT:
        # Tungi: 14:00 dan 02:00 gacha (ertasi kuni) — kunduzgi smena tugashi bilan ochish mumkin
        if not (now_time >= time(14, 0) or now_time <= time(2, 0)):
            raise HTTPException(
                400,
                f"Tungi smenani faqat 14:00 dan 02:00 gacha ochish mumkin. Hozirgi Toshkent vaqti: {now_time.strftime('%H:%M')}"
            )

    # 3. Brigada tekshiruvi
    brigade = db.query(Brigade).filter(
        Brigade.id == body.brigade_id,
        Brigade.is_active == True
    ).first()
    if not brigade:
        raise HTTPException(404, "Brigada topilmadi yoki nofaol")

    # 3.1 Yopilmay qolib ketgan eski smena bo'lsa — avval uni yopish kerak
    stale = stale_open_shifts(db)
    if stale:
        s = stale[0]
        kind = "kunduzgi" if s.shift_type == ShiftType.DAY else "tungi"
        bname = s.brigade.name if s.brigade else f"#{s.brigade_id}"
        raise HTTPException(
            400,
            f"Oldingi smena yopilmay qolgan: {s.shift_date.strftime('%d.%m.%Y')} {kind}, '{bname}' brigadasi (#{s.id}). "
            "Avval uni 'Smena' sahifasida yoping, keyin yangi smena oching.",
        )

    # 4. Takrorlanishni tekshirish
    existing_active_shift = db.query(Shift).filter(
        Shift.shift_date == body.shift_date,
        Shift.shift_type == body.shift_type,
        Shift.status == ShiftStatus.OPEN,
    ).first()
    
    if existing_active_shift:
        raise HTTPException(
            400,
            f"Bu sanada va smenada allaqachon '{existing_active_shift.brigade.name}' brigadasi uchun smena ochilgan."
        )

    # ✅ Toshkent vaqti bilan muhrlash
    now = now_tashkent()

    shift = Shift(
        shift_date=body.shift_date,
        shift_type=body.shift_type,
        brigade_id=body.brigade_id,
        master_id=current_user.id,
        status=ShiftStatus.OPEN,
        opened_at=now,
        planned_end_at=body.planned_end_at,
        notes=body.notes,
    )
    db.add(shift)
    db.flush()

    # Roster qo'shish
    for entry in body.roster:
        worker = db.query(Worker).filter(
            Worker.id == entry.worker_id,
            Worker.is_active == True
        ).first()
        if not worker:
            raise HTTPException(400, f"Ishchi topilmadi yoki nofaol: id={entry.worker_id}")

        roster = ShiftRoster(
            shift_id=shift.id,
            worker_id=entry.worker_id,
            brigade_id=brigade.id,
            tabel_number=worker.tabel_number,
            is_present=entry.is_present,
            absence_reason=entry.absence_reason,
            replacement_worker_id=entry.replacement_worker_id,
        )
        db.add(roster)

    db.commit()
    db.refresh(shift)
    return _to_out(shift)


# ═══════ TZ 3.8: Smena yopilishi (Mashinalar avtomatik chiqarilmaydi!) ═══════
@router.post("/{shift_id}/close", response_model=ShiftCloseOut)
def close_shift(
    shift_id: int,
    body: ShiftClose,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Smenani yopish va dalolatnomalarni shakllantirish (TZ 3.8).
    DIQQAT: Smena yopilishi mashinani avtomatik TXKdan chiqarmaydi!
    Mashina faqat usta "TXK dan chiqarish" qilganda liniyaga chiqadi.
    """
    if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
        raise HTTPException(403, "Faqat usta yoki admin smenani yopishi mumkin")

    shift =db.query(Shift).options(
        joinedload(Shift.brigade),
        joinedload(Shift.roster),
    ).filter(Shift.id == shift_id).first()

    if not shift:
        raise HTTPException(404, "Smena topilmadi")
    if shift.status != ShiftStatus.OPEN:
        raise HTTPException(400, "Smena allaqachon yopilgan")

    # ✅ Toshkent vaqti
    now = now_tashkent()

    # Shu smenaga tegishli rejalar: sana/smena turi mos kelganlar + shu smenada ishi bajarilganlar
    plan_ids_in_shift = {
        pid for (pid,) in db.query(WorkOrder.plan_id)
        .filter(WorkOrder.shift_id == shift.id, WorkOrder.plan_id.isnot(None))
        .distinct()
        .all()
    }
    plans = (
        db.query(MaintenancePlan)
        .filter(
            MaintenancePlan.status != PlanStatus.CANCELLED,
            or_(
                and_(
                    MaintenancePlan.plan_date == shift.shift_date,
                    MaintenancePlan.shift_type == shift.shift_type,
                ),
                MaintenancePlan.id.in_(plan_ids_in_shift),
            ),
        )
        .order_by(MaintenancePlan.id)
        .all()
    )

    # TZ 3.8: dalolatnoma YAGONA qoida bilan shakllanadi (app/services/act_builder.py).
    # Ishlari hali to'liq ko'rib chiqilmagan rejalar uchun dalolatnoma keyinroq
    # ("Dalolatnoma" sahifasida) shakllantiriladi.
    created_act_ids: list[int] = []
    for plan in plans:
        try:
            act, _created = build_act_for_plan(
                db, plan, current_user,   # smena/brigada ishlar bajarilgan smenadan olinadi
                history_note="Smena yopilishida avtomatik shakllantirildi",
            )
        except ActNotReady:
            continue
        created_act_ids.append(act.id)

    # Smenani yopamiz (Toshkent vaqti bilan)
    shift.status = ShiftStatus.CLOSED
    shift.closed_at = now
    if body.notes:
        shift.notes = (shift.notes or "") + f"\n[Yopish izohi: {body.notes}]"

    db.commit()
    db.refresh(shift)

    return ShiftCloseOut(
        shift=_to_out(shift),
        act_ids=created_act_ids,
    )


# ═══════ DELETE (faqat OPEN smenani) ═══════
@router.delete("/{shift_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_shift(
    shift_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Smenani o'chirish (faqat OPEN holatda)"""
    if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
        raise HTTPException(403, "Faqat usta yoki admin smena o'chira oladi")

    s = db.query(Shift).filter(Shift.id == shift_id).first()
    if not s:
        raise HTTPException(404, "Smena topilmadi")
    if s.status != ShiftStatus.OPEN:
        raise HTTPException(400, "Faqat ochiq smenani o'chirish mumkin")

    orders_count = db.query(WorkOrder).filter(WorkOrder.shift_id == shift_id).count()
    if orders_count > 0:
        raise HTTPException(
            400,
            f"Bu smenaga {orders_count} ta topshiriq bog'langan. Avval ularni o'chiring yoki boshqa smenaga ko'chiring."
        )

    db.delete(s)
    db.commit()


# ═══════ Joriy ochiq (faol) smenani olish ═══════
@router.get("/current/active", response_model=ShiftOut | None)
def get_current_active_shift(
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """
    Hozirda ochilgan va hali yopilmagan (OPEN) eng oxirgi smenani qaytaradi.
    Tungi smena soat 00:00 dan keyin ham yopilmaguncha aktiv hisoblanadi.
    Yopilmay qolib ketgan eski smena (16 soatdan oshgan) bu yerda qaytarilmaydi —
    uni "Smena" sahifasi /api/shifts/stale orqali ko'rsatadi.
    """
    current = current_open_shift(db)
    if not current:
        return None
    active_shift = (
        db.query(Shift)
        .options(
            joinedload(Shift.brigade),
            joinedload(Shift.master),
            joinedload(Shift.roster).joinedload(ShiftRoster.worker),
        )
        .filter(Shift.id == current.id)
        .first()
    )
    if not active_shift:
        return None
    return _to_out(active_shift)
