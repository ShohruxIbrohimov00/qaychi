import datetime as dt
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.models import PlanStatus, ShiftType
from app.schemas.common import InModel, NonNegFloat, ORMModel, Reason, TxkType
from app.schemas.consumable import ConsumableOut


class MaintenancePlanCreate(InModel):
    plan_date: dt.date
    shift_type: ShiftType
    machine_id: int
    txk_type: TxkType
    moto_hours: NonNegFloat | None = None      # bo'sh bo'lsa — mashinaning joriy moto-soati
    continued_from_id: int | None = None       # TXK oldingi smenadan davom etsa
    notes: str | None = None


class PlanItemIn(InModel):
    machine_id: int
    txk_type: TxkType
    notes: str | None = None


class MaintenancePlanBulkCreate(InModel):
    """3.1: kunlik TXK ro'yxatini bir yo'la shakllantirish."""
    plan_date: dt.date
    shift_type: ShiftType
    items: list[PlanItemIn] = Field(min_length=1)
    # True — rejalar darhol tasdiqlanadi (monitoringdan yuborish): hammasi yoki hech biri
    confirm: bool = False

    @model_validator(mode="after")
    def _unique(self):
        ids = [i.machine_id for i in self.items]
        if len(ids) != len(set(ids)):
            raise ValueError("Ro'yxatda bitta texnika ikki marta kelgan")
        return self


class MaintenancePlanUpdate(InModel):
    """Faqat PLANNED holatda. Holat o'tishlari — MaintenancePlanAction orqali."""
    txk_type: TxkType | None = None
    moto_hours: NonNegFloat | None = None
    notes: str | None = None


class MaintenancePlanAction(InModel):
    action: Literal["confirm", "accept", "cancel", "complete"]    # muhandis / usta / bekor qilish / TXK dan chiqarish
    reason: str | None = None
    reason_id: int | None = None
    # complete: keyingi TXK ga O'TKAZILMAYDIGAN (usta belgini olib tashlagan) topshiriqlar.
    # Ro'yxatda yo'q har bir bajarilmagan ish sukut bo'yicha qarzga (qoldirilgan) o'tadi.
    no_carry_ids: list[int] = Field(default_factory=list)

    @model_validator(mode="after")
    def _validate_action_reason(self):
        # 1. Bekor qilishda (cancel) sabab MAJBURIY
        if self.action == "cancel":
            if not self.reason or not self.reason.strip():
                raise ValueError("Bekor qilish sababi shart")

        # 2. Agar bo'sh probellar kelgan bo'lsa, tozalaymiz
        if self.reason is not None:
            self.reason = self.reason.strip() or None

        return self


class MaintenancePlanOut(ORMModel):
    id: int
    plan_date: dt.date
    shift_type: ShiftType
    machine_id: int
    txk_type: str
    moto_hours: float
    status: PlanStatus
    engineer_id: int | None = None
    confirmed_at: dt.datetime | None = None
    master_id: int | None = None
    accepted_at: dt.datetime | None = None
    continued_from_id: int | None = None
    notes: str | None = None
    created_at: dt.datetime
    garage_number: str | None = None          
    machine_model: str | None = None
    engineer_name: str | None = None
    master_name: str | None = None
    work_orders_count: int = 0
    act_id: int | None = None
    brigade_name: str | None = None    
    brigade_id: int | None = None  


class MaintenancePlanAcceptOut(BaseModel):
    """Usta rejani qabul qilganda reglamentdan avtomatik topshiriqlar shakllanadi (2.2)."""
    plan: MaintenancePlanOut
    generated_orders: int


# ── 3.1: Texnik bo'lim muhandisi kabineti ──
class MachineTxkDueOut(BaseModel):
    machine_id: int
    garage_number: str
    model: str
    moto_hours: float
    last_txk_hours: float | None = None
    last_txk_date: dt.date | None = None
    last_txk_type: str | None = None
    next_txk_hours: float | None = None
    next_txk_type: str | None = None
    hours_left: float | None = None            # manfiy = muddati o'tgan
    plan_id: int | None = None
    plan_status: PlanStatus | None = None
    plan_date: dt.date | None = None
    plan_shift_type: ShiftType | None = None
    consumables: list[ConsumableOut] = []      # filtr va moylash mahsulotlari (3.1-8)


class EngineerCabinetOut(BaseModel):
    today: list[MachineTxkDueOut]              # bugun TXKga tushishi lozim
    upcoming: list[MachineTxkDueOut]           # keyingi smenalarda
    overdue: list[MachineTxkDueOut]            # muddati o'tgan