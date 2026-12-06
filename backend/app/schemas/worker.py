import datetime as dt

from pydantic import BaseModel, Field, model_validator

from app.models import ShiftPattern, ShiftType, UserRole, WorkStatus
from app.schemas.common import InModel, ORMModel


class _AccountMixin(InModel):
    """Xodimga tizimga kirish akkaunti. username va password birga beriladi."""
    username: str | None = Field(default=None, min_length=3, max_length=50)
    password: str | None = Field(default=None, min_length=6, max_length=128)
    system_role: UserRole | None = None


class WorkerCreate(_AccountMixin):
    tabel_number: str = Field(min_length=2, max_length=50)
    full_name: str = Field(min_length=2, max_length=120)
    profession: str = Field(max_length=120)
    
    # ✅ RFID Karta UID kodi
    rfid_card: str | None = Field(default=None, max_length=64)

    position: str | None = Field(default=None, max_length=120)
    department: str | None = Field(default=None, max_length=120)
    rank: int = Field(default=3, ge=1, le=20)
    shift_pattern: ShiftPattern = ShiftPattern.FIVE_DAY
    shift_start_date: dt.date | None = None
    brigade_id: int | None = None
    is_field_worker: bool = True          # True = topshiriq oladi, False = usta/boshliq
    user_id: int | None = None            # mavjud akkauntga ulash uchun
    system_role: UserRole | None = UserRole.WORKER

    @model_validator(mode="after")
    def _account(self):
        if bool(self.username) != bool(self.password):
            raise ValueError("username va password birga berilishi kerak")
        if self.user_id and self.username:
            raise ValueError("user_id yoki username/password — bittasini bering")
        return self


class WorkerUpdate(_AccountMixin):
    tabel_number: str | None = Field(default=None, min_length=2, max_length=50)
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    profession: str | None = Field(default=None, max_length=120)
    
    # ✅ RFID Karta UID kodi
    rfid_card: str | None = Field(default=None, max_length=64)

    position: str | None = Field(default=None, max_length=120)
    department: str | None = Field(default=None, max_length=120)
    rank: int | None = Field(default=None, ge=1, le=20)
    shift_pattern: ShiftPattern | None = None
    shift_start_date: dt.date | None = None
    brigade_id: int | None = None
    is_field_worker: bool | None = None
    is_active: bool | None = None
    user_id: int | None = None


class WorkerOut(ORMModel):
    id: int
    tabel_number: str
    full_name: str
    profession: str
    
    # ✅ Chiqishda RFID karta ko'rinishi
    rfid_card: str | None = None

    position: str | None = None
    department: str | None = None
    rank: int
    shift_pattern: ShiftPattern
    shift_start_date: dt.date | None = None
    brigade_id: int | None = None
    user_id: int | None = None
    is_field_worker: bool = True
    is_active: bool
    created_at: dt.datetime
    brigade_name: str | None = None       # service to'ldiradi
    username: str | None = None           # service to'ldiradi
    system_role: str | None = None        # service to'ldiradi


# ── 3.17: ishchining elektron ish tarixi ──
class WorkerHistoryItemOut(BaseModel):
    work_order_id: int
    work_date: dt.date
    shift_type: ShiftType
    garage_number: str
    txk_type: str
    item_number: str | None = None
    work_name: str
    norm_hours: float
    status: WorkStatus
    rejection_count: int = 0
    rejection_reason: str | None = None


class WorkerHistoryOut(BaseModel):
    worker_id: int
    tabel_number: str
    full_name: str
    shifts_count: int
    machines: list[str]                     # garaj raqamlari
    total_norm_hours: float                 # faqat tasdiqlangan ishlardan
    items: list[WorkerHistoryItemOut]