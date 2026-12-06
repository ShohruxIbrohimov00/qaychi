"""
app/services/carryover.py

Bajarilmay qolgan (ehtiyot qismi bor) ishlar "qarzi" bilan ishlash.

Hayot sikli:
  1. Reja yaratiladi / ishlar yuklanadi  -> OPEN qarzlar rejaga topshiriq bo'lib qo'shiladi
                                            (attach_carryovers_to_plan), qarz ASSIGNED
  2. Usta TXK dan chiqaradi (complete)    -> settle_plan_carryovers:
       ish bajarilgan   -> qarz CLOSED
       ish bajarilmagan -> qarz yana OPEN (times_carried + 1), yangi bo'lsa yaratiladi
       usta "o'tkazilmasin" deb belgilagan ish (no_carry_ids) -> qarz ochilmaydi / CANCELLED

Atamalar:
  * Qaytarilgan (REJECTED) — usta/TN sifatsiz deb qaytargan, SHU TXK ichida qayta qilinadi.
  * Bajarilmagan (SKIPPED) — shu TXK da qilinmadi (sababi bilan).
  * Qoldirilgan (qarz)     — bajarilmagan ish keyingi TXK ga o'tkazildi (MachineCarryoverWork).
  3. Reja bekor qilinsa / o'chirilsa      -> release_plan_carryovers: ASSIGNED qarz OPEN ga qaytadi
"""
from sqlalchemy.orm import Session, joinedload

from app.core.utils import now_tashkent
from app.models import (
    CarryoverStatus, Machine, MachineCarryoverWork, MaintenancePlan,
    ReglamentWork, User, WorkOrder, WorkOrderHistory, WorkStatus,
)

ACTIVE = (CarryoverStatus.OPEN, CarryoverStatus.ASSIGNED)
DONE_STATUSES = (
    WorkStatus.DONE_BY_WORKER,
    WorkStatus.CHECKED_BY_MASTER,
    WorkStatus.ACCEPTED,
)


def is_carry_eligible(rw: ReglamentWork | None) -> bool:
    """Reglamentdagi har qanday faol ish qarzga o'tishi mumkin (qaysi biri — usta hal qiladi)."""
    return bool(rw and rw.is_active)


def reopen_carryover(co: MachineCarryoverWork) -> None:
    """Topshiriq o'chirilganda yoki reja bekor bo'lganda qarzni qaytarish."""
    if co.status in (CarryoverStatus.ASSIGNED, CarryoverStatus.CLOSED):
        co.status = CarryoverStatus.OPEN
        co.closed_at = None


def release_plan_carryovers(db: Session, plan_id: int) -> int:
    """
    Reja bekor qilinganda yoki o'chirilganda: shu rejaga biriktirilgan (ASSIGNED) qarzlar
    ochiq holatga qaytadi, keyingi rejada yana chiqadi.
    """
    orders = (
        db.query(WorkOrder)
        .options(joinedload(WorkOrder.carryover))
        .filter(WorkOrder.plan_id == plan_id, WorkOrder.carryover_id.isnot(None))
        .all()
    )
    released = 0
    for wo in orders:
        co = wo.carryover
        if co and co.status == CarryoverStatus.ASSIGNED:
            co.status = CarryoverStatus.OPEN
            co.closed_at = None
            released += 1
    return released


