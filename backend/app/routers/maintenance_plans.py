# app/routers/maintenance_plans.py
import re
import datetime as dt
from collections import defaultdict
from datetime import datetime, date, time
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session, joinedload, selectinload

from app.database import get_db
from app.models import (
    MaintenancePlan, Machine, MachineStatus, Consumable, ConsumableModel,
    PlanStatus, ShiftType, User, UserRole,
    Reglament, ReglamentSection, ReglamentWork,
    WorkOrder, WorkOrderHistory, WorkStatus, WorkType, ActOfAcceptance,
    Shift, ShiftStatus, AppSettings,
    WorkReason, ReasonKind,
)
from app.schemas.maintenance_plan import (
    MaintenancePlanCreate, MaintenancePlanBulkCreate,
    MaintenancePlanUpdate, MaintenancePlanAction,
    MaintenancePlanOut, MaintenancePlanAcceptOut,
    MachineTxkDueOut, EngineerCabinetOut,
)
from app.schemas.consumable import ConsumableOut
from app.core.deps import get_current_user, require_head_or_admin, require_master_or_admin

# ✅ YAGONA SOF TOSHKENT VAQTI STANDARTI IMPORT QILINDI
from app.core.utils import now_tashkent, today_tashkent
from app.routers.work_orders import _add_history, _resolve_reason
from app.services.carryover import (
    attach_carryovers_to_plan, release_plan_carryovers, settle_plan_carryovers,
)
from app.services.txk_cycle import apply_txk_performed, due_txk, schedule_for
from app.services.reglament_link import find_reglament
from app.services.consumables import link_to_out
from app.core.model_key import model_key

router = APIRouter(prefix="/api/maintenance-plans", tags=["maintenance-plans"])

# Rol qoidalari
HEAD_ROLES = {UserRole.ADMIN, UserRole.ENGINEER, UserRole.MANAGER, UserRole.CHIEF}
MASTER_ROLES = {UserRole.ADMIN, UserRole.MASTER, UserRole.CHIEF, UserRole.MANAGER}
CANCEL_ROLES = HEAD_ROLES | {UserRole.MASTER}

ACTIVE_PLAN_STATUSES = (PlanStatus.ACCEPTED, PlanStatus.IN_PROGRESS)
UNFINISHED_ORDER_STATUSES = (
    WorkStatus.PENDING, WorkStatus.ASSIGNED, WorkStatus.IN_PROGRESS, WorkStatus.REJECTED,
)


def _require_roles(user: User, roles: set, message: str) -> None:
    if user.role not in roles:
        raise HTTPException(status.HTTP_403_FORBIDDEN, message)


# ═════════════════════════════════════════════════════════════════
# 🧠 CUMULATIVE MAINTENANCE: YIG'ILUVCHI TXK ISHLARINI GENERATSIYA QILISH
# ═════════════════════════════════════════════════════════════════
def _extract_hour(txk_type: str) -> int | None:
    """Masalan: 'TXK-500' -> 500 ni oladi"""
    if not txk_type:
        return None
    match = re.search(r'\d+', txk_type)
    return int(match.group()) if match else None


