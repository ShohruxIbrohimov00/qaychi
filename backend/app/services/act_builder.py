# app/services/act_builder.py
"""
Smena dalolatnomasini (ActOfAcceptance) yaratishning YAGONA joyi (TZ 3.8–3.9).

Ilgari dalolatnoma 3 xil joyda (acts/generate, acts/generate-shift, shifts/close)
turli qoidalar bilan yaratilardi. Endi hammasi shu yerdan o'tadi va qoidalar bir xil:

  * Bitta reja = bitta dalolatnoma (mavjud bo'lsa, o'shani qaytaradi).
  * Rejadagi BARCHA ishlar ko'rib chiqilgan bo'lishi shart (ACCEPTED / REJECTED / SKIPPED).
    TN qabul qilmagan ish dalolatnomaga "bajarildi" bo'lib KIRMAYDI.
  * Me'yor-soat faqat ACCEPTED ishlardan hisoblanadi.
  * Raqam: ACT-YYYYMMDD-NNN (dalolatnoma sanasi bo'yicha, takrorlanmaydi).
  * Smena va brigada topshiriqlar bajarilgan smenadan olinadi.
"""
from __future__ import annotations

import re

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models import (
    ActHistory, ActItem, ActItemResult, ActOfAcceptance, ActStatus,
    MaintenancePlan, Machine, PlanStatus, Shift, User, WorkOrder, WorkStatus,
)
from app.core.utils import now_tashkent
from app.services.shift_link import link_act_to_shift

REVIEWED_STATUSES = (WorkStatus.ACCEPTED, WorkStatus.REJECTED, WorkStatus.SKIPPED)
UNREVIEWED_STATUSES = (
    WorkStatus.PENDING, WorkStatus.ASSIGNED, WorkStatus.IN_PROGRESS,
    WorkStatus.DONE_BY_WORKER, WorkStatus.CHECKED_BY_MASTER,
)
ACTABLE_PLAN_STATUSES = (PlanStatus.ACCEPTED, PlanStatus.IN_PROGRESS, PlanStatus.COMPLETED)


class ActNotReady(Exception):
    """Reja dalolatnomaga tayyor emas (sababi bilan)."""


# ═══════════════ Yordamchilar ═══════════════
def _txk_digits(txk_type: str | None) -> str:
    """'TXK-500' -> '500'"""
    m = re.search(r"\d+", txk_type or "")
    return m.group(0) if m else (txk_type or "")


def item_label(item_number: str, txk_type: str | None, is_carryover: bool) -> str:
    """Ko'chirilgan ish '500-3', oddiy ish '3' ko'rinishida chiqadi."""
    return f"{_txk_digits(txk_type)}-{item_number}" if is_carryover else item_number


def unperformed_summary(labels: list[str]) -> str | None:
    return f"{', '.join(labels)} bajarilmadi" if labels else None


def next_act_number(db: Session, act_date) -> str:
    """ACT-YYYYMMDD-NNN: shu sanadagi eng katta tartib raqamidan keyingisi."""
    prefix = f"ACT-{act_date.strftime('%Y%m%d')}-"
    existing = [
        n for (n,) in db.query(ActOfAcceptance.act_number)
        .filter(ActOfAcceptance.act_number.like(f"{prefix}%"))
        .all()
    ]
    max_seq = 0
    for n in existing:
        tail = n[len(prefix):]
        if tail.isdigit():
            max_seq = max(max_seq, int(tail))
    seq = max_seq + 1
    number = f"{prefix}{seq:03d}"
    taken = set(existing)
    while number in taken:
        seq += 1
        number = f"{prefix}{seq:03d}"
    return number


