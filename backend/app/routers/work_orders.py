# app/routers/work_orders.py
import re
import uuid
import datetime as dt
from datetime import datetime, date, time
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, func, or_

from app.database import get_db
from app.models import (
    WorkOrder, WorkStatus, WorkType, ShiftType,
    Machine, Worker, User, UserRole,
    ReglamentWork, ReglamentSection, Reglament,
    MaintenancePlan, PlanStatus,
    WorkOrderHistory, SafetyMeasure,
    WorkReason, ReasonCategory, ReasonKind,
    Shift, ShiftStatus, ShiftRoster,
)
from app.schemas.work_order import (
    WorkOrderGenerate, WorkOrderCreate, WorkOrderAssign, WorkOrderBulkAssign,
    WorkOrderUpdate, WorkOrderAction, WorkOrderOut, WorkOrderHistoryOut,
    WorkerCabinetOut, SafetyMeasureInfo,
    WorkOrderAutoAssignFromHistoryIn, WorkOrderAutoAssignFromHistoryOut,
    WorkOrderBatchAction, WorkOrderBriefingResolveIn, WorkOrderBriefingResolveOut, BriefingItemOut,
    ReasonEventOut, WorkOrderCardIn, WorkOrderCardOut,
)
from app.core.deps import get_current_user
from app.core.utils import now_tashkent, today_tashkent
from app.services.carryover import attach_carryovers_to_plan, reopen_carryover
from app.services.shift_link import current_open_shift, link_order_to_current_shift

router = APIRouter(prefix="/api/work-orders", tags=["work-orders"])

# Topshiriqlarni shakllantirish / qo'lda yaratish
ORDER_CREATE_ROLES = {UserRole.ADMIN, UserRole.MASTER, UserRole.ENGINEER}
# RFID kartasiz boshqa ishchi nomidan start/finish qila oladiganlar
ON_BEHALF_ROLES = {UserRole.ADMIN, UserRole.MASTER}


def _check_manual_actor(current_user: User, wo: WorkOrder) -> None:
    """
    RFID kartasiz start/finish: ishchi faqat O'ZIGA biriktirilgan ishni,
    usta va admin esa istalgan ishchi nomidan bajara oladi. Qolganlarga ruxsat yo'q.
    """
    if current_user.role == UserRole.KIOSK:
        raise HTTPException(403, "Kioskda ishni boshlash va yakunlash faqat RFID karta bilan mumkin")
    if current_user.role in ON_BEHALF_ROLES:
        return
    own_worker = getattr(current_user, "worker", None)
    if current_user.role != UserRole.WORKER or not own_worker:
        raise HTTPException(403, "Ishni boshlash/yakunlash uchun sizda huquq yo'q")
    if wo.worker_id != own_worker.id:
        raise HTTPException(403, "Bu topshiriq sizga biriktirilmagan")


def _check_rfid_actor(current_user: User, scanned_worker: Worker) -> None:
    """
    RFID karta orqali start/finish kim nomidan bajarilishi mumkin:
      * kiosk, usta, admin — karta egasi nomidan (karta fizik o'qiladi);
      * ishchi — faqat O'Z kartasi bilan (begona karta UID sini yozib, boshqa ishchi nomidan ishlay olmaydi);
      * qolgan rollar — ruxsat yo'q.
    """
    if current_user.role == UserRole.KIOSK or current_user.role in ON_BEHALF_ROLES:
        return
    own_worker = getattr(current_user, "worker", None)
    if current_user.role == UserRole.WORKER and own_worker and own_worker.id == scanned_worker.id:
        return
    raise HTTPException(403, "Bu karta bilan ishni boshlash/yakunlash uchun sizda huquq yo'q")


def _find_worker_by_card(db: Session, rfid_card: str) -> tuple[Worker | None, str]:
    """O'qilgan UID ni tozalab, shu kartali FAOL ishchini qidiradi: (ishchi yoki None, tozalangan UID)."""
    raw_card = rfid_card.split(":")[-1] if ":" in rfid_card else rfid_card
    clean_rfid = re.sub(r'[^A-Za-z0-9]', '', raw_card).upper()
    clean_rfid = re.sub(r'^(KARTAUID|CARDUID|KARTA|CARD|UID)', '', clean_rfid)
    if not clean_rfid:
        return None, clean_rfid
    stored = func.upper(func.replace(func.replace(func.replace(Worker.rfid_card, ':', ''), ' ', ''), '-', ''))
    worker = db.query(Worker).filter(
        Worker.rfid_card.isnot(None), stored == clean_rfid, Worker.is_active == True,
    ).first()
    return worker, clean_rfid


_PLAN_IN_WORKSHOP = (PlanStatus.ACCEPTED, PlanStatus.IN_PROGRESS)

# Chilangar "Bajara olmadim" deya oladigan holatlar
DECLINABLE_STATUSES = (WorkStatus.ASSIGNED, WorkStatus.IN_PROGRESS, WorkStatus.REJECTED)


def _apply_decline(wo: WorkOrder, reason: WorkReason) -> None:
    """
    Chilangar ishni bajara olmadi: ish USTAGA qaytadi — o'sha ishchida "biriktirilgan" holatida qoladi,
    reason_id da chilangar sababi turadi (jurnalda ustaga ogohlantirish). Usta qayta biriktiradi yoki
    "Bajarilmadi" qiladi; ishchi o'zi qayta boshlasa ham belgi o'chadi.
    """
    if wo.status not in DECLINABLE_STATUSES:
        raise HTTPException(400, "Faqat biriktirilgan, jarayondagi yoki qaytarilgan ishni ustaga qaytarish mumkin")
    if not wo.worker_id:
        raise HTTPException(400, "Bu topshiriq hech kimga biriktirilmagan")
    wo.status = WorkStatus.ASSIGNED
    wo.started_at = None
    wo.completed_at = None
    wo.reason_id = reason.id


def _clear_worker_decline(wo: WorkOrder) -> None:
    """Usta qayta biriktirsa yoki ish boshlansa — chilangarning "bajara olmadim" belgisi o'chadi."""
    if wo.reason is not None and wo.reason.category == ReasonCategory.WORKER:
        wo.reason_id = None
        wo.reason = None


def _plan_guard(wo: WorkOrder, action: str) -> None:
    """
    Topshiriq amali reja holatiga mosmi:
      * bekor qilingan reja — hech qanday amal yo'q;
      * boshlash/yakunlash — faqat texnika TXK uchastkasida (reja qabul qilingan) bo'lsa;
      * TXK dan chiqarilgan (yakunlangan) reja — biriktirish va qaytarish (qayta ishlash) yo'q,
        faqat bajarilganini qabul qilish (usta / TN) mumkin.
    Rejasiz (qo'lda qo'shilgan) topshiriqlar tekshirilmaydi.
    """
    plan = wo.plan
    if plan is None:
        return
    st = plan.status
    tag = f"#{wo.garage_number}"
    if st == PlanStatus.CANCELLED:
        raise HTTPException(400, f"{tag}: TXK rejasi bekor qilingan — bu topshiriq bilan ishlab bo'lmaydi")
    if action in ("start", "finish", "decline") and st not in _PLAN_IN_WORKSHOP:
        if st == PlanStatus.COMPLETED:
            raise HTTPException(400, f"{tag}: texnika TXK dan chiqarilgan — ishni boshlab/yakunlab bo'lmaydi")
        raise HTTPException(400, f"{tag}: texnika hali TXK uchastkasiga qabul qilinmagan (usta 'Qabul qilish' ni bosishi kerak)")
    if action in ("assign", "reject") and st == PlanStatus.COMPLETED:
        raise HTTPException(400, f"{tag}: texnika TXK dan chiqarilgan — ishni qayta biriktirib/qaytarib bo'lmaydi")


