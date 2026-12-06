import datetime as dt

from pydantic import BaseModel, Field, field_validator, model_validator

from app.models import ActStatus, MachineStatus, ShiftType
from app.schemas.common import ApproverOut, InModel, NonNegFloat, ORMModel, Page


# ═══════════════ MASHINA YARATISH ═══════════════
class MachineCreate(InModel):
    garage_number: str = Field(min_length=1, max_length=20)
    manufacturer: str = Field(min_length=1, max_length=80)
    model: str = Field(min_length=1, max_length=80)
    location: str = Field(default="Markaziy kon", max_length=80)
    moto_hours: NonNegFloat = 0.0                 # Boshlang'ich moto-soat
    cycle_start_hours: NonNegFloat | None = 0.0   # Boshlang'ich sikl bazasi (odatda 0.0)
    last_txk_hours: NonNegFloat | None = None
    last_txk_date: dt.date | None = None
    last_txk_type: str | None = Field(default=None, max_length=50)
    next_txk_hours: NonNegFloat | None = None
    next_txk_type: str | None = Field(default=None, max_length=50)
    status: MachineStatus = MachineStatus.OPERATION
    reglament_id: int | None = None
    group: str | None = Field(default=None, max_length=50)
    machine_type: str | None = Field(default=None, max_length=50)
    year: int | None = Field(default=None, ge=1950, le=2100)

    @field_validator("moto_hours", mode="before")
    @classmethod
    def _empty_moto(cls, v):
        # Formada moto-soat bo'sh qoldirilsa "" keladi — boshlang'ich 0 deb olinadi
        return 0.0 if v is None or (isinstance(v, str) and not v.strip()) else v

    @model_validator(mode="after")
    def _txk_order(self):
        if (
            self.last_txk_hours is not None and self.next_txk_hours is not None
            and self.next_txk_hours < self.last_txk_hours
        ):
            raise ValueError("Keyingi TXK moto-soati oxirgisidan kichik bo'lmasligi kerak")
        return self


# ═══════════════ MASHINANI TAHRIRLASH ═══════════════
class MachineUpdate(InModel):
    """
    moto_hours va TXK sikli (oxirgi/keyingi TXK, sikl boshlanishi) bu yerda YO'Q:
      * moto-soat — taksirovka sinxronizatsiyasi / MotoHoursReading orqali;
      * sikl — faqat app/services/txk_cycle.py orqali (TXK dan chiqarish, akt tasdig'i,
        Motochas nazoratidagi moslash: POST /api/machines/{id}/calibrate).
    """
    garage_number: str | None = Field(default=None, min_length=1, max_length=20)
    manufacturer: str | None = Field(default=None, max_length=80)
    model: str | None = Field(default=None, max_length=80)
    location: str | None = Field(default=None, max_length=80)
    status: MachineStatus | None = None
    reglament_id: int | None = None
    group: str | None = Field(default=None, max_length=50)
    machine_type: str | None = Field(default=None, max_length=50)
    year: int | None = Field(default=None, ge=1950, le=2100)
    is_active: bool | None = None


# ═══════════════ TXK SIKLINI MOSLASH (Motochas nazorati) ═══════════════
class MachineCalibrate(InModel):
    """
    "Oxirgi TXK shu moto-soatda bajarilgan". txk_type ko'rsatilmasa — hisoblagich nuqtasidan
    avtomatik aniqlanadi. hours bo'sh bo'lsa — moslash bekor qilinadi.
    """
    hours: NonNegFloat | None = None
    txk_type: str | None = Field(default=None, max_length=50)
    date: dt.date | None = None


class TxkScheduleItem(BaseModel):
    hour: int
    txk_type: str


