import math
import datetime as dt
from datetime import datetime, date, time
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload, selectinload
import logging
from app.database import get_db
from app.models import (
    Machine, MachineStatus, ActOfAcceptance, WorkOrder, Reglament,
    MotoHoursReading, WorkStatus, ActStatus, ActItem, ActItemResult, Shift,
    CarryoverStatus, UserRole,
)
from app.schemas.machine import (
    MachineCreate, MachineUpdate, MachineOut, MachineCalibrate,
    MotoHoursReadingCreate, MotoHoursBulkCreate, MotoHoursReadingOut,
    MachineStatsOut, PagedMachinesOut, MachineTxkHistoryOut,
    MachineTxkHistoryItemOut,
)
from app.schemas.common import ApproverOut, Page
from app.core.deps import get_current_user

# ✅ SOF TOSHKENT VAQTI STANDARTI IMPORT QILINDI
from app.core.utils import now_tashkent, today_tashkent
from app.services.taksirovka_sync import sync_moto_hours
from app.services.reglament_link import link_machine
from app.core.model_key import canonical_brand, canonical_model
from app.services.txk_cycle import (
    CalibrationError, calibrate_cycle, clear_cycle, due_txk, last_served_point, schedule_for,
)

router = APIRouter(prefix="/api/machines", tags=["machines"])
logger = logging.getLogger("uat")

# Texnika ma'lumotlari va moto-soatni o'zgartira oladigan rollar
MACHINE_EDIT_ROLES = {UserRole.ADMIN, UserRole.ENGINEER, UserRole.MANAGER}


def _require_machine_editor(user) -> None:
    if user.role not in MACHINE_EDIT_ROLES:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Texnika ma'lumotlarini faqat muhandis, mas'ul rahbar yoki admin o'zgartira oladi",
        )


def _machine_query(db: Session):
    """
    Mashina so'rovi: reglament va qarzlar bilan tezkor yuklanadi.
    ⚠️ Barcha aktlar YUKLANMAYDI (ular vaqt o'tishi bilan ko'payadi) — faqat
    oxirgisi _latest_acts() orqali bitta so'rovda olinadi.
    """
    return db.query(Machine).options(
        joinedload(Machine.reglament).selectinload(Reglament.sections),
        selectinload(Machine.carryovers),
    )


def _latest_acts(db: Session, machine_ids: list[int]) -> dict[int, ActOfAcceptance]:
    """Har bir mashinaning eng oxirgi dalolatnomasi (act_date, id bo'yicha) — 2 ta so'rovda."""
    if not machine_ids:
        return {}
    rows = (
        db.query(ActOfAcceptance.machine_id, ActOfAcceptance.id, ActOfAcceptance.act_date)
        .filter(ActOfAcceptance.machine_id.in_(machine_ids))
        .all()
    )
    best: dict[int, tuple] = {}
    for machine_id, act_id, act_date in rows:
        key = (act_date, act_id)
        if machine_id not in best or key > best[machine_id]:
            best[machine_id] = key
    act_ids = [k[1] for k in best.values()]
    if not act_ids:
        return {}
    acts = (
        db.query(ActOfAcceptance)
        .options(joinedload(ActOfAcceptance.shift))
        .filter(ActOfAcceptance.id.in_(act_ids))
        .all()
    )
    return {a.machine_id: a for a in acts}


def _to_outs(db: Session, machines: list[Machine]) -> list["MachineOut"]:
    latest = _latest_acts(db, [m.id for m in machines])
    return [_to_out(m, latest.get(m.id)) for m in machines]


def _one_out(db: Session, m: Machine) -> "MachineOut":
    return _to_outs(db, [m])[0]