def build_act_items(
    db: Session,
    act: ActOfAcceptance,
    work_orders: list[WorkOrder],
) -> tuple[float, list[str]]:
    """Topshiriqlardan akt qatorlarini yaratadi. Faqat ACCEPTED — bajarilgan."""
    total_norm = 0.0
    unperformed: list[str] = []
    used: set[tuple[str, str]] = set()

    for idx, wo in enumerate(work_orders, start=1):
        txk = wo.txk_type or act.txk_type
        number = (wo.item_number or "").strip() or str(idx)
        while (txk, number) in used:
            number = f"{number}-{idx}"
        used.add((txk, number))

        is_done = wo.status == WorkStatus.ACCEPTED
        is_carry = wo.carryover_id is not None

        db.add(ActItem(
            act_id=act.id,
            work_order_id=wo.id,
            reglament_work_id=wo.reglament_work_id,
            txk_type=txk,
            is_carryover=is_carry,
            item_number=number,
            work_name=wo.work_name,
            unit=wo.unit,
            norm_hours=wo.norm_hours,
            result=ActItemResult.PERFORMED if is_done else ActItemResult.NOT_PERFORMED,
            worker_id=wo.worker_id,
            worker_tabel_number=wo.worker_tabel_number,
            worker_name=wo.worker.full_name if wo.worker else None,
            sort_order=idx,
        ))

        if is_done:
            total_norm += (wo.norm_hours or 0.0)
        else:
            unperformed.append(item_label(number, txk, is_carry))

        wo.act_id = act.id

    return total_norm, unperformed


# ═══════════════ Asosiy funksiya ═══════════════
def build_act_for_plan(
    db: Session,
    plan: MaintenancePlan,
    user: User,
    *,
    act_number: str | None = None,
    shift: Shift | None = None,
    history_note: str | None = None,
) -> tuple[ActOfAcceptance, bool]:
    """
    Reja uchun dalolatnoma yaratadi. (act, yangi_yaratildimi) qaytaradi.
    Reja tayyor bo'lmasa ActNotReady ko'taradi.
    """
    existing = db.query(ActOfAcceptance).filter(ActOfAcceptance.plan_id == plan.id).first()
    if existing:
        return existing, False

    if plan.status not in ACTABLE_PLAN_STATUSES:
        raise ActNotReady("Reja hali qabul qilinmagan yoki bekor qilingan")

    machine = plan.machine or db.get(Machine, plan.machine_id)
    if not machine:
        raise ActNotReady("Mashina topilmadi")

    uninspected = db.query(WorkOrder).filter(
        WorkOrder.plan_id == plan.id,
        WorkOrder.status.in_(UNREVIEWED_STATUSES),
    ).count()
    if uninspected:
        raise ActNotReady(
            f"Jurnalda hali TN nazoratchisi ko'rmagan {uninspected} ta ish mavjud. "
            "Avval barcha ishlarni qabul qiling yoki o'tkazib yuboring."
        )

    work_orders = (
        db.query(WorkOrder)
        .options(joinedload(WorkOrder.worker))
        .filter(WorkOrder.plan_id == plan.id, WorkOrder.status.in_(REVIEWED_STATUSES))
        .order_by(WorkOrder.id)
        .all()
    )
    if not work_orders:
        raise ActNotReady("Rejada ko'rib chiqilgan ishlar topilmadi")

    if act_number:
        if db.query(ActOfAcceptance).filter(ActOfAcceptance.act_number == act_number).first():
            raise HTTPException(400, "Bu dalolatnoma raqami allaqachon mavjud")
    else:
        act_number = next_act_number(db, plan.plan_date)

    now = now_tashkent()
    tn_inspector_id = next((wo.checked_by_tn_id for wo in work_orders if wo.checked_by_tn_id), None)

    act = ActOfAcceptance(
        act_number=act_number,
        act_date=plan.plan_date,
        shift_type=plan.shift_type,
        plan_id=plan.id,
        shift_id=shift.id if shift else None,
        brigade_id=shift.brigade_id if shift else None,
        machine_id=machine.id,
        txk_type=plan.txk_type,
        moto_hours=plan.moto_hours,
        garage_number=machine.garage_number,
        workers_count=len({wo.worker_id for wo in work_orders if wo.worker_id}) or 1,
        creator_id=user.id,
        status=ActStatus.DRAFT,
        is_final=True,
        # TN nazoratchisi jurnalda qabul qilgani uchun aktga avtomatik birikadi
        tn_checked_by_id=tn_inspector_id,
        tn_checked_at=now if tn_inspector_id else None,
    )
    db.add(act)
    db.flush()

    total_norm, unperformed = build_act_items(db, act, work_orders)
    act.total_norm_hours = round(total_norm, 2)
    act.unperformed_summary = unperformed_summary(unperformed)
    link_act_to_shift(db, act, work_orders)

    db.add(ActHistory(
        act_id=act.id,
        action="created",
        user_name=user.full_name,
        user_id=user.id,
        new_status=ActStatus.DRAFT.value,
        reason=history_note,
    ))
    return act, True