def _generate_regular_orders(plan: MaintenancePlan, db: Session, user: User) -> int:
    """
    Reglament bo'yicha oddiy ishlar:
    TXK-500 bo'lsa -> 250 va 500 ishlari jamlanadi;
    TXK-1000 bo'lsa -> 250, 500 va 1000 ishlari jamlanadi!
    """
    machine = plan.machine
    if not machine:
        machine = db.query(Machine).filter(Machine.id == plan.machine_id).first()

    if not machine:
        return 0

    # 1. Reglamentni topish (agar biriktirilmagan bo'lsa, marka/model bo'yicha avto-qidiradi)
    reglament = None
    if machine.reglament_id:
        reglament = db.query(Reglament).filter(
            Reglament.id == machine.reglament_id,
            Reglament.is_active == True
        ).first()

    if not reglament:
        # Marka/model yozilishi farq qilsa ham (BelAZ/БелАЗ, L-150/L150) topiladi
        reglament = find_reglament(db, machine.manufacturer, machine.model)
        if reglament:
            machine.reglament_id = reglament.id
            db.flush()

    if not reglament:
        return 0

    target_hour = _extract_hour(plan.txk_type)
    sections = db.query(ReglamentSection).filter(
        ReglamentSection.reglament_id == reglament.id
    ).all()
    if not sections:
        return 0

    is_initial = (machine.moto_hours < 1000)

    # 2. Ushbu TXK ga bo'linadigan barcha davriyliklarni yig'ish (Stacking)
    sections_to_include = []
    for s in sections:
        if target_hour and s.hour > 0:
            if target_hour % s.hour == 0:
                s_type = getattr(s.section_type, "value", str(s.section_type)).lower()
                if s_type == "initial":
                    if is_initial:
                        sections_to_include.append(s)
                else:
                    sections_to_include.append(s)
        elif s.txk_type == plan.txk_type:
            sections_to_include.append(s)

    sections_to_include.sort(key=lambda s: s.hour)

    now = now_tashkent()
    generated_count = 0

    for section in sections_to_include:
        works = db.query(ReglamentWork).filter(
            ReglamentWork.section_id == section.id,
            ReglamentWork.is_active == True
        ).order_by(ReglamentWork.sort_order).all()

        for rw in works:
            existing = db.query(WorkOrder).filter(
                WorkOrder.plan_id == plan.id,
                WorkOrder.reglament_work_id == rw.id
            ).first()
            if existing:
                continue

            sec_type_name = section.txk_type or f"TXK-{section.hour}"
            order_num = f"WO-{plan.plan_date.strftime('%Y%m%d')}-{plan.id}-{section.hour}-{rw.item_number}"

            if db.query(WorkOrder).filter(WorkOrder.order_number == order_num).first():
                order_num = f"{order_num}-{rw.id}"

            wo = WorkOrder(
                order_number=order_num,
                work_date=plan.plan_date,
                shift_type=plan.shift_type,
                plan_id=plan.id,
                machine_id=machine.id,
                garage_number=machine.garage_number,
                txk_type=sec_type_name,
                reglament_work_id=rw.id,
                item_number=rw.item_number,
                work_name=rw.name,
                work_type=rw.work_type,
                unit=rw.unit,
                norm_hours=rw.norm_hours,
                status=WorkStatus.PENDING,
                assigned_by_id=user.id if user else None,
                assigned_at=now,
            )
            db.add(wo)
            generated_count += 1

    return generated_count


def _generate_cumulative_work_orders(plan: MaintenancePlan, db: Session, user: User) -> int:
    """
    Reja uchun topshiriqlarni shakllantiradi:
      1) reglament bo'yicha oddiy ishlar,
      2) oldingi TXK larda bajarilmay qolgan ehtiyot qismli ishlar (mashina qarzlari).
    """
    generated = _generate_regular_orders(plan, db, user)

    # Sessiyada autoflush o'chirilgan: qarzlar yangi ishlarni ko'rishi uchun majburan flush
    db.flush()

    machine = plan.machine or db.get(Machine, plan.machine_id)
    if machine and user:
        generated += len(attach_carryovers_to_plan(db, plan, machine, user, now_tashkent()))

    return generated