# ═══════════════ MASHINA CHIQISH SXEMASI (RESPONSES) ═══════════════
class MachineOut(ORMModel):
    id: int
    garage_number: str
    manufacturer: str
    model: str
    location: str
    moto_hours: float
    moto_hours_updated_at: dt.datetime | None = None

    # ✅ SIKL MA'LUMOTLARI:
    # cycle_start_hours: sikl boshlangan mutlaq soat
    # cycle_progress_hours: joriy siklda yurilgan soat (masalan: 1750 m/ch)
    # reglament_cycle_hours: reglamentdagi umumiy sikl (masalan: 4000 m/ch)
    cycle_start_hours: float | None = 0.0
    cycle_progress_hours: float = 0.0
    reglament_cycle_hours: int | None = None
    cycle_max: int = 1000                 # jadvaldagi eng katta TXK (reglament bo'lmasa 1000)
    txk_schedule: list[TxkScheduleItem] = []   # reglament TXK jadvali (soat -> tur)
    last_txk_point: int | None = None     # oxirgi TXK qaysi hisoblagich nuqtasiga tegishli

    # Hozir rejalashtirilishi kerak bo'lgan TXK (bir nechta nuqta o'tkazib yuborilgan bo'lsa — eng to'liqi)
    due_txk_hours: float | None = None
    due_txk_type: str | None = None
    txk_overdue_by: float = 0.0           # birinchi o'tkazib yuborilgan nuqtadan beri, m/ch
    next_txk_is_forecast: bool = False    # oxirgi TXK kiritilmagan — hisoblagich bo'yicha taxmin

    last_txk_hours: float | None = None
    last_txk_date: dt.date | None = None
    last_txk_type: str | None = None
    next_txk_hours: float | None = None
    next_txk_type: str | None = None

    last_txk_entry_at: dt.datetime | None = None  
    last_txk_exit_at: dt.datetime | None = None 

    status: MachineStatus
    reglament_id: int | None = None
    group: str | None = None
    machine_type: str | None = None
    year: int | None = None
    is_active: bool
    created_at: dt.datetime
    updated_at: dt.datetime

    # Model property'lari
    display_name: str
    is_txk_overdue: bool
    hours_to_next_txk: float | None = None
    open_carryovers_count: int = 0


PagedMachinesOut = Page[MachineOut]


class MachineStatsOut(BaseModel):
    total: int
    operation: int
    waiting_txk: int
    in_txk: int
    repair: int
    inactive: int
    txk_overdue: int


# ═══════════════ MOTO-SOAT KO'RSATKICHLARI ═══════════════
class MotoHoursReadingCreate(InModel):
    reading_date: dt.date | None = None     # bo'sh bo'lsa — bugun
    hours: NonNegFloat
    note: str | None = Field(default=None, max_length=255)


class MotoHoursBulkItem(InModel):
    machine_id: int
    hours: NonNegFloat


class MotoHoursBulkCreate(InModel):
    reading_date: dt.date | None = None
    readings: list[MotoHoursBulkItem] = Field(min_length=1)

    @model_validator(mode="after")
    def _unique(self):
        ids = [r.machine_id for r in self.readings]
        if len(ids) != len(set(ids)):
            raise ValueError("Bir mashina ro'yxatda ikki marta kelgan")
        return self


class MotoHoursReadingOut(ORMModel):
    id: int
    machine_id: int
    reading_date: dt.date
    hours: float
    note: str | None = None
    recorded_by_id: int | None = None
    created_at: dt.datetime


# ═══════════════ MASHINA TXK TARIXI ═══════════════
class MachineTxkHistoryItemOut(BaseModel):
    act_id: int
    act_number: str
    act_date: dt.date
    shift_type: ShiftType
    txk_type: str
    moto_hours: float
    status: ActStatus
    is_final: bool
    items_performed: int
    unperformed_summary: str | None = None
    workers: list[str]
    total_norm_hours: float
    approvers: list[ApproverOut]


class MachineTxkHistoryOut(BaseModel):
    machine_id: int
    garage_number: str
    display_name: str
    history: list[MachineTxkHistoryItemOut]