def _to_out(wo: WorkOrder) -> WorkOrderOut:
    """WorkOrder -> WorkOrderOut (Toshkent vaqti va Xavf guruhi bilan)"""
    machine_model = None
    if wo.machine:
        machine_model = f"{wo.machine.manufacturer} {wo.machine.model}"

    worker_name = None
    if wo.worker:
        worker_name = wo.worker.full_name

    assigned_by_name = None
    if wo.assigned_by:
        assigned_by_name = wo.assigned_by.full_name

    checked_by_master_name = None
    if wo.checked_by_master:
        checked_by_master_name = wo.checked_by_master.full_name

    checked_by_tn_name = None
    if wo.checked_by_tn:
        checked_by_tn_name = wo.checked_by_tn.full_name

    is_overdue = False
    if wo.due_at and wo.status not in [
        WorkStatus.ACCEPTED, WorkStatus.REJECTED, WorkStatus.SKIPPED
    ]:
        is_overdue = now_tashkent() > wo.due_at

    # ✅ Xavfsizlik qoidasi va hazard_group
    safety_measure_data = None
    if wo.reglament_work and wo.reglament_work.safety_measure:
        sm = wo.reglament_work.safety_measure
        safety_measure_data = SafetyMeasureInfo(
            id=sm.id,
            code=sm.code,
            title=sm.title,
            description=sm.description,
            content=sm.content,
            hazard_group=getattr(sm, "hazard_group", 2) or 2,
        )

    return WorkOrderOut(
        id=wo.id,
        order_number=wo.order_number,
        work_date=wo.work_date,
        shift_type=wo.shift_type,
        plan_id=wo.plan_id,
        shift_id=wo.shift_id,
        brigade_id=wo.brigade_id,
        machine_id=wo.machine_id,
        garage_number=wo.garage_number,
        txk_type=wo.txk_type,
        reglament_work_id=wo.reglament_work_id,
        item_number=wo.item_number,
        work_name=wo.work_name,
        work_type=wo.work_type,
        unit=wo.unit,
        norm_hours=wo.norm_hours,
        worker_id=wo.worker_id,
        worker_tabel_number=wo.worker_tabel_number,
        assigned_by_id=wo.assigned_by_id,
        assigned_at=wo.assigned_at,
        due_at=wo.due_at,
        started_at=wo.started_at,
        completed_at=wo.completed_at,
        status=wo.status,
        checked_by_master_id=wo.checked_by_master_id,
        checked_by_master_at=wo.checked_by_master_at,
        checked_by_tn_id=wo.checked_by_tn_id,
        checked_by_tn_at=wo.checked_by_tn_at,
        tn_inspection_result=wo.tn_inspection_result,
        rejection_reason=wo.rejection_reason,
        rejection_count=wo.rejection_count,
        approved_at=wo.approved_at,
        comment=wo.comment,
        act_id=wo.act_id,
        created_at=wo.created_at,
        machine_model=machine_model,
        worker_name=worker_name,
        assigned_by_name=assigned_by_name,
        checked_by_master_name=checked_by_master_name,
        checked_by_tn_name=checked_by_tn_name,
        is_overdue=is_overdue,
        safety_measure=safety_measure_data,
        carryover_id=wo.carryover_id,
        is_carryover=wo.is_carryover,
        reason_id=wo.reason_id,
        reason_name=wo.reason.name if wo.reason else None,
        reason_category=_enum_val(wo.reason.category) if wo.reason else None,
        reason_kind=_enum_val(wo.reason.kind) if wo.reason else None,
    )


def _enum_val(v):
    return getattr(v, "value", v)


def _attach_reason_events(db: Session, outs: list[WorkOrderOut]) -> None:
    """Har bir topshiriqqa uning tarixidagi sababli hodisalarni (qaytarish / bajarilmadi) qo'shadi — bitta so'rovda."""
    ids = [o.id for o in outs]
    if not ids:
        return
    by_order: dict[int, list[ReasonEventOut]] = {}
    for i in range(0, len(ids), 900):                 # SQLite parametr chegarasi
        rows = (
            db.query(WorkOrderHistory, WorkReason)
            .outerjoin(WorkReason, WorkOrderHistory.reason_id == WorkReason.id)
            .filter(
                WorkOrderHistory.order_id.in_(ids[i:i + 900]),
                or_(WorkOrderHistory.reason_id.isnot(None), WorkOrderHistory.action.in_(("reject", "skip"))),
            )
            .order_by(WorkOrderHistory.timestamp, WorkOrderHistory.id)
            .all()
        )
        for h, r in rows:
            by_order.setdefault(h.order_id, []).append(ReasonEventOut(
                action=h.action,
                category=_enum_val(r.category) if r else None,
                kind=_enum_val(r.kind) if r else None,
                reason_id=h.reason_id,
                reason_name=r.name if r else None,
                text=h.reason,
                user_name=h.user_name,
                timestamp=h.timestamp,
            ))
    for o in outs:
        o.reason_events = by_order.get(o.id, [])


def _add_history(
    db: Session,
    wo: WorkOrder,
    action: str,
    user: User | None = None,
    user_id: int | None = None,
    user_name: str | None = None,
    old_status: str | None = None,
    new_status: str | None = None,
    field_changed: str | None = None,
    old_value: str | None = None,
    new_value: str | None = None,
    reason: str | None = None,
    reason_id: int | None = None,
):
    uid = user_id if user_id is not None else (user.id if user else None)
    uname = user_name or (user.full_name if user else "Tizim")

    history = WorkOrderHistory(
        order_id=wo.id,
        action=action,
        user_id=uid,
        user_name=uname,
        old_status=old_status,
        new_status=new_status,
        field_changed=field_changed,
        old_value=old_value,
        new_value=new_value,
        reason=reason,
        reason_id=reason_id,
        timestamp=now_tashkent(),
    )
    db.add(history)


REASON_CATEGORIES_BY_ROLE = {
    UserRole.MASTER: {ReasonCategory.MASTER},
    UserRole.INSPECTOR: {ReasonCategory.TN},
    UserRole.ENGINEER: {ReasonCategory.MASTER},
    UserRole.CHIEF: {ReasonCategory.MASTER},
    UserRole.MANAGER: {ReasonCategory.MASTER},
    UserRole.ADMIN: {ReasonCategory.MASTER, ReasonCategory.TN},
}


def _resolve_reason(
    db: Session,
    user: User,
    action: str,
    reason_id: int | None,
    comment: str | None,
) -> tuple[WorkReason, str]:
    kind = ReasonKind.REJECTED if action == "reject" else ReasonKind.NOT_DONE
    reason = db.get(WorkReason, reason_id) if reason_id else None
    if not reason or not reason.is_active:
        raise HTTPException(400, "Sabab topilmadi yoki nofaol. Ro'yxatdan sabab tanlang")

    if reason.kind != kind:
        raise HTTPException(400, "Tanlangan sabab bu amal turiga mos emas")

    role = user.role
    if not isinstance(role, UserRole):
        try:
            role = UserRole(getattr(role, "value", role))
        except ValueError:
            role = None

    # "Bajara olmadim" — doimo CHILANGAR sababi (kim bosganidan qat'i nazar: ishchi o'zi, kiosk, usta uning nomidan)
    allowed = {ReasonCategory.WORKER} if action == "decline" else REASON_CATEGORIES_BY_ROLE.get(role, set())
    if reason.category not in allowed:
        raise HTTPException(403, "Bu sabab sizning rolingiz uchun mo'ljallanmagan")

    text = reason.name
    if comment and comment.strip():
        text = f"{reason.name} — {comment.strip()}"
    return reason, text