# ═════════════════════════════════════════════════════════════════
# CHIQISH SXEMASI YORDAMCHISI (N+1 siz: hamma narsa bir necha so'rovda yuklanadi)
# ═════════════════════════════════════════════════════════════════
def _build_outs(plans: list[MaintenancePlan], db: Session) -> list[MaintenancePlanOut]:
    if not plans:
        return []

    plan_ids = [p.id for p in plans]

    user_ids = {uid for p in plans for uid in (p.engineer_id, p.master_id) if uid}
    user_names = {}
    if user_ids:
        user_names = {
            u.id: u.full_name
            for u in db.query(User).filter(User.id.in_(user_ids)).all()
        }

    order_counts = dict(
        db.query(WorkOrder.plan_id, func.count(WorkOrder.id))
        .filter(WorkOrder.plan_id.in_(plan_ids))
        .group_by(WorkOrder.plan_id)
        .all()
    )

    act_ids = dict(
        db.query(ActOfAcceptance.plan_id, ActOfAcceptance.id)
        .filter(ActOfAcceptance.plan_id.in_(plan_ids))
        .all()
    )

    dates = {p.plan_date for p in plans}
    open_shifts = (
        db.query(Shift)
        .options(joinedload(Shift.brigade))
        .filter(Shift.shift_date.in_(dates), Shift.status == ShiftStatus.OPEN)
        .all()
    )
    shift_map = {(s.shift_date, s.shift_type): s for s in open_shifts}

    result: list[MaintenancePlanOut] = []
    for p in plans:
        garage_number = None
        machine_model = None
        if p.machine:
            garage_number = p.machine.garage_number
            machine_model = f"{p.machine.manufacturer} {p.machine.model}"

        shift = shift_map.get((p.plan_date, p.shift_type))
        brigade_name = shift.brigade.name if shift and shift.brigade else None
        brigade_id = shift.brigade.id if shift and shift.brigade else None

        result.append(MaintenancePlanOut(
            id=p.id,
            plan_date=p.plan_date,
            shift_type=p.shift_type,
            machine_id=p.machine_id,
            txk_type=p.txk_type,
            moto_hours=p.moto_hours,
            status=p.status,
            engineer_id=p.engineer_id,
            confirmed_at=p.confirmed_at,
            master_id=p.master_id,
            accepted_at=p.accepted_at,
            continued_from_id=p.continued_from_id,
            notes=p.notes,
            created_at=p.created_at,
            garage_number=garage_number,
            machine_model=machine_model,
            engineer_name=user_names.get(p.engineer_id) if p.engineer_id else None,
            master_name=user_names.get(p.master_id) if p.master_id else None,
            work_orders_count=order_counts.get(p.id, 0),
            act_id=act_ids.get(p.id),
            brigade_name=brigade_name,
            brigade_id=brigade_id,
        ))
    return result


def _to_out(p: MaintenancePlan, db: Session) -> MaintenancePlanOut:
    """MaintenancePlan -> MaintenancePlanOut"""
    return _build_outs([p], db)[0]


