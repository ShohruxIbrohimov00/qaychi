import datetime as dt
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

from app.core.html_sanitize import sanitize_html
from app.models import ShiftType, WorkStatus, WorkType
from app.schemas.common import InModel, NonNegFloat, ORMModel, Reason


class SafetyMeasureInfo(BaseModel):
    id: int
    code: str | None = None
    title: str
    description: str | None = None
    content: str | None = None
    hazard_group: int = 2  # 1-oddiy, 2-o'rtacha, 3-xavfli

    @field_validator("content", mode="after")
    @classmethod
    def _clean_content(cls, v):
        return sanitize_html(v)


# ═══════ Yaratish / biriktirish ═══════
class WorkOrderGenerate(InModel):
    """2.2: reja bo'yicha reglamentdan topshiriqlarni avtomatik shakllantirish."""
    plan_id: int
    item_numbers: list[str] | None = None  # None = reglamentdagi barcha punktlar


class WorkOrderCreate(InModel):
    """Reglamentda yo'q qo'shimcha ish. reglament_work_id bo'lsa nom/norma undan olinadi."""
    plan_id: int
    reglament_work_id: int | None = None
    item_number: str | None = Field(default=None, max_length=30)
    work_name: str | None = Field(default=None, max_length=300)
    work_type: WorkType | None = None
    norm_hours: NonNegFloat | None = None
    worker_id: int | None = None
    due_at: dt.datetime | None = None
    comment: str | None = None

    @model_validator(mode="after")
    def _source(self):
        if self.reglament_work_id is None and not (self.work_name and self.work_type):
            raise ValueError("reglament_work_id yoki (work_name va work_type) kerak")
        return self


class WorkOrderAssign(InModel):
    """3.4: usta ishni ishchining tabel raqamiga biriktiradi."""
    worker_id: int
    due_at: dt.datetime | None = None


class WorkOrderBulkAssign(InModel):
    order_ids: list[int] = Field(min_length=1)
    worker_id: int
    due_at: dt.datetime | None = None


# ═══════ Aqlli Auto-Assign (Oldingi TXK tajribasidan) ═══════
class WorkOrderAutoAssignFromHistoryIn(InModel):
    plan_id: int


class WorkOrderAutoAssignFromHistoryOut(BaseModel):
    assigned_count: int
    substituted_count: int
    unassigned_count: int
    message: str


class WorkOrderUpdate(InModel):
    """Norma, punkt, nom — snapshot, o'zgartirilmaydi."""
    comment: str | None = None
    due_at: dt.datetime | None = None


# ═══════ Holat o'tishlari ═══════
class WorkOrderAction(InModel):
    # decline — chilangar ishni bajara olmadi: sabab bilan USTAGA qaytaradi (usta qayta biriktiradi yoki bajarilmadi qiladi)
    action: Literal["start", "finish", "master_accept", "tn_accept", "reject", "skip", "decline"]
    comment: str | None = Field(default=None, max_length=1000)
    reason: Reason | None = None
    reason_id: int | None = None
    tn_inspection_result: str | None = Field(default=None, max_length=100)
    rfid_card: str | None = Field(default=None, max_length=64)

    @model_validator(mode="after")
    def _check(self):
        if self.action in ("reject", "skip", "decline") and not self.reason_id:
            raise ValueError("Sabab ro'yxatdan tanlanishi shart")
        if self.tn_inspection_result and self.action != "tn_accept":
            raise ValueError("tn_inspection_result faqat tn_accept uchun")
        return self


