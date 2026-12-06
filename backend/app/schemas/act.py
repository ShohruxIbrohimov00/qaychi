import datetime as dt
from typing import Literal

from pydantic import Field, model_validator

from app.models import ActItemResult, ActStatus, ShiftType
from app.schemas.common import ApproverOut, InModel, NonNegFloat, ORMModel, Reason

# Rad etilganda qaytarilishi mumkin bo'lgan bosqichlar
RETURNABLE = {
    ActStatus.DRAFT, ActStatus.PENDING_MASTER, ActStatus.PENDING_CHIEF,
    ActStatus.PENDING_TN, ActStatus.PENDING_MANAGER,
}


# ═══════ Kirish ═══════
class ActGenerate(InModel):
    """3.8: dalolatnoma tasdiqlangan ishlar asosida AVTOMATIK shakllanadi."""
    plan_id: int
    act_number: str | None = Field(default=None, min_length=3, max_length=50)   # bo'sh = avto
    is_final: bool | None = None       # bo'sh = service o'zi aniqlaydi (3.9: keyingi smenaga o'tadimi)


class ActAction(InModel):
    """
    submit  — DRAFT -> PENDING_MASTER
    approve — joriy bosqichni tasdiqlash (rolga mos: usta/smena boshlig'i/TN/mas'ul rahbar)
    reject  — qaytarish (sabab shart, 3.11)
    reopen  — TASDIQLANGAN aktni qayta ishlashga qaytarish (sabab shart; can_revise_approved_acts)
    """
    action: Literal["submit", "approve", "reject", "reopen"]
    reason: Reason | None = None
    return_to: ActStatus | None = None                 # reject/reopen: qaysi bosqichga qaytadi
    tn_vehicle_inspection: str | None = Field(default=None, max_length=2000)   # TN bosqichida (3.7-2)

    @model_validator(mode="after")
    def _check(self):
        if self.action in ("reject", "reopen") and not self.reason:
            raise ValueError("Dalolatnoma qaytarilganda sabab ko'rsatilishi shart (TZ 3.11)")
        if self.return_to is not None:
            if self.action not in ("reject", "reopen"):
                raise ValueError("return_to faqat reject/reopen uchun")
            if self.return_to not in RETURNABLE:
                raise ValueError("return_to: draft yoki pending_* bosqichlaridan biri bo'lishi kerak")
        if self.tn_vehicle_inspection and self.action != "approve":
            raise ValueError("tn_vehicle_inspection faqat approve uchun")
        return self


class ActItemEdit(InModel):
    item_id: int
    result: ActItemResult | None = None
    norm_hours: NonNegFloat | None = None
    worker_id: int | None = None

    @model_validator(mode="after")
    def _any(self):
        if self.result is None and self.norm_hours is None and self.worker_id is None:
            raise ValueError("Kamida bitta maydon o'zgartirilishi kerak")
        return self


class ActUpdate(InModel):
    """
    Qayta ishlashga qaytarilgan (REJECTED) aktni tuzatish (3.11).
    Har bir o'zgarish ActHistory ga (kim, qachon, eski/yangi qiymat, sabab) yoziladi.
    """
    reason: Reason
    tn_vehicle_inspection: str | None = Field(default=None, max_length=2000)
    is_final: bool | None = None
    items: list[ActItemEdit] = Field(default_factory=list)

    @model_validator(mode="after")
    def _any(self):
        if self.tn_vehicle_inspection is None and self.is_final is None and not self.items:
            raise ValueError("O'zgartirish berilmagan")
        return self


# ═══════ Chiqish ═══════
class ActItemOut(ORMModel):
    id: int
    act_id: int
    reglament_work_id: int | None = None
    txk_type: str = ""
    is_carryover: bool = False
    item_number: str
    work_name: str
    unit: str
    norm_hours: float
    result: ActItemResult
    worker_id: int | None = None
    worker_tabel_number: str | None = None
    worker_name: str | None = None
    sort_order: int


class ActHistoryOut(ORMModel):
    id: int
    act_id: int
    action: str
    user_id: int | None = None
    user_name: str
    revision_no: int = 0
    old_status: str | None = None
    new_status: str | None = None
    field_changed: str | None = None
    old_value: str | None = None
    new_value: str | None = None
    reason: str | None = None
    timestamp: dt.datetime


class ActListOut(ORMModel):
    id: int
    act_number: str
    act_date: dt.date
    shift_type: ShiftType
    plan_id: int
    shift_id: int | None = None
    brigade_id: int | None = None
    machine_id: int
    garage_number: str
    txk_type: str
    moto_hours: float
    workers_count: int
    total_norm_hours: float
    unperformed_summary: str | None = None      # "53, 54-punktlar bajarilmadi"
    tn_vehicle_inspection: str | None = None
    is_final: bool
    status: ActStatus
    revision_no: int
    creator_id: int | None = None
    master_checked_by_id: int | None = None
    master_checked_at: dt.datetime | None = None
    chief_approved_by_id: int | None = None
    chief_approved_at: dt.datetime | None = None
    tn_checked_by_id: int | None = None
    tn_checked_at: dt.datetime | None = None
    manager_approved_by_id: int | None = None
    manager_approved_at: dt.datetime | None = None
    rejected_by_id: int | None = None
    rejected_at: dt.datetime | None = None
    rejection_reason: str | None = None
    returned_to_status: ActStatus | None = None
    created_at: dt.datetime
    updated_at: dt.datetime
    # service to'ldiradi
    machine_model: str | None = None
    brigade_name: str | None = None
    creator_name: str | None = None
    unperformed_items: list[str] = []           # punkt raqamlari
    approvals: list[ApproverOut] = []


class ActOut(ActListOut):
    items: list[ActItemOut] = []
    history: list[ActHistoryOut] = []