# ═════════════════════════════════════════════════════════════════
# ENDPOINTLAR
# ═════════════════════════════════════════════════════════════════
@router.get("", response_model=list[MaintenancePlanOut])
def list_plans(
    plan_date: date | None = Query(None),
    status_filter: PlanStatus | None = Query(None, alias="status"),
    machine_id: int | None = Query(None),
    shift_type: ShiftType | None = Query(None),
    include_active: bool = Query(
        False,
        description="Tanlangan sana/smenaga qo'shimcha ravishda uchastkada turgan "
                    "(ACCEPTED/IN_PROGRESS) rejalarni ham qaytaradi (TXK bir necha smenaga cho'zilganda)",
    ),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(MaintenancePlan).options(joinedload(MaintenancePlan.machine))

    conds = []
    if plan_date:
        conds.append(MaintenancePlan.plan_date == plan_date)
    if shift_type:
        conds.append(MaintenancePlan.shift_type == shift_type)

    if include_active and conds:
        active_cond = MaintenancePlan.status.in_(ACTIVE_PLAN_STATUSES)
        if plan_date:
            active_cond = and_(active_cond, MaintenancePlan.plan_date <= plan_date)
        q = q.filter(or_(and_(*conds), active_cond))
    else:
        for c in conds:
            q = q.filter(c)

    if status_filter:
        q = q.filter(MaintenancePlan.status == status_filter)
    if machine_id:
        q = q.filter(MaintenancePlan.machine_id == machine_id)

    rows = q.order_by(
        MaintenancePlan.plan_date.desc(),
        MaintenancePlan.shift_type,
        MaintenancePlan.id.desc()
    ).all()
    return _build_outs(rows, db)


@router.get("/{plan_id}", response_model=MaintenancePlanOut)
def get_plan(plan_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    p = db.query(MaintenancePlan).options(
        joinedload(MaintenancePlan.machine)
    ).filter(MaintenancePlan.id == plan_id).first()
    if not p:
        raise HTTPException(404, "Reja topilmadi")
    return _to_out(p, db)


# ✅ YANGI REJA YARATISH (DARHOL ISHLAR BIRIKTIRILADI)
@router.post("", response_model=MaintenancePlanOut, status_code=status.HTTP_201_CREATED)
def create_plan(
    body: MaintenancePlanCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_head_or_admin),
):
    machine = db.query(Machine).filter(
        Machine.id == body.machine_id,
        Machine.is_active == True
    ).first()
    if not machine:
        raise HTTPException(404, "Mashina topilmadi yoki nofaol")

    # 🛑 1-QOIDA: Bitta texnikani bir smenada 2 marta TXK ga rejalashtirish TAQIQLANADI!
    same_shift_plan = db.query(MaintenancePlan).filter(
        MaintenancePlan.plan_date == body.plan_date,
        MaintenancePlan.shift_type == body.shift_type,
        MaintenancePlan.machine_id == body.machine_id,
        MaintenancePlan.status != PlanStatus.CANCELLED
    ).first()
    if same_shift_plan:
        raise HTTPException(
            status_code=400,
            detail=f"#{machine.garage_number} texnikasiga ushbu smenada ({body.plan_date} sanasi, {body.shift_type.value} smenasi) allaqachon reja ochilgan. Bitta smenada texnikani 2 marta TXK ga qo'yib bo'lmaydi!"
        )

    # 🛑 2-QOIDA: Texnikaning oldingi TXK rejasi hali tugallanmagan bo'lsa, yangi reja ochish TAQIQLANADI!
    unfinished_plan = db.query(MaintenancePlan).filter(
        MaintenancePlan.machine_id == body.machine_id,
        MaintenancePlan.status.in_([
            PlanStatus.PLANNED,
            PlanStatus.CONFIRMED,
            PlanStatus.ACCEPTED,
            PlanStatus.IN_PROGRESS
        ])
    ).first()
    if unfinished_plan:
        raise HTTPException(
            status_code=400,
            detail=f"#{machine.garage_number} texnikasi hali oldingi TXK dan chiqmagan! ({unfinished_plan.plan_date} sanasidagi {unfinished_plan.txk_type} rejasi holati: {unfinished_plan.status.value}). Avval o'sha reja yakunlanishi (yoki rad etilishi) shart."
        )

    # 🛑 3-QOIDA: Mashina bazada hali TXKda (IN_TXK yoki WAITING_TXK) turgan bo'lsa ham bloklaymiz
    if machine.status in [MachineStatus.IN_TXK, MachineStatus.WAITING_TXK]:
        raise HTTPException(
            status_code=400,
            detail=f"#{machine.garage_number} texnikasining joriy holati '{machine.status.value}'. U hali uchastkadan chiqarilmagan!"
        )

    moto_hours = body.moto_hours if body.moto_hours is not None else machine.moto_hours

    if body.continued_from_id:
        prev = db.query(MaintenancePlan).filter(
            MaintenancePlan.id == body.continued_from_id
        ).first()
        if not prev:
            raise HTTPException(404, "Davom ettirilayotgan reja topilmadi")

    plan = MaintenancePlan(
        plan_date=body.plan_date,
        shift_type=body.shift_type,
        machine_id=body.machine_id,
        txk_type=body.txk_type,
        moto_hours=moto_hours,
        engineer_id=current_user.id,
        status=PlanStatus.PLANNED,
        continued_from_id=body.continued_from_id,
        notes=body.notes,
    )
    db.add(plan)
    db.flush()

    _generate_cumulative_work_orders(plan, db, current_user)

    db.commit()
    db.refresh(plan)
    return _to_out(plan, db)


# ✅ BULK YARATISH
@router.post("/bulk", response_model=list[MaintenancePlanOut], status_code=status.HTTP_201_CREATED)
def create_plans_bulk(
    body: MaintenancePlanBulkCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_head_or_admin),
):
    created: list[MaintenancePlan] = []

    for item in body.items:
        machine = db.query(Machine).filter(
            Machine.id == item.machine_id,
            Machine.is_active == True
        ).first()
        if not machine:
            raise HTTPException(404, f"Mashina topilmadi: id={item.machine_id}")

        same_shift_plan = db.query(MaintenancePlan).filter(
            MaintenancePlan.plan_date == body.plan_date,
            MaintenancePlan.shift_type == body.shift_type,
            MaintenancePlan.machine_id == item.machine_id,
            MaintenancePlan.status != PlanStatus.CANCELLED
        ).first()
        if same_shift_plan:
            raise HTTPException(
                400,
                f"#{machine.garage_number} texnikasiga ushbu smenada allaqachon reja ochilgan!"
            )

        unfinished = db.query(MaintenancePlan).filter(
            MaintenancePlan.machine_id == item.machine_id,
            MaintenancePlan.status.in_([
                PlanStatus.PLANNED, PlanStatus.CONFIRMED,
                PlanStatus.ACCEPTED, PlanStatus.IN_PROGRESS
            ])
        ).first()
        if unfinished:
            raise HTTPException(
                400,
                f"#{machine.garage_number} texnikasi hali oldingi TXK dan chiqmagan ({unfinished.plan_date} sanasidagi {unfinished.txk_type})!"
            )
        if machine.status in [MachineStatus.IN_TXK, MachineStatus.WAITING_TXK]:
            raise HTTPException(
                400,
                f"#{machine.garage_number} texnikasining joriy holati '{machine.status.value}'. U hali uchastkadan chiqarilmagan!"
            )

        now = now_tashkent()
        plan = MaintenancePlan(
            plan_date=body.plan_date,
            shift_type=body.shift_type,
            machine_id=item.machine_id,
            txk_type=item.txk_type,
            moto_hours=machine.moto_hours,
            engineer_id=current_user.id,
            status=PlanStatus.CONFIRMED if body.confirm else PlanStatus.PLANNED,
            confirmed_at=now if body.confirm else None,
            notes=item.notes,
        )
        db.add(plan)
        db.flush()
        if body.confirm:
            machine.status = MachineStatus.WAITING_TXK

        _generate_cumulative_work_orders(plan, db, current_user)
        created.append(plan)

    db.commit()
    for p in created:
        db.refresh(p)
    return _build_outs(created, db)


