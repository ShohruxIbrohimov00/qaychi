import re
import datetime as dt
from datetime import datetime, date, time
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import (
    ActOfAcceptance, ActItem, ActHistory, ActStatus, ActItemResult,
    WorkOrder, WorkStatus, Machine, MachineStatus, MaintenancePlan, PlanStatus, UserRole, ShiftType
)
from app.schemas.act import (
    ActGenerate, ActAction, ActUpdate, ActOut, ActListOut,
    ActItemOut, ActHistoryOut
)
from app.schemas.common import ApproverOut
from app.core.deps import get_current_user
from app.core.utils import now_tashkent, today_tashkent
from app.services.txk_cycle import apply_txk_performed
from app.services.act_builder import (
    ActNotReady, build_act_for_plan, item_label, unperformed_summary,
)

router = APIRouter(prefix="/api/acts", tags=["acts"])

# Tasdiqlash zanjiri tartibi: qaytarishda faqat ORQAGA (oldingi bosqichga) qaytish mumkin
ACT_FLOW = [
    ActStatus.DRAFT,
    ActStatus.PENDING_MASTER,
    ActStatus.PENDING_CHIEF,
    ActStatus.PENDING_TN,
    ActStatus.PENDING_MANAGER,
    ActStatus.APPROVED,
]


def _validate_return_to(current: ActStatus, return_to: ActStatus | None) -> None:
    """return_to joriy bosqichdan oldingi bosqich bo'lishi shart (APPROVED ga sakrab bo'lmaydi)."""
    if return_to is None:
        return
    if return_to in (ActStatus.APPROVED, ActStatus.REJECTED) or return_to not in ACT_FLOW:
        raise HTTPException(400, "Dalolatnomani faqat oldingi tekshiruv bosqichlaridan biriga qaytarish mumkin")
    if current in ACT_FLOW and ACT_FLOW.index(return_to) >= ACT_FLOW.index(current):
        raise HTTPException(
            400,
            f"Qaytarish faqat oldingi bosqichga mumkin (joriy: {current.value}, so'ralgan: {return_to.value})",
        )


# Akt qatorlari yordamchilari yagona xizmatda (app/services/act_builder.py)
_item_label = item_label
_summary = unperformed_summary


def _to_list_out(act: ActOfAcceptance) -> ActListOut:
    """Ro'yxat uchun qisqartirilgan output"""
    approvals = []
    if act.master_checked_by_id:
        master = act.master_checked_by
        approvals.append(ApproverOut(
            step="master",
            user_id=act.master_checked_by_id,
            user_name=master.full_name if master else None,
            at=act.master_checked_at
        ))
    if act.chief_approved_by_id:
        chief = act.chief_approved_by
        approvals.append(ApproverOut(
            step="chief",
            user_id=act.chief_approved_by_id,
            user_name=chief.full_name if chief else None,
            at=act.chief_approved_at
        ))
    if act.tn_checked_by_id:
        tn = act.tn_checked_by
        approvals.append(ApproverOut(
            step="tn",
            user_id=act.tn_checked_by_id,
            user_name=tn.full_name if tn else None,
            at=act.tn_checked_at
        ))
    if act.manager_approved_by_id:
        manager = act.manager_approved_by
        approvals.append(ApproverOut(
            step="manager",
            user_id=act.manager_approved_by_id,
            user_name=manager.full_name if manager else None,
            at=act.manager_approved_at
        ))

    unperformed_items = []
    if act.unperformed_summary:
        summary = act.unperformed_summary
        if "bajarilmadi" in summary:
            items_str = summary.replace(" bajarilmadi", "")
            unperformed_items = [item.strip() for item in items_str.split(",") if item.strip()]

    creator_name = act.creator.full_name if act.creator else None
    brigade_name = act.brigade.name if act.brigade else None

    return ActListOut(
        id=act.id,
        act_number=act.act_number,
        act_date=act.act_date,
        shift_type=act.shift_type,
        plan_id=act.plan_id,
        shift_id=act.shift_id,
        brigade_id=act.brigade_id,
        machine_id=act.machine_id,
        garage_number=act.garage_number,
        txk_type=act.txk_type,
        moto_hours=act.moto_hours,
        workers_count=act.workers_count,
        total_norm_hours=act.total_norm_hours,
        unperformed_summary=act.unperformed_summary,
        tn_vehicle_inspection=act.tn_vehicle_inspection,
        is_final=act.is_final,
        status=act.status,
        revision_no=act.revision_no,
        creator_id=act.creator_id,
        master_checked_by_id=act.master_checked_by_id,
        master_checked_at=act.master_checked_at,
        chief_approved_by_id=act.chief_approved_by_id,
        chief_approved_at=act.chief_approved_at,
        tn_checked_by_id=act.tn_checked_by_id,
        tn_checked_at=act.tn_checked_at,
        manager_approved_by_id=act.manager_approved_by_id,
        manager_approved_at=act.manager_approved_at,
        rejected_by_id=act.rejected_by_id,
        rejected_at=act.rejected_at,
        rejection_reason=act.rejection_reason,
        returned_to_status=act.returned_to_status,
        created_at=act.created_at,
        updated_at=act.updated_at,
        machine_model=f"{act.machine.manufacturer} {act.machine.model}" if act.machine else None,
        brigade_name=brigade_name,
        creator_name=creator_name,
        unperformed_items=unperformed_items,
        approvals=approvals
    )