@router.post("/sync-taksirovka", response_model=dict)
def sync_taksirovka_endpoint(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """MS SQL Taksirovka bazasidan moto-soatlarni qo'lda yangilash"""
    role = getattr(current_user.role, "value", current_user.role)
    if role not in {"admin", "engineer"}:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Huquq yo'q")

    try:
        return sync_moto_hours(db)
    except Exception:
        db.rollback()
        logger.exception("Qo'lda taksirovka sinxronlashda xatolik")
        raise HTTPException(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "Sinxronlashda xatolik. Server logini tekshiring.",
        )


def _to_out(m: Machine, latest_act: ActOfAcceptance | None = None) -> MachineOut:
    """Machine model -> MachineOut schema (latest_act — _latest_acts() dan)"""

    # Oxirgi TXK kirish va chiqish vaqtlarini aniqlash (oxirgi akt orqali)
    last_entry = None
    last_exit = None

    if latest_act:
        if latest_act:
            # Kirish vaqti: smena ochilgan vaqt yoki akt sanasi (08:00)
            if latest_act.shift and latest_act.shift.opened_at:
                last_entry = latest_act.shift.opened_at
            else:
                last_entry = dt.datetime.combine(latest_act.act_date, dt.time(8, 0))

            # Chiqish vaqti: mas'ul tasdiqlagan yoki smena yopilgan vaqt
            if latest_act.manager_approved_at:
                last_exit = latest_act.manager_approved_at
            elif latest_act.shift and latest_act.shift.closed_at:
                last_exit = latest_act.shift.closed_at

    # ✅ TXK jadvali (hisoblagich bo'yicha) — yagona manba: app/services/txk_cycle.py
    sched = schedule_for(m)
    due = due_txk(m, sched)

    # ✅ Bajarilmay qolgan (hali yopilmagan) ehtiyot qismli ishlar soni
    open_carryovers = sum(
        1 for c in m.carryovers
        if c.status in (CarryoverStatus.OPEN, CarryoverStatus.ASSIGNED)
    )

    return MachineOut(
        id=m.id,
        garage_number=m.garage_number,
        manufacturer=m.manufacturer,
        model=m.model,
        location=m.location,
        moto_hours=m.moto_hours,
        moto_hours_updated_at=m.moto_hours_updated_at,
        cycle_start_hours=m.cycle_start_hours,
        cycle_progress_hours=round((m.moto_hours or 0.0) % sched.max_hour, 1),
        reglament_cycle_hours=sched.max_hour,
        cycle_max=sched.max_hour,
        txk_schedule=[{"hour": h, "txk_type": t} for h, t in sched.type_hours()],
        last_txk_point=last_served_point(m, sched),
        due_txk_hours=due.hours,
        due_txk_type=due.txk_type,
        txk_overdue_by=due.overdue_by,
        next_txk_is_forecast=due.is_forecast,
        last_txk_hours=m.last_txk_hours,
        last_txk_date=m.last_txk_date,
        last_txk_type=m.last_txk_type,

        # ✅ Oxirgi kirish va chiqish vaqtlari
        last_txk_entry_at=last_entry,
        last_txk_exit_at=last_exit,

        next_txk_hours=m.next_txk_hours if not due.is_forecast else due.hours,
        next_txk_type=m.next_txk_type if not due.is_forecast else due.txk_type,
        status=m.status,
        reglament_id=m.reglament_id,
        group=m.group,
        machine_type=m.machine_type,
        year=m.year,
        is_active=m.is_active,
        created_at=m.created_at,
        updated_at=m.updated_at,
        display_name=m.display_name,
        is_txk_overdue=m.is_txk_overdue,
        hours_to_next_txk=m.hours_to_next_txk if not due.is_forecast else round(due.hours - (m.moto_hours or 0.0), 2),
        open_carryovers_count=open_carryovers,
    )


@router.get("", response_model=list[MachineOut])
def list_machines(
    status_filter: MachineStatus | None = Query(None, alias="status"),
    location: str | None = None,
    group: str | None = None,
    machine_type: str | None = None,
    active_only: bool = Query(True, description="Faqat faol mashinalar"),
    search: str | None = None,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Mashinalar ro'yxati (reglament, bo'limlari, aktlari va qarzlari bilan birga tezkor yuklanadi)"""

    q = _machine_query(db)

    if active_only:
        q = q.filter(Machine.is_active == True)
    if status_filter:
        q = q.filter(Machine.status == status_filter)
    if location:
        q = q.filter(Machine.location == location)
    if group:
        q = q.filter(Machine.group == group)
    if machine_type:
        q = q.filter(Machine.machine_type == machine_type)
    if search:
        like = f"%{search.lower()}%"
        q = q.filter(
            (Machine.garage_number.ilike(like))
            | (Machine.manufacturer.ilike(like))
            | (Machine.model.ilike(like))
        )

    rows = q.order_by(Machine.garage_number).all()
    return _to_outs(db, rows)


@router.get("/stats", response_model=MachineStatsOut)
def machine_stats(db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Mashinalar bo'yicha statistika (faqat faol mashinalar)"""
    base = db.query(Machine).filter(Machine.is_active == True)
    total = base.count()
    op = base.filter(Machine.status == MachineStatus.OPERATION).count()
    rep = base.filter(Machine.status == MachineStatus.REPAIR).count()
    waiting = base.filter(Machine.status == MachineStatus.WAITING_TXK).count()
    in_txk = base.filter(Machine.status == MachineStatus.IN_TXK).count()
    inact = base.filter(Machine.status == MachineStatus.INACTIVE).count()
    overdue = base.filter(
        Machine.next_txk_hours.isnot(None),
        Machine.moto_hours >= Machine.next_txk_hours,
    ).count()
    return MachineStatsOut(
        total=total, operation=op, repair=rep,
        waiting_txk=waiting, in_txk=in_txk, inactive=inact,
        txk_overdue=overdue,
    )


@router.get("/paged", response_model=PagedMachinesOut)
def list_machines_paged(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: str | None = Query(None),
    status_filter: MachineStatus | None = Query(None, alias="status"),
    active_only: bool = Query(True),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Mashinalarni sahifalab olish"""
    q = _machine_query(db)
    if active_only:
        q = q.filter(Machine.is_active == True)
    if search and search.strip():
        like = f"%{search.strip().lower()}%"
        q = q.filter(
            (Machine.garage_number.ilike(like))
            | (Machine.manufacturer.ilike(like))
            | (Machine.model.ilike(like))
        )
    if status_filter:
        q = q.filter(Machine.status == status_filter)

    total = q.count()
    pages = max(1, math.ceil(total / page_size)) if total else 1
    page = min(page, pages)

    items = q.order_by(Machine.garage_number).offset((page - 1) * page_size).limit(page_size).all()
    out_items = _to_outs(db, items)
    return Page.build(items=out_items, total=total, page=page, page_size=page_size)


@router.get("/readings/by-date", response_model=list[MotoHoursReadingOut])
def get_readings_by_date(
    reading_date: date = Query(..., alias="date"),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Tanlangan sanadagi barcha mashinalarning o'qimlari (faqat o'qish uchun)"""
    return (
        db.query(MotoHoursReading)
        .filter(MotoHoursReading.reading_date == reading_date)
        .order_by(MotoHoursReading.machine_id)
        .all()
    )


# ✅ TZ 3.16: Transport vositasining to'liq elektron TXK tarixi
@router.get("/{machine_id}/history", response_model=MachineTxkHistoryOut)
def get_machine_history(machine_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Mashinaning barcha TXK tarixi"""
    m = db.query(Machine).filter(Machine.id == machine_id).first()
    if not m:
        raise HTTPException(404, "Mashina topilmadi")

    acts = (
        db.query(ActOfAcceptance)
        .options(
            joinedload(ActOfAcceptance.items),
            joinedload(ActOfAcceptance.work_orders).joinedload(WorkOrder.worker)
        )
        .filter(ActOfAcceptance.machine_id == machine_id)
        .order_by(ActOfAcceptance.act_date.desc(), ActOfAcceptance.id.desc())
        .all()
    )

    history: list[MachineTxkHistoryItemOut] = []
    for act in acts:
        items_performed = sum(
            1 for item in act.items
            if item.result == ActItemResult.PERFORMED
        )

        workers_set = set()
        for item in act.items:
            if item.worker_name:
                workers_set.add(item.worker_name)
        workers = list(workers_set)

        approvers: list[ApproverOut] = []
        if act.master_checked_by_id:
            approvers.append(ApproverOut(
                step="master",
                user_id=act.master_checked_by_id,
                user_name=act.master_checked_by.full_name if act.master_checked_by else None,
                at=act.master_checked_at,
            ))
        if act.chief_approved_by_id:
            approvers.append(ApproverOut(
                step="chief",
                user_id=act.chief_approved_by_id,
                user_name=act.chief_approved_by.full_name if act.chief_approved_by else None,
                at=act.chief_approved_at,
            ))
        if act.tn_checked_by_id:
            approvers.append(ApproverOut(
                step="tn",
                user_id=act.tn_checked_by_id,
                user_name=act.tn_checked_by.full_name if act.tn_checked_by else None,
                at=act.tn_checked_at,
            ))
        if act.manager_approved_by_id:
            approvers.append(ApproverOut(
                step="manager",
                user_id=act.manager_approved_by_id,
                user_name=act.manager_approved_by.full_name if act.manager_approved_by else None,
                at=act.manager_approved_at,
            ))

        history.append(MachineTxkHistoryItemOut(
            act_id=act.id,
            act_number=act.act_number,
            act_date=act.act_date,
            shift_type=act.shift_type,
            txk_type=act.txk_type,
            moto_hours=act.moto_hours,
            status=act.status,
            is_final=act.is_final,
            items_performed=items_performed,
            unperformed_summary=act.unperformed_summary,
            workers=workers,
            total_norm_hours=act.total_norm_hours,
            approvers=approvers,
        ))

    return MachineTxkHistoryOut(
        machine_id=m.id,
        garage_number=m.garage_number,
        display_name=m.display_name,
        history=history,
    )


@router.get("/{machine_id}", response_model=MachineOut)
def get_machine(machine_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Bitta mashina ma'lumoti"""
    m = _machine_query(db).filter(Machine.id == machine_id).first()
    if not m:
        raise HTTPException(404, "Mashina topilmadi")
    return _one_out(db, m)
@router.post("", response_model=MachineOut, status_code=status.HTTP_201_CREATED)
def create_machine(body: MachineCreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Yangi mashina qo'shish"""
    _require_machine_editor(current_user)
    existing =db.query(Machine).filter(Machine.garage_number == body.garage_number).first()
    if existing:
        raise HTTPException(400, "Bu garaj raqami allaqachon mavjud")

    data = body.model_dump()
    data["manufacturer"] = canonical_brand(data.get("manufacturer"))
    data["model"] = canonical_model(data.get("model"))
    m = Machine(**data)
    link_machine(db, m)   # reglament marka/model bo'yicha avtomatik

    # ✅ Toshkent vaqti bilan boshlang'ich yangilanish vaqti
    if m.moto_hours and not m.moto_hours_updated_at:
        m.moto_hours_updated_at = now_tashkent()

    db.add(m)
    db.commit()
    db.refresh(m)
    return _one_out(db, m)
@router.patch("/{machine_id}", response_model=MachineOut)
def update_machine(machine_id: int, body: MachineUpdate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Mashinani tahrirlash"""
    _require_machine_editor(current_user)
    m =db.query(Machine).filter(Machine.id == machine_id).first()
    if not m:
        raise HTTPException(404, "Mashina topilmadi")

    if body.garage_number and body.garage_number != m.garage_number:
        existing = db.query(Machine).filter(
            Machine.garage_number == body.garage_number,
            Machine.id != machine_id
        ).first()
        if existing:
            raise HTTPException(400, "Bu garaj raqami boshqa mashinada mavjud")

    update_data = body.model_dump(exclude_unset=True)

    if "manufacturer" in update_data:
        update_data["manufacturer"] = canonical_brand(update_data["manufacturer"])
    if "model" in update_data:
        update_data["model"] = canonical_model(update_data["model"])
    for k, v in update_data.items():
        setattr(m, k, v)
    if "manufacturer" in update_data or "model" in update_data:
        # Reglament qo'lda tanlanmaydi: u har doim texnika marka/modeliga qarab bog'lanadi
        link_machine(db, m)

    db.commit()
    db.refresh(m)
    return _one_out(db, m)
@router.post("/{machine_id}/calibrate", response_model=MachineOut)
def calibrate_machine(
    machine_id: int,
    body: MachineCalibrate,
    dry_run: bool = Query(False, description="Faqat hisoblab ko'rsatish, saqlamaslik"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Oxirgi bajarilgan TXK ni qo'lda kiritish (moto-soati, ixtiyoriy turi/sanasi).
    TXK nuqtalari hisoblagich bo'yicha (250, 500, ...); turi reglamentdan. hours bo'sh — moslash bekor.
    dry_run=true — natija qaytariladi, bazaga yozilmaydi (oldindan ko'rish uchun).
    """
    _require_machine_editor(current_user)
    m = _machine_query(db).filter(Machine.id == machine_id).first()
    if not m:
        raise HTTPException(404, "Mashina topilmadi")

    before = (m.last_txk_type, m.last_txk_hours, m.next_txk_type, m.next_txk_hours)
    if body.hours is None:
        clear_cycle(m)
    else:
        try:
            calibrate_cycle(m, body.hours, body.txk_type or None, body.date)
        except CalibrationError as e:
            db.rollback()
            raise HTTPException(400, str(e))
    if dry_run:
        out = _one_out(db, m)
        db.rollback()
        return out
    db.commit()
    logger.info(
        "TXK sikli moslandi: #%s %s -> %s (%s)",
        m.garage_number, before,
        (m.last_txk_type, m.last_txk_hours, m.next_txk_type, m.next_txk_hours),
        getattr(current_user, "username", current_user.id),
    )
    db.refresh(m)
    return _one_out(db, m)


# ✅ Moto-soat ko'rsatkichini qo'shish (Sof Toshkent vaqti bilan)
@router.post("/{machine_id}/readings", response_model=MotoHoursReadingOut, status_code=status.HTTP_201_CREATED)
def add_moto_hours_reading(
    machine_id: int,
    body: MotoHoursReadingCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Bitta mashina uchun moto-soat o'qimi qo'shish"""
    _require_machine_editor(current_user)
    m =db.query(Machine).filter(Machine.id == machine_id).first()
    if not m:
        raise HTTPException(404, "Mashina topilmadi")

    # ✅ Toshkent sanasi va vaqti
    reading_date = body.reading_date or today_tashkent()
    now = now_tashkent()

    existing = db.query(MotoHoursReading).filter(
        MotoHoursReading.machine_id == machine_id,
        MotoHoursReading.reading_date == reading_date,
    ).first()
    if existing:
        raise HTTPException(400, f"Bu sana ({reading_date}) uchun o'qim allaqachon mavjud")

    reading = MotoHoursReading(
        machine_id=machine_id,
        reading_date=reading_date,
        hours=body.hours,
        note=body.note,
        recorded_by_id=current_user.id,
    )
    db.add(reading)
    db.flush()

    m.moto_hours = body.hours
    m.moto_hours_updated_at = now

    db.commit()
    db.refresh(reading)
    return reading


# ✅ Ko'p mashinalar uchun moto-soat o'qimlarini kiritish (Sof Toshkent vaqti bilan)
@router.post("/readings/bulk", response_model=list[MotoHoursReadingOut], status_code=status.HTTP_201_CREATED)
def add_moto_hours_bulk(
    body: MotoHoursBulkCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Ko'p mashinalar uchun moto-soat o'qimlarini qo'shish yoki tahrirlash"""
    _require_machine_editor(current_user)
    #✅ Toshkent sanasi va vaqti
    reading_date = body.reading_date or today_tashkent()
    now = now_tashkent()
    created: list[MotoHoursReading] = []

    for item in body.readings:
        m = db.query(Machine).filter(Machine.id == item.machine_id).first()
        if not m:
            raise HTTPException(404, f"Mashina topilmadi: id={item.machine_id}")

        existing = db.query(MotoHoursReading).filter(
            MotoHoursReading.machine_id == item.machine_id,
            MotoHoursReading.reading_date == reading_date,
        ).first()

        if existing:
            existing.hours = item.hours
            existing.recorded_by_id = current_user.id
            m.moto_hours = item.hours
            m.moto_hours_updated_at = now
            created.append(existing)
        else:
            reading = MotoHoursReading(
                machine_id=item.machine_id,
                reading_date=reading_date,
                hours=item.hours,
                recorded_by_id=current_user.id,
            )
            db.add(reading)
            db.flush()

            m.moto_hours = item.hours
            m.moto_hours_updated_at = now
            created.append(reading)

    db.commit()
    for r in created:
        db.refresh(r)
    return created


@router.get("/{machine_id}/readings", response_model=list[MotoHoursReadingOut])
def list_moto_hours_readings(machine_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Mashinaning barcha moto-soat o'qimlari tarixi"""
    m = db.query(Machine).filter(Machine.id == machine_id).first()
    if not m:
        raise HTTPException(404, "Mashina topilmadi")
    return (
        db.query(MotoHoursReading)
        .filter(MotoHoursReading.machine_id == machine_id)
        .order_by(MotoHoursReading.reading_date.desc())
        .all()
    )


@router.delete("/{machine_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_machine(machine_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Mashinani o'chirish (soft delete - tarix saqlanadi, TZ 3.16)"""
    if current_user.role not in {UserRole.ADMIN, UserRole.ENGINEER}:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Texnikani faqat muhandis yoki admin o'chira oladi")
    m =db.query(Machine).filter(Machine.id == machine_id).first()
    if not m:
        raise HTTPException(404, "Mashina topilmadi")

    m.is_active = False
    m.status = MachineStatus.INACTIVE
    db.commit()