# ✅ REJA AMALLARI (confirm, accept, cancel, complete)
@router.post("/{plan_id}/action", response_model=MaintenancePlanOut)
def plan_action(
    plan_id: int,
    body: MaintenancePlanAction,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    plan = db.query(MaintenancePlan).options(
        joinedload(MaintenancePlan.machine)
    ).filter(MaintenancePlan.id == plan_id).first()
    if not plan:
        raise HTTPException(404, "Reja topilmadi")

    # ✅ SOF TOSHKENT VAQTI
    now = now_tashkent()

    if body.action == "confirm":
        _require_roles(current_user, HEAD_ROLES, "Rejani faqat muhandis yoki rahbariyat tasdiqlay oladi")

        if plan.status not in [PlanStatus.PLANNED, PlanStatus.CONFIRMED]:
            raise HTTPException(400, "Bekor qilingan yoki tugagan rejani tasdiqlab bo'lmaydi")

        plan.status = PlanStatus.CONFIRMED
        plan.engineer_id = current_user.id
        plan.confirmed_at = now

        if plan.machine:
            plan.machine.status = MachineStatus.WAITING_TXK

        existing_count = db.query(WorkOrder).filter(WorkOrder.plan_id == plan.id).count()
        if existing_count == 0:
            _generate_cumulative_work_orders(plan, db, current_user)

    elif body.action == "accept":
        _require_roles(current_user, MASTER_ROLES, "Rejani faqat TXK ustasi yoki admin qabul qila oladi")

        if plan.status in [PlanStatus.COMPLETED, PlanStatus.CANCELLED]:
            raise HTTPException(400, "Bekor qilingan yoki tugallangan rejani qabul qilib bo'lmaydi")
        if plan.status == PlanStatus.PLANNED:
            raise HTTPException(400, "Reja hali muhandis tomonidan tasdiqlanmagan (TZ 2.1). Avval 'Tasdiqlash' qilinishi kerak")

        plan.status = PlanStatus.ACCEPTED
        plan.master_id = current_user.id
        plan.accepted_at = now

        if plan.machine:
            plan.machine.status = MachineStatus.IN_TXK

        existing_count = db.query(WorkOrder).filter(WorkOrder.plan_id == plan.id).count()
        if existing_count == 0:
            _generate_cumulative_work_orders(plan, db, current_user)

    elif body.action == "cancel":
        _require_roles(current_user, CANCEL_ROLES, "Rejani faqat muhandis, usta yoki rahbariyat bekor qila oladi")

        if plan.status in [PlanStatus.COMPLETED, PlanStatus.CANCELLED]:
            raise HTTPException(400, "Bu reja allaqachon tugallangan yoki bekor qilingan")

        # Ish boshlangan bo'lsa reja bekor qilinmaydi — bajarilgan ishlar hisobi yo'qolmasligi uchun
        # texnika "TXK dan chiqarish" orqali yakunlanadi (qolgan ishlar bajarilmagan bo'lib yoziladi).
        started = db.query(WorkOrder).filter(
            WorkOrder.plan_id == plan.id,
            WorkOrder.status.notin_([WorkStatus.PENDING, WorkStatus.ASSIGNED, WorkStatus.SKIPPED]),
        ).count()
        if started:
            raise HTTPException(
                400,
                f"Bu rejada {started} ta ish boshlangan yoki bajarilgan. Rejani bekor qilib bo'lmaydi — "
                "texnikani 'TXK dan chiqarish' orqali yakunlang.",
            )

        plan.status = PlanStatus.CANCELLED
        plan.notes = (plan.notes or "") + f"\n[Bekor qilindi: {body.reason}]"

        # Shu rejaga biriktirilgan qarzlar ochiq holatga qaytadi (keyingi rejada yana chiqadi)
        release_plan_carryovers(db, plan.id)

        # Boshlanmagan topshiriqlar o'chiriladi: ishchi kabinetida va jurnalda "osilib" qolmasin
        for wo in db.query(WorkOrder).filter(WorkOrder.plan_id == plan.id).all():
            db.delete(wo)

        if plan.machine and plan.machine.status in [
            MachineStatus.WAITING_TXK, MachineStatus.IN_TXK
        ]:
            plan.machine.status = MachineStatus.OPERATION

    elif body.action == "complete":
        _require_roles(current_user, MASTER_ROLES, "Texnikani TXK dan faqat TXK ustasi yoki admin chiqara oladi")

        # 🚜 TXK DAN CHIQARISH: Faqat sexdagi texnikani chiqarish mumkin!
        if plan.status not in [PlanStatus.ACCEPTED, PlanStatus.IN_PROGRESS]:
            raise HTTPException(
                400,
                f"Faqat uchastkada turgan (ACCEPTED/IN_PROGRESS) texnikani TXK dan chiqarish mumkin! Joriy holat: {plan.status.value}"
            )

        # 1. Hali qilinmagan ishlar (Xavfsiz va moslashuvchan tekshiruv bilan)
        unfinished_orders = db.query(WorkOrder).filter(
            WorkOrder.plan_id == plan.id,
            WorkOrder.status.in_(UNFINISHED_ORDER_STATUSES)
        ).all()

        skip_text = None
        if unfinished_orders:
            reason_id = getattr(body, "reason_id", None)
            reason_obj = None

            # Agar reason_id yuborilgan bo'lsa ro'yxatdan tekshiramiz
            if reason_id:
                reason_obj, skip_text = _resolve_reason(db, current_user, "skip", reason_id, body.reason)
            else:
                # Agar frontend faqat matnli izoh yuborgan bo'lsa, bazadan birinchi faol sababni olamiz
                default_reason = db.query(WorkReason).filter(
                    WorkReason.kind == ReasonKind.NOT_DONE,
                    WorkReason.is_active == True
                ).first()
                if default_reason:
                    reason_obj = default_reason
                    skip_text = f"{default_reason.name} — {body.reason}" if body.reason else default_reason.name
                else:
                    skip_text = body.reason or "TXK yakunlanganda qolib ketgan ish"

            for wo in unfinished_orders:
                old_status = wo.status.value
                wo.status = WorkStatus.SKIPPED
                wo.reason_id = reason_obj.id if reason_obj else None
                wo.rejection_reason = skip_text
                if not wo.completed_at:
                    wo.completed_at = now

                _add_history(
                    db=db,
                    wo=wo,
                    action="skip",
                    user=current_user,
                    old_status=old_status,
                    new_status=WorkStatus.SKIPPED.value,
                    reason=skip_text,
                    reason_id=reason_obj.id if reason_obj else None,
                )

        # 2. Qarzlar: bajarilgan ishlarniki yopiladi, bajarilmagan ehtiyot qismli ishlar uchun ochiladi
        db.flush()
        settle_plan_carryovers(db, plan, set(body.no_carry_ids))

        # 3. Mashina uchastkadan chiqadi; oxirgi TXK yoziladi va KEYINGI TXK sikl bo'yicha avtomatik hisoblanadi
        if plan.machine:
            plan.machine.status = MachineStatus.OPERATION
            apply_txk_performed(plan.machine, plan.txk_type, plan.moto_hours, plan.plan_date)

        # 4. Faqat shu tanlangan rejaning o'zi COMPLETED bo'ladi
        plan.status = PlanStatus.COMPLETED
        note = skip_text or body.reason
        if note:
            plan.notes = (plan.notes or "") + f"\n[TXK dan chiqarildi: {note}]"

    else:
        raise HTTPException(400, "Noto'g'ri amal")

    db.commit()
    db.refresh(plan)
    return _to_out(plan, db)


# ✅ USTA UCHUN ISHLARNI YUKLASH
@router.post("/{plan_id}/accept-and-generate", response_model=MaintenancePlanAcceptOut)
def accept_and_generate(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_master_or_admin),
):
    plan = db.query(MaintenancePlan).options(
        joinedload(MaintenancePlan.machine)
    ).filter(MaintenancePlan.id == plan_id).first()
    if not plan:
        raise HTTPException(404, "Reja topilmadi")

    if plan.status in [PlanStatus.COMPLETED, PlanStatus.CANCELLED]:
        raise HTTPException(400, "Bekor qilingan yoki tugallangan rejaga topshiriq yuklab bo'lmaydi")
    if plan.status == PlanStatus.PLANNED:
        raise HTTPException(400, "Reja hali muhandis tomonidan tasdiqlanmagan (TZ 2.1). Avval 'Tasdiqlash' qilinishi kerak")

    now = now_tashkent()
    plan.status = PlanStatus.ACCEPTED
    plan.master_id = current_user.id
    plan.accepted_at = now

    if plan.machine:
        plan.machine.status = MachineStatus.IN_TXK

    generated_count = _generate_cumulative_work_orders(plan, db, current_user)

    db.commit()
    db.refresh(plan)

    return MaintenancePlanAcceptOut(
        plan=_to_out(plan, db),
        generated_orders=generated_count,
    )