def _to_out(act: ActOfAcceptance) -> ActOut:
    """To'liq output"""
    list_out = _to_list_out(act)

    items = [
        ActItemOut(
            id=item.id,
            act_id=item.act_id,
            work_order_id=item.work_order_id,
            reglament_work_id=item.reglament_work_id,
            txk_type=item.txk_type,
            is_carryover=item.is_carryover,
            item_number=item.item_number,
            work_name=item.work_name,
            unit=item.unit,
            norm_hours=item.norm_hours,
            result=item.result,
            worker_id=item.worker_id,
            worker_tabel_number=item.worker_tabel_number,
            worker_name=item.worker_name,
            sort_order=item.sort_order
        )
        for item in act.items
    ]

    history = [
        ActHistoryOut.model_validate(h)
        for h in act.history
    ]

    return ActOut(
        **list_out.model_dump(),
        items=items,
        history=history
    )


@router.get("", response_model=list[ActListOut])
def list_acts(
    machine_id: int | None = Query(None),
    status_filter: ActStatus | None = Query(None, alias="status"),
    act_date: date | None = Query(None),
    shift_type: str | None = Query(None),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Dalolatnomalar ro'yxati"""
    q = db.query(ActOfAcceptance).options(
        joinedload(ActOfAcceptance.machine),
        joinedload(ActOfAcceptance.brigade),
        joinedload(ActOfAcceptance.creator),
        joinedload(ActOfAcceptance.master_checked_by),
        joinedload(ActOfAcceptance.chief_approved_by),
        joinedload(ActOfAcceptance.tn_checked_by),
        joinedload(ActOfAcceptance.manager_approved_by)
    )

    if machine_id:
        q = q.filter(ActOfAcceptance.machine_id == machine_id)
    if status_filter:
        q = q.filter(ActOfAcceptance.status == status_filter)
    if act_date:
        q = q.filter(ActOfAcceptance.act_date == act_date)
    if shift_type:
        try:
            st_enum = ShiftType(shift_type.lower())
            q = q.filter(ActOfAcceptance.shift_type == st_enum)
        except Exception:
            q = q.filter(func.lower(ActOfAcceptance.shift_type) == shift_type.lower())

    rows = q.order_by(ActOfAcceptance.act_date.desc(), ActOfAcceptance.id.desc()).all()
    return [_to_list_out(a) for a in rows]


# ══════════════════════════════════════════════════════════════
# 1. GENERATE_ACT: Faqat USTA shakllantiradi va TN ko'rigini tekshiradi
# ══════════════════════════════════════════════════════════════
@router.post("/generate", response_model=ActOut, status_code=status.HTTP_201_CREATED)
def generate_act(
    body: ActGenerate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Reja asosida dalolatnoma shakllantirish (qoidalar: app/services/act_builder.py)"""
    # Faqat TXKU smena ustasi yoki admin shakllantira oladi
    if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
        raise HTTPException(403, "Faqat TXKU smena ustasi dalolatnoma shakllantira oladi!")

    plan = db.query(MaintenancePlan).filter(MaintenancePlan.id == body.plan_id).first()
    if not plan:
        raise HTTPException(404, "Reja topilmadi")

    try:
        act, created = build_act_for_plan(db, plan, current_user, act_number=body.act_number)
    except ActNotReady as e:
        raise HTTPException(400, f"Dalolatnomani shakllantirib bo'lmaydi! {e}")
    if not created:
        raise HTTPException(400, f"Bu reja uchun dalolatnoma allaqachon mavjud ({act.act_number})")

    db.commit()
    db.refresh(act)
    return _to_out(act)


@router.get("/{act_id}", response_model=ActOut)
def get_act(act_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Dalolatnoma batafsil ma'lumoti"""
    act = db.query(ActOfAcceptance).options(
        joinedload(ActOfAcceptance.items),
        joinedload(ActOfAcceptance.history),
        joinedload(ActOfAcceptance.machine),
        joinedload(ActOfAcceptance.brigade),
        joinedload(ActOfAcceptance.creator),
        joinedload(ActOfAcceptance.master_checked_by),
        joinedload(ActOfAcceptance.chief_approved_by),
        joinedload(ActOfAcceptance.tn_checked_by),
        joinedload(ActOfAcceptance.manager_approved_by)
    ).filter(ActOfAcceptance.id == act_id).first()

    if not act:
        raise HTTPException(404, "Dalolatnoma topilmadi")
    return _to_out(act)


# ══════════════════════════════════════════════════════════════
# 2. ACT_ACTION: 3 Bosqichli qat'iy tekshirish zanjiri va 422 xatosi yechimi
# ══════════════════════════════════════════════════════════════
@router.post("/{act_id}/action", response_model=ActOut)
def act_action(
    act_id: int,
    body: ActAction,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Dalolatnoma tasdiqlash / rad etish / qayta ochish"""
    act = db.query(ActOfAcceptance).options(
        joinedload(ActOfAcceptance.items),
        joinedload(ActOfAcceptance.history),
        joinedload(ActOfAcceptance.machine)
    ).filter(ActOfAcceptance.id == act_id).first()

    if not act:
        raise HTTPException(404, "Dalolatnoma topilmadi")

    old_status = act.status.value
    now = now_tashkent()
    action_name = body.action
    new_status = None

    # 1. SUBMIT: DRAFT -> PENDING_MASTER (Faqat TXKU ustasi)
    if body.action == "submit":
        if act.status != ActStatus.DRAFT:
            raise HTTPException(400, "Faqat DRAFT holatdagi dalolatnomani yuborish mumkin")

        if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
            raise HTTPException(403, "Faqat TXKU smena ustasi dalolatnomani yuborishi mumkin")

        act.status = ActStatus.PENDING_MASTER
        new_status = ActStatus.PENDING_MASTER.value

    # 2. APPROVE: 3 Bosqichli zanjir
    elif body.action == "approve":
        if act.status == ActStatus.APPROVED:
            raise HTTPException(400, "Bu dalolatnoma allaqachon yakuniy tasdiqlangan")

        # 1-BOSQICH: TNB ustasi tekshiruvi (PENDING_MASTER -> PENDING_CHIEF)
        if act.status == ActStatus.PENDING_MASTER:
            if current_user.role not in [UserRole.INSPECTOR, UserRole.MASTER, UserRole.ADMIN]:
                raise HTTPException(403, "Faqat TNB ustasi tasdiqlashi mumkin!")

            act.status = ActStatus.PENDING_CHIEF
            act.master_checked_by_id = current_user.id
            act.master_checked_at = now
            new_status = ActStatus.PENDING_CHIEF.value

        # 2-BOSQICH: ITChOB smena boshlig'i tasdig'i (PENDING_CHIEF -> PENDING_MANAGER)
        elif act.status in [ActStatus.PENDING_CHIEF, ActStatus.PENDING_TN]:
            if current_user.role not in [UserRole.CHIEF, UserRole.ADMIN]:
                raise HTTPException(403, "Faqat ITChOB bo'limi smena boshlig'i tasdiqlashi mumkin!")

            if body.tn_vehicle_inspection:
                act.tn_vehicle_inspection = body.tn_vehicle_inspection

            act.status = ActStatus.PENDING_MANAGER
            act.chief_approved_by_id = current_user.id
            act.chief_approved_at = now
            new_status = ActStatus.PENDING_MANAGER.value

        # 3-BOSQICH: Bosh muhandis yakuniy tasdig'i (PENDING_MANAGER -> APPROVED)
        elif act.status == ActStatus.PENDING_MANAGER:
            if current_user.role not in [UserRole.MANAGER, UserRole.ADMIN]:
                raise HTTPException(403, "Faqat Bosh muhandis (Mas'ul rahbar) tasdiqlashi mumkin!")

            act.status = ActStatus.APPROVED
            act.manager_approved_by_id = current_user.id
            act.manager_approved_at = now
            new_status = ActStatus.APPROVED.value

            # ✅ YAKUNIY TASDIQ: Texnikaning keyingi TXK moto-soat sikli suriladi
            machine = act.machine or db.get(Machine, act.machine_id)
            if machine:
                apply_txk_performed(
                    machine=machine,
                    txk_type=act.txk_type,
                    txk_hours=act.moto_hours or machine.moto_hours,
                    txk_date=act.act_date,
                )
        else:
            raise HTTPException(400, f"Ushbu holatda tasdiqlash mumkin emas ({act.status.value})")

    # 3. REJECT: Qaytarish
    elif body.action == "reject":
        if act.status == ActStatus.APPROVED:
            raise HTTPException(400, "Yakuniy tasdiqlangan dalolatnomani to'g'ridan-to'g'ri qaytarib bo'lmaydi")

        if act.status == ActStatus.PENDING_MASTER and current_user.role not in [UserRole.INSPECTOR, UserRole.MASTER, UserRole.ADMIN]:
            raise HTTPException(403, "Qaytarish huquqi faqat TNB ustasida mavjud")
        elif act.status in [ActStatus.PENDING_CHIEF, ActStatus.PENDING_TN] and current_user.role not in [UserRole.CHIEF, UserRole.ADMIN]:
            raise HTTPException(403, "Qaytarish huquqi faqat Smena boshlig'ida mavjud")
        elif act.status == ActStatus.PENDING_MANAGER and current_user.role not in [UserRole.MANAGER, UserRole.ADMIN]:
            raise HTTPException(403, "Qaytarish huquqi faqat Bosh muhandisda mavjud")
        elif act.status in [ActStatus.DRAFT, ActStatus.REJECTED]:
            raise HTTPException(400, "Bu holatdagi dalolatnomani qaytarib bo'lmaydi (u hali tekshiruvga yuborilmagan)")

        _validate_return_to(act.status, body.return_to)

        act.status = ActStatus.REJECTED
        act.rejected_by_id = current_user.id
        act.rejected_at = now
        act.rejection_reason = body.reason or "Kamchiliklar mavjud"

        if body.return_to:
            act.returned_to_status = body.return_to
            act.status = body.return_to
            new_status = body.return_to.value
        else:
            new_status = "rejected"

    # 4. REOPEN: Tasdiqlanganni qayta ochish (422 xatosi tuzatilgan)
    elif body.action == "reopen":
        if act.status != ActStatus.APPROVED:
            raise HTTPException(400, "Faqat tasdiqlangan dalolatnomani qayta ochish mumkin")

        if not getattr(current_user, "can_revise_approved_acts", False) and current_user.role != UserRole.ADMIN:
            raise HTTPException(403, "Sizda tasdiqlangan aktlarni qayta ochish huquqi yo'q")

        _validate_return_to(act.status, body.return_to)

        act.status = body.return_to or ActStatus.DRAFT
        act.revision_no += 1
        act.rejected_by_id = current_user.id
        act.rejected_at = now
        # ⚠️ 422 xatosini oldini olish uchun sabab bo'sh bo'lsa standart sabab yoziladi:
        act.rejection_reason = body.reason or "Bosh muhandis tomonidan qayta ko'rib chiqish uchun ochildi"
        new_status = act.status.value

    else:
        raise HTTPException(400, "Noto'g'ri amal")

    # Audit tarixi (TZ 3.11)
    db.add(ActHistory(
        act_id=act.id,
        action=action_name,
        user_name=current_user.full_name,
        user_id=current_user.id,
        revision_no=act.revision_no,
        old_status=old_status,
        new_status=new_status,
        reason=body.reason or (action_name if action_name != "reopen" else "Qayta ko'rib chiqish")
    ))

    db.commit()
    db.refresh(act)
    return _to_out(act)


# ══════════════════════════════════════════════════════════════
# 3. UPDATE_ACT: Qayta ishlashga qaytarilgan aktni tuzatish
# ══════════════════════════════════════════════════════════════
@router.patch("/{act_id}", response_model=ActOut)
def update_act(
    act_id: int,
    body: ActUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """REJECTED holatdagi dalolatnomani tahrirlash"""
    if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
        raise HTTPException(403, "Qaytarilgan dalolatnomani faqat TXKU smena ustasi tuzatadi")

    act =db.query(ActOfAcceptance).options(
        joinedload(ActOfAcceptance.items),
        joinedload(ActOfAcceptance.history)
    ).filter(ActOfAcceptance.id == act_id).first()

    if not act:
        raise HTTPException(404, "Dalolatnoma topilmadi")

    if act.status != ActStatus.REJECTED:
        raise HTTPException(400, "Faqat qaytarilgan dalolatnomani tahrirlash mumkin")

    if body.tn_vehicle_inspection is not None:
        act.tn_vehicle_inspection = body.tn_vehicle_inspection

    if body.is_final is not None:
        act.is_final = body.is_final

    if body.items:
        for item_edit in body.items:
            item = db.query(ActItem).filter(
                ActItem.id == item_edit.item_id,
                ActItem.act_id == act.id
            ).first()

            if not item:
                raise HTTPException(404, f"Item topilmadi: {item_edit.item_id}")

            label = _item_label(item.item_number, item.txk_type or act.txk_type, item.is_carryover)

            if item_edit.result is not None and item_edit.result != item.result:
                db.add(ActHistory(
                    act_id=act.id,
                    action="edited",
                    user_name=current_user.full_name,
                    user_id=current_user.id,
                    field_changed=f"item:{label}.result",
                    old_value=item.result.value,
                    new_value=item_edit.result.value,
                    reason=body.reason
                ))
                item.result = item_edit.result

            if item_edit.norm_hours is not None and item_edit.norm_hours != item.norm_hours:
                db.add(ActHistory(
                    act_id=act.id,
                    action="edited",
                    user_name=current_user.full_name,
                    user_id=current_user.id,
                    field_changed=f"item:{label}.norm_hours",
                    old_value=str(item.norm_hours),
                    new_value=str(item_edit.norm_hours),
                    reason=body.reason
                ))
                item.norm_hours = item_edit.norm_hours

            if item_edit.worker_id is not None and item_edit.worker_id != item.worker_id:
                db.add(ActHistory(
                    act_id=act.id,
                    action="edited",
                    user_name=current_user.full_name,
                    user_id=current_user.id,
                    field_changed=f"item:{label}.worker_id",
                    old_value=str(item.worker_id),
                    new_value=str(item_edit.worker_id),
                    reason=body.reason
                ))
                item.worker_id = item_edit.worker_id

    total_norm = sum(
        item.norm_hours for item in act.items
        if item.result == ActItemResult.PERFORMED
    )
    act.total_norm_hours = round(total_norm, 2)

    unperformed = [
        _item_label(item.item_number, item.txk_type or act.txk_type, item.is_carryover)
        for item in act.items
        if item.result == ActItemResult.NOT_PERFORMED
    ]
    act.unperformed_summary = _summary(unperformed)

    db.add(ActHistory(
        act_id=act.id,
        action="edited",
        user_name=current_user.full_name,
        user_id=current_user.id,
        reason=body.reason
    ))

    db.commit()
    db.refresh(act)
    return _to_out(act)


# ══════════════════════════════════════════════════════════════
# 4. GENERATE_SHIFT_ACTS_FORCE: Smena bo'yicha aktlarni xavfsiz shakllantirish
# ══════════════════════════════════════════════════════════════
@router.post("/generate-shift", response_model=list[ActListOut])
def generate_shift_acts_force(
    act_date: date = Query(...),
    shift_type: str = Query(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user),
):
    """
    Smenadagi texnikalar uchun dalolatnomalarni shakllantirish.
    Faqat barcha ishlari ko'rib chiqilgan rejalar uchun yaratiladi; qolganlari o'tkazib yuboriladi.
    """
    # Faqat TXKU smena ustasi yoki admin
    if current_user.role not in [UserRole.MASTER, UserRole.ADMIN]:
        raise HTTPException(403, "Faqat TXKU smena ustasi dalolatnoma shakllantira oladi!")

    try:
        st_enum = ShiftType(shift_type.lower())
    except ValueError:
        raise HTTPException(400, "shift_type 'day' yoki 'night' bo'lishi kerak")

    # ⚠️ Faqat tanlangan sana va smena rejalari (boshqa sanadagi rejalarga hech qachon tegmaydi)
    plans = db.query(MaintenancePlan).filter(
        MaintenancePlan.plan_date == act_date,
        MaintenancePlan.shift_type == st_enum,
        MaintenancePlan.status != PlanStatus.CANCELLED,
    ).order_by(MaintenancePlan.id).all()

    if not plans:
        raise HTTPException(404, "Bu sana va smena uchun TXK rejalari topilmadi")

    result_acts = []
    for plan in plans:
        try:
            act, _created = build_act_for_plan(db, plan, current_user)
        except ActNotReady:
            continue  # ishlari hali to'liq ko'rib chiqilmagan reja
        result_acts.append(act)

    db.commit()
    return [_to_list_out(a) for a in result_acts]
