import datetime as dt
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.models import BonusSource, MonthlyReportStatus, ShiftType
from app.schemas.common import InModel, NonNegFloat, ORMModel, Reason


# ═══════ Mukofot qoidasi (3.15). Hozir MANUAL; formula keyinroq. ═══════
class BonusSchemeCreate(InModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = None
    source: BonusSource = BonusSource.MANUAL
    formula: str | None = None
    parameters: dict | None = None
    valid_from: dt.date | None = None
    valid_to: dt.date | None = None
    is_active: bool = True

    @model_validator(mode="after")
    def _check(self):
        if self.source == BonusSource.FORMULA and not self.formula:
            raise ValueError("source=formula bo'lsa formula kiritilishi shart")
        if self.valid_from and self.valid_to and self.valid_to < self.valid_from:
            raise ValueError("valid_to valid_from dan oldin bo'lishi mumkin emas")
        return self


class BonusSchemeUpdate(InModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = None
    source: BonusSource | None = None
    formula: str | None = None
    parameters: dict | None = None
    valid_from: dt.date | None = None
    valid_to: dt.date | None = None
    is_active: bool | None = None


class BonusSchemeOut(ORMModel):
    id: int
    name: str
    description: str | None = None
    source: BonusSource
    formula: str | None = None
    parameters: dict | None = None
    valid_from: dt.date | None = None
    valid_to: dt.date | None = None
    is_active: bool
    created_at: dt.datetime


# ═══════ Brigada oylik hisoboti (3.14) ═══════
class MonthlyReportGenerate(InModel):
    """Tasdiqlangan dalolatnomalardan smena qatorlari va jami me'yor-soat shakllanadi."""
    year: int = Field(ge=2000, le=2100)
    month: int = Field(ge=1, le=12)
    brigade_id: int
    keep_manual: bool = True        # qayta hisoblaganda qo'lda kiritilgan qiymatlar saqlansinmi


class MonthlyReportUpdate(InModel):
    """Mukofot ko'rsatkichlari hozircha QO'LDA kiritiladi."""
    plan_norm_hours: NonNegFloat | None = None
    coefficient: NonNegFloat | None = None
    bonus_percentage: NonNegFloat | None = None
    total_bonus_amount: NonNegFloat | None = None
    bonus_scheme_id: int | None = None
    comment: str | None = None


class MonthlyReportShiftRowUpdate(InModel):
    workers_count: int | None = Field(default=None, ge=0)
    bonus_amount: NonNegFloat | None = None
    note: str | None = Field(default=None, max_length=255)


class MonthlyWorkerSummaryUpdate(InModel):
    bonus_amount: NonNegFloat | None = None


class MonthlyReportAction(InModel):
    action: Literal["approve", "reopen"]
    comment: Reason | None = None

    @model_validator(mode="after")
    def _reopen_reason(self):
        if self.action == "reopen" and not self.comment:
            raise ValueError("Qayta ochish sababi shart")
        return self


class MonthlyReportShiftRowOut(ORMModel):
    id: int
    report_id: int
    shift_id: int | None = None
    shift_date: dt.date
    shift_type: ShiftType
    workers_count: int
    norm_hours: float
    bonus_amount: float | None = None
    is_manual_override: bool
    note: str | None = None


class MonthlyWorkerSummaryOut(ORMModel):
    id: int
    report_id: int
    worker_id: int
    tabel_number: str
    full_name: str
    shifts_count: int
    machines_count: int
    items_count: int
    norm_hours: float
    bonus_amount: float | None = None


class MonthlyBrigadeReportListOut(ORMModel):
    id: int
    year: int
    month: int
    brigade_id: int
    avg_workers_count: float
    total_norm_hours: float
    plan_norm_hours: float | None = None
    completion_percentage: float | None = None
    bonus_source: BonusSource
    bonus_scheme_id: int | None = None
    coefficient: float | None = None
    bonus_percentage: float | None = None
    total_bonus_amount: float | None = None
    status: MonthlyReportStatus
    calculated_by_id: int | None = None
    calculated_at: dt.datetime | None = None
    approved_by_id: int | None = None
    approved_at: dt.datetime | None = None
    comment: str | None = None
    created_at: dt.datetime
    updated_at: dt.datetime
    brigade_name: str | None = None      # service


class MonthlyBrigadeReportOut(MonthlyBrigadeReportListOut):
    shift_rows: list[MonthlyReportShiftRowOut] = []
    worker_rows: list[MonthlyWorkerSummaryOut] = []


# ═══════ 3.13: ishchi bo'yicha oylik hisobot (jonli) ═══════
class WorkerWorkLineOut(BaseModel):
    work_date: dt.date
    shift_type: ShiftType
    garage_number: str
    item_number: str | None = None
    work_name: str
    norm_hours: float


class WorkerMonthlyReportOut(BaseModel):
    worker_id: int
    tabel_number: str
    full_name: str
    profession: str
    year: int
    month: int
    shifts_count: int
    machines: list[str]
    items_count: int
    total_norm_hours: float
    works: list[WorkerWorkLineOut]