@router.patch("/{plan_id}", response_model=MaintenancePlanOut)
def update_plan(
    plan_id: int,
    body: MaintenancePlanUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_head_or_admin),
):
    plan = db.query(MaintenancePlan).filter(MaintenancePlan.id == plan_id).first()
    if not plan:
        raise HTTPException(404, "Reja topilmadi")

    if plan.status != PlanStatus.PLANNED:
        raise HTTPException(400, "Faqat PLANNED holatdagi rejani tahrirlash mumkin")

    update_data = body.model_dump(exclude_unset=True)
    txk_changed = "txk_type" in update_data and update_data["txk_type"] != plan.txk_type
    for k, v in update_data.items():
        setattr(plan, k, v)

    if txk_changed:
        # Topshiriqlar eski TXK turi bo'yicha yaratilgan edi — yangisi bo'yicha qayta yaratiladi
        release_plan_carryovers(db, plan.id)
        for wo in db.query(WorkOrder).filter(WorkOrder.plan_id == plan.id).all():
            db.delete(wo)
        db.flush()
        _generate_cumulative_work_orders(plan, db, current_user)

    db.commit()
    db.refresh(plan)
    return _to_out(plan, db)


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_head_or_admin),
):
    plan = db.query(MaintenancePlan).filter(MaintenancePlan.id == plan_id).first()
    if not plan:
        raise HTTPException(404, "Reja topilmadi")

    if plan.status != PlanStatus.PLANNED:
        raise HTTPException(400, "Faqat PLANNED holatdagi rejani o'chirish mumkin. Qolganlari uchun cancel amalini ishlating.")

    # Shu rejaga biriktirilgan qarzlar ochiq holatga qaytadi
    release_plan_carryovers(db, plan.id)

    order_ids = [oid for (oid,) in db.query(WorkOrder.id).filter(WorkOrder.plan_id == plan.id).all()]
    if order_ids:
        # Tarix qatorlari ham o'chadi (bulk delete ORM cascade ni ishlatmaydi)
        db.query(WorkOrderHistory).filter(
            WorkOrderHistory.order_id.in_(order_ids)
        ).delete(synchronize_session=False)
        db.query(WorkOrder).filter(WorkOrder.id.in_(order_ids)).delete(synchronize_session=False)

    db.delete(plan)
    db.commit()