# ═══════ 1. Ro'yxat ═══════
@router.get("", response_model=list[WorkOrderOut])
def list_work_orders(
    work_date: date | None = Query(None),
    shift_type: ShiftType | None = Query(None),
    machine_id: int | None = Query(None),
    worker_id: int | None = Query(None),
    plan_id: int | None = Query(None),
    shift_id: int | None = Query(None),
    status_filter: WorkStatus | None = Query(None, alias="status"),
    current_shift_only: bool = Query(False),
    include_active: bool = Query(False),
    search: str | None = Query(None),
    date_from: date | None = Query(None, description="Shu sanadan boshlab (ro'yxatni yengillashtirish uchun)"),
    date_to: date | None = Query(None),
    with_reasons: bool = Query(False, description="Sababli hodisalar tarixini ham qo'shish (Topshiriqlar tarixi uchun)"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    q = db.query(WorkOrder).options(
        joinedload(WorkOrder.reason),
        joinedload(WorkOrder.machine),
        joinedload(WorkOrder.worker),
        joinedload(WorkOrder.assigned_by),
        joinedload(WorkOrder.checked_by_master),
        joinedload(WorkOrder.checked_by_tn),
        joinedload(WorkOrder.reglament_work).joinedload(ReglamentWork.safety_measure),
    )

    if current_user.role == UserRole.WORKER:
        q = q.filter(WorkOrder.worker_id == current_user.worker.id if current_user.worker else -1)

    if current_shift_only:
        q = q.filter(WorkOrder.act_id == None)
    date_conds = []
    if work_date:
        date_conds.append(WorkOrder.work_date == work_date)
    if shift_type:
        date_conds.append(WorkOrder.shift_type == shift_type)

    if include_active and date_conds:
        active_plans = db.query(MaintenancePlan.id).filter(
            MaintenancePlan.status.in_([PlanStatus.ACCEPTED, PlanStatus.IN_PROGRESS])
        )
        if work_date:
            active_plans = active_plans.filter(MaintenancePlan.plan_date <= work_date)
        active_plan_ids = [pid for (pid,) in active_plans.all()]
        q = q.filter(or_(and_(*date_conds), WorkOrder.plan_id.in_(active_plan_ids)))
    else:
        for cond in date_conds:
            q = q.filter(cond)

    if date_from:
        q = q.filter(WorkOrder.work_date >= date_from)
    if date_to:
        q = q.filter(WorkOrder.work_date <= date_to)
    if machine_id:
        q = q.filter(WorkOrder.machine_id == machine_id)
    if worker_id:
        q = q.filter(WorkOrder.worker_id == worker_id)
    if plan_id:
        q = q.filter(WorkOrder.plan_id == plan_id)
    if shift_id:
        q = q.filter(WorkOrder.shift_id == shift_id)
    if status_filter:
        q = q.filter(WorkOrder.status == status_filter)
    if search and search.strip():
        like = f"%{search.strip().lower()}%"
        q = q.filter(
            (WorkOrder.garage_number.ilike(like))
            | (WorkOrder.work_name.ilike(like))
            | (WorkOrder.order_number.ilike(like))
        )

    rows = q.order_by(WorkOrder.work_date.desc(), WorkOrder.id.desc()).all()
    outs = [_to_out(w) for w in rows]
    if with_reasons:
        _attach_reason_events(db, outs)
    return outs


# ═══════ 1.5 Kiosk: kartani tekkizgan ishchini aniqlash ("faqat mening ishlarim") ═══════
@router.post("/identify-card", response_model=WorkOrderCardOut)
def identify_card(
    body: WorkOrderCardIn,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Hech narsani o'zgartirmaydi: faqat karta egasini qaytaradi (kiosk ro'yxatni shu ishchi bo'yicha filtrlaydi)."""
    worker, clean_rfid = _find_worker_by_card(db, body.rfid_card)
    if not worker:
        raise HTTPException(404, f"Noma'lum RFID karta [{clean_rfid}]! Hech bir faol ishchiga biriktirilmagan.")
    _check_rfid_actor(current_user, worker)
    return WorkOrderCardOut(worker_id=worker.id, full_name=worker.full_name, tabel_number=worker.tabel_number)


# ═══════ 2. TZ 2.2: Reglamentdan shakllantirish ═══════
@router.post("/generate", response_model=list[WorkOrderOut], status_code=status.HTTP_201_CREATED)
def generate_work_orders(
    body: WorkOrderGenerate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role not in ORDER_CREATE_ROLES:
        raise HTTPException(403, "Topshiriqlarni faqat usta, muhandis yoki admin shakllantira oladi")

    plan = db.query(MaintenancePlan).options(
        joinedload(MaintenancePlan.machine)
    ).filter(MaintenancePlan.id == body.plan_id).first()
    if not plan:
        raise HTTPException(404, "Reja topilmadi")

    if plan.status not in [PlanStatus.ACCEPTED, PlanStatus.IN_PROGRESS, PlanStatus.COMPLETED]:
        raise HTTPException(400, "Reja hali qabul qilinmagan")

    machine = plan.machine
    if not machine or not machine.reglament_id:
        raise HTTPException(400, "Mashinaga reglament biriktirilmagan")

    sections = db.query(ReglamentSection).filter(
        ReglamentSection.reglament_id == machine.reglament_id,
        ReglamentSection.txk_type == plan.txk_type,
    ).all()

    if not sections:
        raise HTTPException(400, f"{plan.txk_type} uchun reglament bo'limlari topilmadi")

    created: list[WorkOrder] = []
    now = now_tashkent()

    for section in sections:
        works = db.query(ReglamentWork).filter(
            ReglamentWork.section_id == section.id,
            ReglamentWork.is_active == True,
        ).order_by(ReglamentWork.sort_order).all()

        for rw in works:
            if body.item_numbers and rw.item_number not in body.item_numbers:
                continue

            existing = db.query(WorkOrder).filter(
                WorkOrder.plan_id == plan.id,
                WorkOrder.reglament_work_id == rw.id,
            ).first()
            if existing:
                continue

            order_num = f"WO-{plan.plan_date.strftime('%Y%m%d')}-{plan.id}-{section.hour}-{rw.item_number}"

            wo = WorkOrder(
                order_number=order_num,
                work_date=plan.plan_date,
                shift_type=plan.shift_type,
                plan_id=plan.id,
                machine_id=machine.id,
                garage_number=machine.garage_number,
                txk_type=section.txk_type or plan.txk_type,
                reglament_work_id=rw.id,
                item_number=rw.item_number,
                work_name=rw.name,
                work_type=rw.work_type,
                unit=rw.unit,
                norm_hours=rw.norm_hours,
                status=WorkStatus.PENDING,
                assigned_by_id=current_user.id,
                assigned_at=now,
            )
            db.add(wo)
            db.flush()

            _add_history(
                db=db,
                wo=wo,
                action="created",
                user=current_user,
                new_status=WorkStatus.PENDING.value,
                reason="Reglamentdan shakllantirildi",
            )
            created.append(wo)

    created.extend(attach_carryovers_to_plan(db, plan, machine, current_user, now))

    db.commit()
    for w in created:
        db.refresh(w)

    return [_to_out(w) for w in created]


# ═══════ 3. Qo'lda yaratish ═══════
@router.post("", response_model=WorkOrderOut, status_code=status.HTTP_201_CREATED)
def create_work_order(
    body: WorkOrderCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role not in ORDER_CREATE_ROLES:
        raise HTTPException(403, "Topshiriqni faqat usta, muhandis yoki admin yarata oladi")

    # WorkOrderCreate da plan_id majburiy: qo'shimcha ish doim biror TXK rejasiga tegishli
    plan = db.query(MaintenancePlan).options(
        joinedload(MaintenancePlan.machine)
    ).filter(MaintenancePlan.id == body.plan_id).first()
    if not plan:
        raise HTTPException(404, "Reja topilmadi")
    if plan.status in [PlanStatus.COMPLETED, PlanStatus.CANCELLED]:
        raise HTTPException(400, "Tugallangan yoki bekor qilingan rejaga topshiriq qo'shib bo'lmaydi")

    machine = plan.machine or db.get(Machine, plan.machine_id)
    if not machine:
        raise HTTPException(400, "Mashina topilmadi")

    worker = None
    if body.worker_id:
        worker = db.query(Worker).filter(
            Worker.id == body.worker_id,
            Worker.is_active == True
        ).first()
        if not worker:
            raise HTTPException(400, "Ishchi topilmadi yoki nofaol")

    item_num = body.item_number
    work_name = body.work_name
    work_type = body.work_type
    norm = body.norm_hours
    unit = "soat"

    if body.reglament_work_id:
        rw = db.query(ReglamentWork).filter(ReglamentWork.id == body.reglament_work_id).first()
        if rw:
            item_num = item_num or rw.item_number
            work_name = work_name or rw.name
            work_type = work_type or rw.work_type
            norm = norm if norm and norm > 0 else rw.norm_hours
            unit = rw.unit

    now = now_tashkent()
    order_num = f"T-{now.strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

    wo = WorkOrder(
        order_number=order_num,
        work_date=plan.plan_date,
        shift_type=plan.shift_type,
        plan_id=plan.id,
        machine_id=machine.id,
        garage_number=machine.garage_number,
        txk_type=plan.txk_type,
        reglament_work_id=body.reglament_work_id,
        item_number=item_num,
        work_name=work_name,
        work_type=work_type,
        unit=unit,
        norm_hours=norm or 0.0,
        worker_id=body.worker_id,
        worker_tabel_number=worker.tabel_number if body.worker_id and worker else None,
        status=WorkStatus.ASSIGNED if body.worker_id else WorkStatus.PENDING,
        assigned_by_id=current_user.id,
        assigned_at=now,
        due_at=body.due_at,
        comment=body.comment,
    )
    if body.worker_id:
        link_order_to_current_shift(db, wo)
    db.add(wo)
    db.flush()

    _add_history(
        db=db,
        wo=wo,
        action="created",
        user=current_user,
        new_status=wo.status.value,
        reason="Qo'lda yaratildi",
    )

    db.commit()
    db.refresh(wo)
    return _to_out(wo)


# ═══════ 4. Ishchiga biriktirish ═══════
@router.post("/{wo_id}/assign", response_model=WorkOrderOut)
def assign_work_order(
    wo_id: int,
    body: WorkOrderAssign,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
        raise HTTPException(403, "Faqat usta yoki admin biriktira oladi")

    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise HTTPException(404, "Topshiriq topilmadi")
    _plan_guard(wo, "assign")

    if wo.status not in [WorkStatus.PENDING, WorkStatus.ASSIGNED, WorkStatus.IN_PROGRESS]:
        raise HTTPException(
            400,
            f"Topshiriq holati '{wo.status.value}' bo'lgani uchun uni qayta biriktirib bo'lmaydi."
        )

    worker = db.query(Worker).filter(
        Worker.id == body.worker_id,
        Worker.is_active == True
    ).first()
    if not worker:
        raise HTTPException(400, "Ishchi topilmadi yoki nofaol")

    old_status = wo.status.value
    old_worker_id = wo.worker_id
    now = now_tashkent()

    wo.worker_id = worker.id
    wo.worker_tabel_number = worker.tabel_number
    wo.status = WorkStatus.ASSIGNED
    wo.assigned_by_id = current_user.id
    wo.assigned_at = now
    wo.due_at = body.due_at

    wo.started_at = None
    wo.completed_at = None
    _clear_worker_decline(wo)
    link_order_to_current_shift(db, wo)

    reason_text = f"Ishchi almashtirildi: {worker.full_name}" if old_worker_id else "Yangi ishchi biriktirildi"
    action_name = "reassigned" if old_worker_id else "assigned"

    _add_history(
        db=db,
        wo=wo,
        action=action_name,
        user=current_user,
        old_status=old_status,
        new_status=WorkStatus.ASSIGNED.value,
        field_changed="worker_id",
        old_value=str(old_worker_id) if old_worker_id else None,
        new_value=str(worker.id),
        reason=reason_text,
    )

    db.commit()
    db.refresh(wo)
    return _to_out(wo)


# ═══════ 5. Bulk biriktirish (Bir nechta ishni birdan biriktirish) ═══════
@router.post("/bulk-assign", response_model=list[WorkOrderOut])
def bulk_assign(
    body: WorkOrderBulkAssign,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
        raise HTTPException(403, "Faqat usta yoki admin biriktira oladi")

    worker = db.query(Worker).filter(
        Worker.id == body.worker_id,
        Worker.is_active == True
    ).first()
    if not worker:
        raise HTTPException(400, "Ishchi topilmadi yoki nofaol")

    updated: list[WorkOrder] = []
    now = now_tashkent()

    for wo_id in body.order_ids:
        wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
        if not wo or wo.status not in [WorkStatus.PENDING, WorkStatus.ASSIGNED, WorkStatus.IN_PROGRESS]:
            continue
        _plan_guard(wo, "assign")

        old_status = wo.status.value
        old_worker_id = wo.worker_id

        wo.worker_id = worker.id
        wo.worker_tabel_number = worker.tabel_number
        wo.status = WorkStatus.ASSIGNED
        wo.assigned_by_id = current_user.id
        wo.assigned_at = now
        wo.due_at = body.due_at

        wo.started_at = None
        wo.completed_at = None
        _clear_worker_decline(wo)
        link_order_to_current_shift(db, wo)

        _add_history(
            db=db,
            wo=wo,
            action="reassigned" if old_worker_id else "assigned",
            user=current_user,
            old_status=old_status,
            new_status=WorkStatus.ASSIGNED.value,
            field_changed="worker_id",
            old_value=str(old_worker_id) if old_worker_id else None,
            new_value=str(worker.id),
            reason=f"Guruhlab biriktirildi: {worker.full_name}",
        )
        updated.append(wo)

    db.commit()
    for w in updated:
        db.refresh(w)
    return [_to_out(w) for w in updated]


# ═══════ 🌟 5.1. AQLIY AVTO-BIRIKTIRISH (OLDINGI TXK TAQSIMOTIDAN) ═══════
@router.post("/auto-assign-from-history", response_model=WorkOrderAutoAssignFromHistoryOut)
def auto_assign_from_history(
    body: WorkOrderAutoAssignFromHistoryIn,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
        raise HTTPException(403, "Faqat usta yoki admin avto-biriktira oladi")

    # ✅ Mashinasi (machine) bilan birga yuklaymiz
    plan = db.query(MaintenancePlan).options(
        joinedload(MaintenancePlan.machine)
    ).filter(MaintenancePlan.id == body.plan_id).first()

    if not plan:
        raise HTTPException(404, "Reja topilmadi")

    # ✅ Garaj raqamini xavfsiz olamiz:
    garage_number = plan.machine.garage_number if plan.machine else str(plan.machine_id)

    # 1. Joriy smena ro'yxatini (ShiftRoster) aniqlaymiz
    shift = (
        db.query(Shift)
        .options(
            joinedload(Shift.roster).joinedload(ShiftRoster.worker),
            joinedload(Shift.roster).joinedload(ShiftRoster.replacement_worker),
        )
        .filter(
            Shift.shift_date == plan.plan_date,
            Shift.shift_type == plan.shift_type,
            Shift.status == ShiftStatus.OPEN,
        )
        .first()
    )

    if not shift:
        shift = (
            db.query(Shift)
            .options(
                joinedload(Shift.roster).joinedload(ShiftRoster.worker),
                joinedload(Shift.roster).joinedload(ShiftRoster.replacement_worker),
            )
            .filter(Shift.id == (current_open_shift(db).id if current_open_shift(db) else -1))
            .first()
        )

    if not shift:
        raise HTTPException(
            400,
            "Faol (ochiq) smena topilmadi! Avval 'Smena' bo'limida smenani oching."
        )

    present_workers: dict[int, Worker] = {}
    substitutions: dict[int, Worker] = {}

    for r in shift.roster:
        if r.is_present and r.worker:
            present_workers[r.worker_id] = r.worker
        elif not r.is_present and r.replacement_worker_id and r.replacement_worker:
            substitutions[r.worker_id] = r.replacement_worker

    # 2. Ushbu texnikaning oldingi topshiriqlarini qidiramiz
    past_orders = (
        db.query(WorkOrder)
        .filter(
            WorkOrder.machine_id == plan.machine_id,
            WorkOrder.plan_id != plan.id,
            WorkOrder.worker_id.isnot(None),
        )
        .order_by(WorkOrder.work_date.desc(), WorkOrder.id.desc())
        .all()
    )

    if not past_orders:
        raise HTTPException(
            400,
            f"#{garage_number} texnikasi bo'yicha oldingi TXK tarixi topilmadi. Ishlarni qo'lda biriktiring."
        )

    # 3. Har bir ish uchun eng OXIRGI ijrochini topamiz (past_orders yangidan eskiga tartiblangan)
    by_reglament_work: dict[int, int] = {}
    by_name: dict[tuple[str | None, str], int] = {}
    for po in past_orders:
        if po.reglament_work_id:
            by_reglament_work.setdefault(po.reglament_work_id, po.worker_id)
        by_name.setdefault((po.item_number, po.work_name), po.worker_id)

    # 4. Joriy rejadagi hali biriktirilmagan ishlar
    pending_orders = (
        db.query(WorkOrder)
        .filter(
            WorkOrder.plan_id == plan.id,
            WorkOrder.status == WorkStatus.PENDING,
            WorkOrder.worker_id.is_(None),
        )
        .order_by(WorkOrder.id)
        .all()
    )
    if not pending_orders:
        raise HTTPException(400, "Bu rejada biriktirilmagan (PENDING) ishlar qolmagan")

    now = now_tashkent()
    assigned_count = substituted_count = unassigned_count = 0

    for wo in pending_orders:
        prev_worker_id = None
        if wo.reglament_work_id:
            prev_worker_id = by_reglament_work.get(wo.reglament_work_id)
        if prev_worker_id is None:
            prev_worker_id = by_name.get((wo.item_number, wo.work_name))

        target: Worker | None = None
        is_substitute = False
        if prev_worker_id in present_workers:
            target = present_workers[prev_worker_id]
        elif prev_worker_id in substitutions:
            target = substitutions[prev_worker_id]
            is_substitute = True

        if not target or not target.is_active:
            unassigned_count += 1
            continue

        wo.worker_id = target.id
        wo.worker_tabel_number = target.tabel_number
        wo.status = WorkStatus.ASSIGNED
        wo.assigned_by_id = current_user.id
        wo.assigned_at = now
        wo.shift_id = shift.id
        wo.brigade_id = shift.brigade_id

        _add_history(
            db=db,
            wo=wo,
            action="assigned",
            user=current_user,
            old_status=WorkStatus.PENDING.value,
            new_status=WorkStatus.ASSIGNED.value,
            field_changed="worker_id",
            new_value=str(target.id),
            reason=(
                f"Avto-taqsimlash (o'rinbosar): {target.full_name}" if is_substitute
                else f"Avto-taqsimlash (oldingi TXK bo'yicha): {target.full_name}"
            ),
        )
        if is_substitute:
            substituted_count += 1
        else:
            assigned_count += 1

    db.commit()

    total = assigned_count + substituted_count
    message = (
        f"#{garage_number}: {total} ta ish biriktirildi"
        + (f" (shundan {substituted_count} tasi o'rinbosarga)" if substituted_count else "")
        + (f", {unassigned_count} tasi uchun smenada mos ishchi topilmadi — ularni qo'lda biriktiring" if unassigned_count else "")
        + "."
    )
    return WorkOrderAutoAssignFromHistoryOut(
        assigned_count=assigned_count,
        substituted_count=substituted_count,
        unassigned_count=unassigned_count,
        message=message,
    )


# ═══════ 6. Holat amallari (START / FINISH - RFID tekshiruvi va Toshkent vaqti) ═══════
@router.post("/{wo_id}/action", response_model=WorkOrderOut)
def work_order_action(
    wo_id: int,
    body: WorkOrderAction,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    wo = db.query(WorkOrder).options(
        joinedload(WorkOrder.machine),
        joinedload(WorkOrder.worker),
        joinedload(WorkOrder.reglament_work).joinedload(ReglamentWork.safety_measure),
    ).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise HTTPException(404, "Topshiriq topilmadi")

    old_status = wo.status.value
    now = now_tashkent()
    action_name = body.action
    new_status = None
    action_reason = body.comment
    reason_obj: WorkReason | None = None

    actor_id = current_user.id
    actor_name = current_user.full_name

    scanned_worker = None
    if body.action in ["start", "finish", "decline"]:
        if body.rfid_card and body.rfid_card.strip():
            raw_card = body.rfid_card.split(":")[-1] if ":" in body.rfid_card else body.rfid_card
            clean_rfid = re.sub(r'[^A-Za-z0-9]', '', raw_card).upper()
            clean_rfid = re.sub(r'^(KARTAUID|CARDUID|KARTA|CARD|UID)', '', clean_rfid)

            scanned_worker = db.query(Worker).filter(
                Worker.rfid_card.isnot(None),
                func.upper(
                    func.replace(
                        func.replace(
                            func.replace(Worker.rfid_card, ':', ''),
                            ' ', ''
                        ),
                        '-', ''
                    )
                ) == clean_rfid,
                Worker.is_active == True,
            ).first()

            if not scanned_worker:
                raise HTTPException(
                    status_code=404,
                    detail=f"Noma'lum RFID karta [{clean_rfid}]! Ushbu karta hech qaysi faol ishchiga biriktirilmagan."
                )
            _check_rfid_actor(current_user, scanned_worker)

            if not wo.worker_id:
                raise HTTPException(
                    status_code=400,
                    detail="Bu topshiriqqa hali usta tomonidan chilangar tayinlanmagan!"
                )

            if wo.worker_id != scanned_worker.id:
                assigned_name = wo.worker.full_name if wo.worker else "boshqa ishchi"
                raise HTTPException(
                    status_code=403,
                    detail=f"Karta mos kelmadi! Bu ish [{assigned_name}]ga biriktirilgan. Sizning kartangiz: [{scanned_worker.full_name}]."
                )

            actor_name = scanned_worker.full_name
            actor_id = scanned_worker.user_id or current_user.id
            action_reason = f"RFID karta orqali tasdiqlandi ({scanned_worker.full_name}, UID: {clean_rfid})"
        else:
            _check_manual_actor(current_user, wo)

    # Reja holati — karta/ruxsat tekshiruvidan KEYIN (begona foydalanuvchi avval 403 oladi)
    if body.action in ("master_accept", "reject") and current_user.role not in [UserRole.MASTER, UserRole.INSPECTOR, UserRole.ADMIN]:
        raise HTTPException(403, "Sizda bu amal uchun huquq yo'q")
    _plan_guard(wo, body.action)

    # 1. START
    if body.action == "start":
        if wo.status not in [WorkStatus.ASSIGNED, WorkStatus.REJECTED]:
            raise HTTPException(400, "Faqat biriktirilgan yoki qaytarilgan topshiriqni boshlash mumkin")
        if not wo.worker_id:
            raise HTTPException(400, "Bu topshiriqqa hali chilangar tayinlanmagan!")

        # Ishni har doim biriktirilgan ishchi bajaradi (usta uning nomidan bossa ham)
        target_worker_id = scanned_worker.id if scanned_worker else wo.worker_id

        # 🛑 Xodimda FAQAT BOSHQACHA texnikada bajarilayotgan ish bo'lsa to'xtatamiz (Bitta texnikada birdaniga bir nechta ishni bajarishga ruxsat beriladi):
        active_task = db.query(WorkOrder).filter(
            WorkOrder.worker_id == target_worker_id,
            WorkOrder.status == WorkStatus.IN_PROGRESS,
            WorkOrder.machine_id != wo.machine_id,
            WorkOrder.id != wo.id
        ).first()

        if active_task:
            raise HTTPException(
                status_code=400,
                detail=f"Diqqat! Sizda boshqa #{active_task.garage_number} texnikada bajarilayotgan topshiriq bor ('{active_task.work_name}'). Avval uni yakunlang!"
            )

        wo.status = WorkStatus.IN_PROGRESS
        wo.started_at = now
        _clear_worker_decline(wo)
        link_order_to_current_shift(db, wo)   # ish qaysi smenada bajarilsa, o'shanga tegishli
        new_status = WorkStatus.IN_PROGRESS.value

    # 2. FINISH
    elif body.action == "finish":
        if wo.status != WorkStatus.IN_PROGRESS:
            raise HTTPException(400, "Topshiriq jarayonda emas (avval 'Boshlash' tugmasi bosilishi kerak)")

        wo.status = WorkStatus.DONE_BY_WORKER
        wo.completed_at = now
        new_status = WorkStatus.DONE_BY_WORKER.value

    # 3. MASTER_ACCEPT
    elif body.action == "master_accept":
        if wo.status != WorkStatus.DONE_BY_WORKER:
            raise HTTPException(400, "Faqat ishchi tugatgan topshiriqni usta qabul qilishi mumkin")
        if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
            raise HTTPException(403, "Faqat usta yoki admin qabul qilishi mumkin")

        wo.status = WorkStatus.CHECKED_BY_MASTER
        wo.checked_by_master_id = current_user.id
        wo.checked_by_master_at = now
        new_status = WorkStatus.CHECKED_BY_MASTER.value

    # 4. TN_ACCEPT
    elif body.action == "tn_accept":
        if wo.status != WorkStatus.CHECKED_BY_MASTER:
            raise HTTPException(400, "Faqat usta qabul qilgan topshiriqni TN qabul qilishi mumkin")
        if current_user.role not in [UserRole.INSPECTOR, UserRole.ADMIN]:
            raise HTTPException(403, "Faqat texnik nazorat yoki admin qabul qilishi mumkin")

        wo.status = WorkStatus.ACCEPTED
        wo.checked_by_tn_id = current_user.id
        wo.checked_by_tn_at = now
        wo.approved_at = now
        if body.tn_inspection_result:
            wo.tn_inspection_result = body.tn_inspection_result
        new_status = WorkStatus.ACCEPTED.value

    # 5. REJECT
    elif body.action == "reject":
        if wo.status not in [WorkStatus.DONE_BY_WORKER, WorkStatus.CHECKED_BY_MASTER]:
            raise HTTPException(400, "Bu bosqichdan qaytarib bo'lmaydi")
        if current_user.role not in [UserRole.MASTER, UserRole.INSPECTOR, UserRole.ADMIN]:
            raise HTTPException(403, "Sizda qaytarish huquqi yo'q")

        reason_obj, action_reason = _resolve_reason(
            db, current_user, "reject", body.reason_id, body.comment
        )

        wo.status = WorkStatus.REJECTED
        wo.reason_id = reason_obj.id
        wo.rejection_reason = action_reason
        wo.rejection_count += 1
        new_status = WorkStatus.REJECTED.value

    # 6. SKIP
    elif body.action == "skip":
        if wo.status in [WorkStatus.ACCEPTED, WorkStatus.SKIPPED, WorkStatus.REJECTED]:
            raise HTTPException(400, "Bu topshiriqni o'tkazib bo'lmaydi")
        if current_user.role not in [UserRole.MASTER, UserRole.ADMIN, UserRole.ENGINEER]:
            raise HTTPException(403, "Faqat usta yoki muhandis o'tkazishi mumkin")

        reason_obj, action_reason = _resolve_reason(
            db, current_user, "skip", body.reason_id, body.comment
        )

        wo.status = WorkStatus.SKIPPED
        wo.reason_id = reason_obj.id
        wo.rejection_reason = action_reason
        new_status = WorkStatus.SKIPPED.value

    # 7. DECLINE — chilangar bajara olmadi, ustaga qaytaradi
    elif body.action == "decline":
        reason_obj, action_reason = _resolve_reason(
            db, current_user, "decline", body.reason_id, body.comment
        )
        _apply_decline(wo, reason_obj)
        new_status = WorkStatus.ASSIGNED.value

    else:
        raise HTTPException(400, "Noto'g'ri amal")

    _add_history(
        db=db,
        wo=wo,
        action=action_name,
        user_id=actor_id,
        user_name=actor_name,
        old_status=old_status,
        new_status=new_status,
        reason=action_reason,
        reason_id=reason_obj.id if reason_obj else None,
    )

    db.commit()
    db.refresh(wo)
    return _to_out(wo)


# ═══════ 7. Tahrirlash ═══════
@router.patch("/{wo_id}", response_model=WorkOrderOut)
def update_work_order(
    wo_id: int,
    body: WorkOrderUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
        raise HTTPException(403, "Topshiriqni faqat usta yoki admin tahrirlay oladi")

    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise HTTPException(404, "Topshiriq topilmadi")

    if wo.status not in [WorkStatus.PENDING, WorkStatus.ASSIGNED]:
        raise HTTPException(400, "Bu holatda topshiriqni tahrirlab bo'lmaydi")

    update_data = body.model_dump(exclude_unset=True)
    for field, new_value in update_data.items():
        old_value = getattr(wo, field)
        if old_value == new_value:
            continue
        # Har bir tahrir tarixga yoziladi (TZ 3.4.1-18)
        _add_history(
            db=db,
            wo=wo,
            action="edited",
            user=current_user,
            field_changed=field,
            old_value=str(old_value) if old_value is not None else None,
            new_value=str(new_value) if new_value is not None else None,
        )
        setattr(wo, field, new_value)

    db.commit()
    db.refresh(wo)
    return _to_out(wo)


# ═══════ 8. Tarix ═══════
@router.get("/{wo_id}/history", response_model=list[WorkOrderHistoryOut])
def work_order_history(
    wo_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise HTTPException(404, "Topshiriq topilmadi")

    return (
        db.query(WorkOrderHistory)
        .filter(WorkOrderHistory.order_id == wo_id)
        .order_by(WorkOrderHistory.timestamp.desc())
        .all()
    )


# ═══════ 9. Ishchi kabineti ═══════
@router.get("/my/cabinet", response_model=WorkerCabinetOut)
def worker_cabinet(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role != UserRole.WORKER or not getattr(current_user, "worker", None):
        raise HTTPException(403, "Bu endpoint faqat ishchilar uchun")

    worker_id = current_user.worker.id

    base_q = db.query(WorkOrder).options(
        joinedload(WorkOrder.machine),
        joinedload(WorkOrder.worker),
        joinedload(WorkOrder.reglament_work).joinedload(ReglamentWork.safety_measure),
    ).filter(WorkOrder.worker_id == worker_id)

    new_orders = [_to_out(w) for w in base_q.filter(WorkOrder.status == WorkStatus.ASSIGNED).all()]
    in_progress = [_to_out(w) for w in base_q.filter(WorkOrder.status == WorkStatus.IN_PROGRESS).all()]
    completed = [_to_out(w) for w in base_q.filter(
        WorkOrder.status.in_([
            WorkStatus.DONE_BY_WORKER,
            WorkStatus.CHECKED_BY_MASTER,
            WorkStatus.ACCEPTED,
        ])
    ).all()]
    rejected = [_to_out(w) for w in base_q.filter(
        WorkOrder.status.in_([WorkStatus.REJECTED, WorkStatus.SKIPPED])
    ).all()]

    return WorkerCabinetOut(
        new_orders=new_orders,
        in_progress=in_progress,
        completed=completed,
        rejected=rejected,
    )


# ═══════ 10. O'chirish ═══════
@router.delete("/{wo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_work_order(
    wo_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
        raise HTTPException(403, "Faqat usta yoki admin o'chira oladi")

    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise HTTPException(404, "Topshiriq topilmadi")

    if wo.act_id:
        raise HTTPException(400, "Dalolatnomaga bog'langan topshiriqni o'chirib bo'lmaydi")

    if wo.status not in [WorkStatus.PENDING]:
        raise HTTPException(400, "Faqat PENDING holatdagi topshiriqni o'chirish mumkin")

    if wo.carryover:
        reopen_carryover(wo.carryover)

    db.delete(wo)
    db.commit()



# ═══════ 11. MEHNAT MUHOFAZASI: 1, 2, 3-GURUH AQLLI HISOBI ═══════
@router.post("/resolve-briefing", response_model=WorkOrderBriefingResolveOut)
def resolve_briefing_for_orders(
    body: WorkOrderBriefingResolveIn,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """
    Mehnat muhofazasi yo'riqnomalarini hisoblash:
    - 1-guruh (Oddiy): Agar ishchi shu smenada 1-guruh yo'riqnomasini ko'rgan bo'lsa, chiqmaydi.
    - 2-guruh (O'rtacha): Har bir qoida smenada 1 marta ko'rsatiladi. Oldin ko'rilmagan bo'lsa, 1 marta chiqadi.
    - 3-guruh (Xavfli): HAR SAFAR va har bir ish uchun majburiy ko'rsatiladi!
    Tartib: 3 -> 2 -> 1
    """
    orders = db.query(WorkOrder).options(
        joinedload(WorkOrder.reglament_work).joinedload(ReglamentWork.safety_measure)
    ).filter(WorkOrder.id.in_(body.order_ids)).all()

    if not orders:
        return WorkOrderBriefingResolveOut(items=[], already_briefed_count=0)

    # Birinchi ishchining ID si va smenasi
    sample_order = orders[0]
    worker_id = sample_order.worker_id

    # Smena davomida ushbu ishchi allaqachon ko'rgan qoidalar
    seen_group_1 = False
    seen_group_2_measure_ids = set()

    if worker_id:
        # TXK bir necha smenaga cho'zilsa, topshiriq sanasi eski bo'lib qoladi — "shu smenada ko'rgan"
        # HOZIRGI ochiq smena bo'yicha aniqlanadi (aks holda kechagi yo'riqnoma bugun o'tkazib yuborilardi).
        shift = current_open_shift(db)
        if shift:
            same_shift = (WorkOrder.shift_id == shift.id,)
        else:
            same_shift = (
                WorkOrder.work_date == sample_order.work_date,
                WorkOrder.shift_type == sample_order.shift_type,
                WorkOrder.started_at >= now_tashkent() - dt.timedelta(hours=12),
            )
        started_orders = db.query(WorkOrder).options(
            joinedload(WorkOrder.reglament_work).joinedload(ReglamentWork.safety_measure)
        ).filter(
            WorkOrder.worker_id == worker_id,
            *same_shift,
            WorkOrder.status.in_([
                WorkStatus.IN_PROGRESS,
                WorkStatus.DONE_BY_WORKER,
                WorkStatus.CHECKED_BY_MASTER,
                WorkStatus.ACCEPTED,
            ]),
        ).all()

        for so in started_orders:
            if so.reglament_work and so.reglament_work.safety_measure:
                sm = so.reglament_work.safety_measure
                hg = getattr(sm, "hazard_group", 2) or 2
                if hg == 1:
                    seen_group_1 = True
                elif hg == 2:
                    seen_group_2_measure_ids.add(sm.id)

    items_g3: list[BriefingItemOut] = []
    items_g2_map: dict[int, BriefingItemOut] = {}
    items_g1_map: dict[int, BriefingItemOut] = {}
    already_briefed = 0

    for wo in orders:
        if not wo.reglament_work or not wo.reglament_work.safety_measure:
            continue

        sm = wo.reglament_work.safety_measure
        hg = getattr(sm, "hazard_group", 2) or 2

        # 3-GURUH: HAR SAFAR va har bir ish alohida!
        if hg == 3:
            items_g3.append(BriefingItemOut(
                hazard_group=3,
                measure_id=sm.id,
                measure_code=sm.code,
                measure_title=sm.title,
                measure_description=sm.description,
                measure_content=sm.content,
                work_ids=[wo.id],
                work_names=[wo.work_name],
            ))

        # 2-GURUH: Smenada har bir turli qoida 1 marta!
        elif hg == 2:
            if sm.id in seen_group_2_measure_ids:
                already_briefed += 1
                continue
            if sm.id not in items_g2_map:
                items_g2_map[sm.id] = BriefingItemOut(
                    hazard_group=2,
                    measure_id=sm.id,
                    measure_code=sm.code,
                    measure_title=sm.title,
                    measure_description=sm.description,
                    measure_content=sm.content,
                    work_ids=[wo.id],
                    work_names=[wo.work_name],
                )
            else:
                items_g2_map[sm.id].work_ids.append(wo.id)
                items_g2_map[sm.id].work_names.append(wo.work_name)

        # 1-GURUH: Smenada barcha 1-guruh ishlari uchun atigi 1 marta!
        elif hg == 1:
            if seen_group_1:
                already_briefed += 1
                continue
            if not items_g1_map:
                items_g1_map[sm.id] = BriefingItemOut(
                    hazard_group=1,
                    measure_id=sm.id,
                    measure_code=sm.code,
                    measure_title=sm.title,
                    measure_description=sm.description,
                    measure_content=sm.content,
                    work_ids=[wo.id],
                    work_names=[wo.work_name],
                )
            else:
                first_key = next(iter(items_g1_map))
                items_g1_map[first_key].work_ids.append(wo.id)
                items_g1_map[first_key].work_names.append(wo.work_name)

    # 3 -> 2 -> 1 ketma-ketlikda birlashtirish
    final_items = items_g3 + list(items_g2_map.values()) + list(items_g1_map.values())

    return WorkOrderBriefingResolveOut(
        items=final_items,
        already_briefed_count=already_briefed,
    )


# ═══════ 12. GURUHLI BOSHLASH, YAKUNLASH VA USTA QABULI (BATCH ACTION) ═══════
@router.post("/batch-action", response_model=list[WorkOrderOut])
def work_order_batch_action(
    body: WorkOrderBatchAction,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    orders = db.query(WorkOrder).options(
        joinedload(WorkOrder.machine),
        joinedload(WorkOrder.worker),
    ).filter(WorkOrder.id.in_(body.order_ids)).all()

    if not orders:
        raise HTTPException(404, "Topshiriqlar topilmadi")

    now = now_tashkent()
    scanned_worker = None

    # 1. START, FINISH va DECLINE amallarida RFID / egalik tekshiriladi
    if body.action in ["start", "finish", "decline"]:
        if body.rfid_card and body.rfid_card.strip():
            raw_card = body.rfid_card.split(":")[-1] if ":" in body.rfid_card else body.rfid_card
            clean_rfid = re.sub(r'[^A-Za-z0-9]', '', raw_card).upper()
            clean_rfid = re.sub(r'^(KARTAUID|CARDUID|KARTA|CARD|UID)', '', clean_rfid)

            scanned_worker = db.query(Worker).filter(
                Worker.rfid_card.isnot(None),
                func.upper(
                    func.replace(
                        func.replace(
                            func.replace(Worker.rfid_card, ':', ''),
                            ' ', ''
                        ),
                        '-', ''
                    )
                ) == clean_rfid,
                Worker.is_active == True,
            ).first()

            if not scanned_worker:
                raise HTTPException(
                    status_code=404,
                    detail=f"Noma'lum RFID karta [{clean_rfid}]! Hech bir faol ishchiga biriktirilmagan."
                )
            _check_rfid_actor(current_user, scanned_worker)
        else:
            # Kartasiz: har bir topshiriq uchun egalik/rol tekshiruvi
            for wo in orders:
                _check_manual_actor(current_user, wo)

        if scanned_worker:
            target_worker_ids = {scanned_worker.id}
        else:
            target_worker_ids = {wo.worker_id for wo in orders if wo.worker_id}

        if body.action == "start" and len({wo.machine_id for wo in orders}) > 1:
            raise HTTPException(400, "Bir vaqtda faqat bitta texnikadagi ishlarni boshlash mumkin")

        # Boshqa texnikada ish bormi?
        if body.action == "start" and target_worker_ids:
            first_machine_id = orders[0].machine_id
            active_on_other_machine = db.query(WorkOrder).filter(
                WorkOrder.worker_id.in_(target_worker_ids),
                WorkOrder.status == WorkStatus.IN_PROGRESS,
                WorkOrder.machine_id != first_machine_id,
            ).first()

            if active_on_other_machine:
                raise HTTPException(
                    status_code=400,
                    detail=f"Sizda boshqa #{active_on_other_machine.garage_number} texnikada bajarilayotgan ish bor! Avval uni yakunlang."
                )

    # 2. Usta va TN uchun huquqlarni tekshirish
    if body.action == "master_accept":
        if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
            raise HTTPException(403, "Faqat usta yoki admin qabul qila oladi")

    if body.action == "tn_accept":
        if current_user.role not in [UserRole.INSPECTOR, UserRole.ADMIN]:
            raise HTTPException(403, "Faqat texnik nazorat yoki admin tasdiqlay oladi")

    # Reja holati — ruxsatlardan KEYIN tekshiriladi (begona foydalanuvchi avval 403 oladi)
    for wo in orders:
        _plan_guard(wo, body.action)

    actor_name = scanned_worker.full_name if scanned_worker else current_user.full_name
    actor_id = scanned_worker.user_id if scanned_worker else current_user.id
    updated_orders: list[WorkOrder] = []

    decline_reason: WorkReason | None = None
    decline_text: str | None = None
    if body.action == "decline":
        decline_reason, decline_text = _resolve_reason(db, current_user, "decline", body.reason_id, body.comment)

    # 3. Agar FINISH bo'lsa — Haqiqiy vaqtni normalar bo'yicha proporsional taqsimlaymiz
    finishable_orders = [wo for wo in orders if wo.status == WorkStatus.IN_PROGRESS]
    time_allocations: dict[int, tuple[dt.datetime, dt.datetime]] = {}

    if body.action == "finish" and finishable_orders:
        # Boshlangan eng dastlabki vaqt
        valid_starts = [wo.started_at for wo in finishable_orders if wo.started_at]
        batch_start = min(valid_starts) if valid_starts else (now - dt.timedelta(minutes=1))
        total_seconds = max(1.0, (now - batch_start).total_seconds())

        total_norm = sum((wo.norm_hours or 0.0) for wo in finishable_orders)
        current_pointer = batch_start

        for idx, wo in enumerate(finishable_orders):
            if total_norm > 0:
                fraction = (wo.norm_hours or 0.0) / total_norm
            else:
                fraction = 1.0 / len(finishable_orders)

            task_duration_seconds = total_seconds * fraction

            start_t = current_pointer
            # Oxirgi ishning tugash vaqtini aniq `now` ga tenglaymiz (soniya yo'qotilmasligi uchun)
            if idx == len(finishable_orders) - 1:
                end_t = now
            else:
                end_t = current_pointer + dt.timedelta(seconds=task_duration_seconds)

            time_allocations[wo.id] = (start_t, end_t)
            current_pointer = end_t

    # 4. Har bir ishni yangilash
    for wo in orders:
        old_status = wo.status.value
        new_status = None
        reason_text = None

        # A) START
        if body.action == "start":
            if not wo.worker_id:
                continue
            if scanned_worker and wo.worker_id != scanned_worker.id:
                assigned_name = wo.worker.full_name if wo.worker else f"ID: {wo.worker_id}"
                raise HTTPException(
                    status_code=403,
                    detail=f"Karta mos kelmadi! '{wo.work_name}' ishi [{assigned_name}]ga biriktirilgan."
                )
            if wo.status not in [WorkStatus.ASSIGNED, WorkStatus.REJECTED]:
                continue
            wo.status = WorkStatus.IN_PROGRESS
            wo.started_at = now
            _clear_worker_decline(wo)
            link_order_to_current_shift(db, wo)
            new_status = WorkStatus.IN_PROGRESS.value
            reason_text = f"Guruhli boshlandi (RFID: {actor_name})"

        # B) FINISH (Proporsional taqsimlangan vaqtlar bilan)
        elif body.action == "finish":
            if scanned_worker and wo.worker_id != scanned_worker.id:
                assigned_name = wo.worker.full_name if wo.worker else f"ID: {wo.worker_id}"
                raise HTTPException(
                    status_code=403,
                    detail=f"Karta mos kelmadi! '{wo.work_name}' ishi [{assigned_name}]ga biriktirilgan."
                )
            if wo.status != WorkStatus.IN_PROGRESS:
                continue

            if wo.id in time_allocations:
                task_start, task_end = time_allocations[wo.id]
                wo.started_at = task_start
                wo.completed_at = task_end
            else:
                wo.completed_at = now

            wo.status = WorkStatus.DONE_BY_WORKER
            new_status = WorkStatus.DONE_BY_WORKER.value
            reason_text = f"Guruhli yakunlandi (RFID: {actor_name})"

        # C) MASTER_ACCEPT (USTA QABULI)
        elif body.action == "master_accept":
            if wo.status != WorkStatus.DONE_BY_WORKER:
                continue
            wo.status = WorkStatus.CHECKED_BY_MASTER
            wo.checked_by_master_id = current_user.id
            wo.checked_by_master_at = now
            new_status = WorkStatus.CHECKED_BY_MASTER.value
            reason_text = "Usta tomonidan guruhlab qabul qilindi"

        # D) TN_ACCEPT (TN QABULI)
        elif body.action == "tn_accept":
            if wo.status != WorkStatus.CHECKED_BY_MASTER:
                continue
            wo.status = WorkStatus.ACCEPTED
            wo.checked_by_tn_id = current_user.id
            wo.checked_by_tn_at = now
            wo.approved_at = now
            if body.tn_inspection_result:
                wo.tn_inspection_result = body.tn_inspection_result
            new_status = WorkStatus.ACCEPTED.value
            reason_text = "Texnik nazorat tomonidan guruhlab qabul qilindi"

        # E) DECLINE (chilangar bajara olmadi — ustaga qaytaradi)
        elif body.action == "decline":
            if scanned_worker and wo.worker_id != scanned_worker.id:
                assigned_name = wo.worker.full_name if wo.worker else f"ID: {wo.worker_id}"
                raise HTTPException(
                    status_code=403,
                    detail=f"Karta mos kelmadi! '{wo.work_name}' ishi [{assigned_name}]ga biriktirilgan."
                )
            if wo.status not in DECLINABLE_STATUSES or not wo.worker_id:
                continue
            _apply_decline(wo, decline_reason)
            new_status = WorkStatus.ASSIGNED.value
            reason_text = decline_text

        if new_status:
            _add_history(
                db=db,
                wo=wo,
                action=body.action,
                user_id=actor_id,
                user_name=actor_name,
                old_status=old_status,
                new_status=new_status,
                reason=reason_text,
                reason_id=decline_reason.id if (body.action == "decline" and decline_reason) else None,
            )
            updated_orders.append(wo)

    db.commit()
    for w in updated_orders:
        db.refresh(w)

    return [_to_out(w) for w in updated_orders]