def settle_plan_carryovers(
    db: Session, plan: MaintenancePlan, no_carry_ids: set[int] | None = None,
) -> None:
    """
    Reja yakunlanganda (complete) chaqiriladi. Bajarilmagan ishlar allaqachon SKIPPED
    qilingan bo'lishi kerak. no_carry_ids — usta keyingi TXK ga o'tkazmaslikni tanlagan
    topshiriqlar. Commit chaqiruvchida.
    """
    now = now_tashkent()
    no_carry_ids = no_carry_ids or set()

    orders = (
        db.query(WorkOrder)
        .options(
            joinedload(WorkOrder.reglament_work),
            joinedload(WorkOrder.carryover),
        )
        .filter(WorkOrder.plan_id == plan.id)
        .all()
    )

    for wo in orders:
        co = wo.carryover

        # Bajarilgan ish: qarz yopiladi
        if wo.status in DONE_STATUSES:
            if co and co.status != CarryoverStatus.CANCELLED:
                co.status = CarryoverStatus.CLOSED
                co.closed_at = now
            continue

        if wo.status != WorkStatus.SKIPPED:
            continue

        skip_carry = wo.id in no_carry_ids

        # Qarzdan kelgan ish yana bajarilmadi: qarz ochiq holatga qaytadi
        # (usta o'tkazmaslikni tanlagan bo'lsa — qarz bekor qilinadi)
        if co:
            if co.status != CarryoverStatus.CANCELLED and skip_carry:
                co.status = CarryoverStatus.CANCELLED
                co.closed_at = now
                co.reason = (f"{co.reason}; " if co.reason else "") + "Usta keyingi TXK ga o'tkazmadi"
            elif co.status != CarryoverStatus.CANCELLED:
                if co.status == CarryoverStatus.ASSIGNED:
                    co.times_carried += 1
                co.status = CarryoverStatus.OPEN
                co.closed_at = None
                if wo.rejection_reason:
                    co.reason = wo.rejection_reason
            continue

        # Yangi bajarilmagan ish: usta rad etmagan bo'lsa qarz ochamiz
        rw = wo.reglament_work
        if skip_carry or not is_carry_eligible(rw):
            continue

        already = db.query(MachineCarryoverWork).filter(
            MachineCarryoverWork.machine_id == wo.machine_id,
            MachineCarryoverWork.reglament_work_id == rw.id,
            MachineCarryoverWork.status.in_(ACTIVE),
        ).first()
        if already:
            continue

        db.add(MachineCarryoverWork(
            machine_id=wo.machine_id,
            reglament_work_id=rw.id,
            source_work_order_id=wo.id,
            source_act_id=wo.act_id,
            origin_txk_type=wo.txk_type,
            item_number=wo.item_number,
            work_name=wo.work_name,
            work_type=wo.work_type,
            unit=wo.unit,
            norm_hours=wo.norm_hours,
            status=CarryoverStatus.OPEN,
            reason=wo.rejection_reason or "Bajarilmagan ish",
        ))


def attach_carryovers_to_plan(
    db: Session,
    plan: MaintenancePlan,
    machine: Machine,
    user: User,
    now,
) -> list[WorkOrder]:
    """Mashinaning OPEN qarzlarini shu rejaga topshiriq sifatida qo'shadi."""
    open_items = (
        db.query(MachineCarryoverWork)
        .filter(
            MachineCarryoverWork.machine_id == machine.id,
            MachineCarryoverWork.status == CarryoverStatus.OPEN,
        )
        .order_by(MachineCarryoverWork.id)
        .all()
    )

    existing = {
        wo.reglament_work_id: wo
        for wo in db.query(WorkOrder).filter(
            WorkOrder.plan_id == plan.id,
            WorkOrder.reglament_work_id.isnot(None),
        ).all()
    }

    created: list[WorkOrder] = []
    for co in open_items:
        rw = db.get(ReglamentWork, co.reglament_work_id) if co.reglament_work_id else None
        if not rw or not rw.is_active:
            co.status = CarryoverStatus.CANCELLED
            co.reason = (f"{co.reason}; " if co.reason else "") + "Reglamentdan o'chirilgan"
            continue

        # Shu ish rejaning o'z bo'limida allaqachon bor: takrorlamay, qarzga bog'laymiz
        same = existing.get(rw.id)
        if same:
            if same.carryover_id is None:
                same.carryover_id = co.id
            co.status = CarryoverStatus.ASSIGNED
            continue

        wo = WorkOrder(
            order_number=f"WO-{plan.plan_date.strftime('%Y%m%d')}-{plan.id}-C{co.id}",
            work_date=plan.plan_date,
            shift_type=plan.shift_type,
            plan_id=plan.id,
            machine_id=machine.id,
            garage_number=machine.garage_number,
            txk_type=co.origin_txk_type,   # asl turi saqlanadi
            reglament_work_id=rw.id,
            item_number=co.item_number,
            work_name=co.work_name,
            work_type=co.work_type,
            unit=co.unit,
            norm_hours=co.norm_hours,
            status=WorkStatus.PENDING,
            assigned_by_id=user.id,
            assigned_at=now,
            carryover_id=co.id,
        )
        db.add(wo)
        db.flush()

        db.add(WorkOrderHistory(
            order_id=wo.id,
            action="created",
            user_id=user.id,
            user_name=user.full_name,
            new_status=WorkStatus.PENDING.value,
            reason=f"Oldingi TXK ({co.origin_txk_type}) dan ko'chirildi",
            timestamp=now,
        ))

        co.status = CarryoverStatus.ASSIGNED
        existing[rw.id] = wo
        created.append(wo)

    return created