# ✅ MUHANDIS KABINETI (Toshkent sanasi bilan, sozlamalardagi limitlar bilan)
@router.get("/engineer/cabinet", response_model=EngineerCabinetOut)
def engineer_cabinet(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    today = today_tashkent()

    # Limitlar Sozlamalar → Limitlar dan olinadi (bo'lmasa eski qiymatlar)
    app_settings = db.get(AppSettings, 1)
    near_limit = float(app_settings.near_limit) if app_settings and app_settings.near_limit else 50.0
    to_interval = float(app_settings.to_interval) if app_settings and app_settings.to_interval else 250.0

    # Hisoblagich bo'yicha har bir texnikaning navbatdagi TXK si bor (oxirgi TXK kiritilmagan
    # bo'lsa — taxmin), shuning uchun barcha faol texnikalar ko'rib chiqiladi.
    active_machines = (
        db.query(Machine)
        .options(selectinload(Machine.reglament).selectinload(Reglament.sections))
        .filter(Machine.is_active == True)  # noqa: E712
        .all()
    )

    machine_ids = [m.id for m in active_machines]

    plan_by_machine: dict[int, MaintenancePlan] = {}
    consumables_by_machine: dict[int, list] = defaultdict(list)

    if machine_ids:
        upcoming_plans = db.query(MaintenancePlan).filter(
            MaintenancePlan.machine_id.in_(machine_ids),
            MaintenancePlan.plan_date >= today,
            MaintenancePlan.status.in_([PlanStatus.PLANNED, PlanStatus.CONFIRMED, PlanStatus.ACCEPTED])
        ).order_by(MaintenancePlan.plan_date).all()
        for p in upcoming_plans:
            plan_by_machine.setdefault(p.machine_id, p)

        # Texnika o'z MODELining qismlarini oladi (texnikalar uchun alohida nusxa yo'q)
        keys = {m.id: model_key(m.manufacturer, m.model) for m in active_machines}
        by_key: dict[str, list] = defaultdict(list)
        for link in (
            db.query(ConsumableModel)
            .join(Consumable, Consumable.id == ConsumableModel.consumable_id)
            .options(joinedload(ConsumableModel.consumable))
            .filter(ConsumableModel.model_key.in_(set(keys.values())), Consumable.is_active == True)  # noqa: E712
            .all()
        ):
            by_key[link.model_key].append(link_to_out(link))
        for mid, k in keys.items():
            consumables_by_machine[mid] = by_key.get(k, [])

    today_list: list[MachineTxkDueOut] = []
    upcoming_list: list[MachineTxkDueOut] = []
    overdue_list: list[MachineTxkDueOut] = []

    for m in active_machines:
        due = due_txk(m, schedule_for(m))
        first_hours = m.next_txk_hours if not due.is_forecast else due.hours
        hours_left = round(first_hours - (m.moto_hours or 0.0), 2)
        existing_plan = plan_by_machine.get(m.id)

        due_info = MachineTxkDueOut(
            machine_id=m.id,
            garage_number=m.garage_number,
            model=f"{m.manufacturer} {m.model}",
            moto_hours=m.moto_hours,
            last_txk_hours=m.last_txk_hours,
            last_txk_date=m.last_txk_date,
            last_txk_type=m.last_txk_type,
            next_txk_hours=first_hours,
            next_txk_type=due.txk_type,          # rejalashtiriladigan TXK (o'tkazib yuborilganlar ichida eng to'liqi)
            hours_left=hours_left,
            plan_id=existing_plan.id if existing_plan else None,
            plan_status=existing_plan.status if existing_plan else None,
            plan_date=existing_plan.plan_date if existing_plan else None,
            plan_shift_type=existing_plan.shift_type if existing_plan else None,
            consumables=consumables_by_machine.get(m.id, []),
        )

        if hours_left is not None and hours_left < 0:
            overdue_list.append(due_info)
        elif hours_left is not None and hours_left <= near_limit:
            today_list.append(due_info)
        elif hours_left is not None and hours_left <= to_interval:
            upcoming_list.append(due_info)

    return EngineerCabinetOut(
        today=today_list,
        upcoming=upcoming_list,
        overdue=overdue_list,
    )