# ═══════ Chiqish ═══════
class WorkOrderOut(ORMModel):
    id: int
    order_number: str
    work_date: dt.date
    shift_type: ShiftType
    plan_id: int | None = None
    shift_id: int | None = None
    brigade_id: int | None = None
    machine_id: int
    garage_number: str
    txk_type: str
    reglament_work_id: int | None = None
    item_number: str | None = None
    work_name: str
    work_type: WorkType
    unit: str
    norm_hours: float
    worker_id: int | None = None
    worker_tabel_number: str | None = None
    assigned_by_id: int | None = None
    assigned_at: dt.datetime | None = None
    due_at: dt.datetime | None = None
    started_at: dt.datetime | None = None
    completed_at: dt.datetime | None = None
    status: WorkStatus
    checked_by_master_id: int | None = None
    checked_by_master_at: dt.datetime | None = None
    checked_by_tn_id: int | None = None
    checked_by_tn_at: dt.datetime | None = None
    tn_inspection_result: str | None = None
    rejection_reason: str | None = None
    rejection_count: int = 0
    approved_at: dt.datetime | None = None
    comment: str | None = None
    act_id: int | None = None
    created_at: dt.datetime
    machine_model: str | None = None
    worker_name: str | None = None
    assigned_by_name: str | None = None
    checked_by_master_name: str | None = None
    checked_by_tn_name: str | None = None
    is_overdue: bool = False
    safety_measure: SafetyMeasureInfo | None = None
    carryover_id: int | None = None
    is_carryover: bool = False
    reason_id: int | None = None
    # Oxirgi tanlangan sabab (ro'yxatdan) — kim tomonidan: worker / master / tn
    reason_name: str | None = None
    reason_category: str | None = None
    reason_kind: str | None = None
    # Topshiriq bo'yicha BARCHA sababli hodisalar (qaytarishlar, bajarilmadi) — faqat ?with_reasons=true da
    reason_events: list["ReasonEventOut"] = []


class ReasonEventOut(BaseModel):
    action: str                       # reject / skip / ...
    category: str | None = None       # worker / master / tn
    kind: str | None = None           # rejected / not_done
    reason_id: int | None = None
    reason_name: str | None = None    # ro'yxatdagi sabab nomi
    text: str | None = None           # to'liq matn (izoh bilan)
    user_name: str | None = None
    timestamp: dt.datetime | None = None


WorkOrderOut.model_rebuild()


class WorkOrderHistoryOut(ORMModel):
    id: int
    order_id: int
    action: str
    user_id: int | None = None
    user_name: str
    old_status: str | None = None
    new_status: str | None = None
    field_changed: str | None = None
    old_value: str | None = None
    new_value: str | None = None
    reason: str | None = None
    timestamp: dt.datetime


class WorkerCabinetOut(BaseModel):
    new_orders: list[WorkOrderOut]
    in_progress: list[WorkOrderOut]
    completed: list[WorkOrderOut]
    rejected: list[WorkOrderOut]


# ═══════ GURUHLI AMAL (START / FINISH) VA YO'RIQNOMA SXEMALARI ═══════
class WorkOrderBatchAction(InModel):
    order_ids: list[int] = Field(min_length=1)
    action: Literal["start", "finish", "master_accept", "tn_accept", "decline"]
    rfid_card: str | None = Field(default=None, max_length=64)
    tn_inspection_result: str | None = Field(default=None, max_length=100)
    reason_id: int | None = None                               # decline uchun majburiy (chilangar sababi)
    comment: str | None = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def _check(self):
        if self.action == "decline" and not self.reason_id:
            raise ValueError("Sabab ro'yxatdan tanlanishi shart")
        return self


class BriefingItemOut(BaseModel):
    hazard_group: int
    measure_id: int
    measure_code: str | None = None
    measure_title: str
    measure_description: str | None = None
    measure_content: str | None = None
    work_ids: list[int]
    work_names: list[str]

    @field_validator("measure_content", mode="after")
    @classmethod
    def _clean_content(cls, v):
        return sanitize_html(v)


class WorkOrderCardIn(InModel):
    rfid_card: str = Field(min_length=1, max_length=64)


class WorkOrderCardOut(BaseModel):
    worker_id: int
    full_name: str
    tabel_number: str | None = None


class WorkOrderBriefingResolveIn(InModel):
    order_ids: list[int] = Field(min_length=1)


class WorkOrderBriefingResolveOut(BaseModel):
    items: list[BriefingItemOut]  # 3 -> 2 -> 1 tartibida
    already_briefed_count: int = 0