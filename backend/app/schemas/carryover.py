import datetime as dt
from pydantic import BaseModel, ConfigDict

from app.models import CarryoverStatus, WorkType
from app.schemas.common import InModel, Reason


class MachineCarryoverOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    machine_id: int
    reglament_work_id: int | None = None
    source_work_order_id: int | None = None
    source_act_id: int | None = None
    origin_txk_type: str

    item_number: str | None = None
    work_name: str
    work_type: WorkType
    unit: str
    norm_hours: float

    status: CarryoverStatus
    times_carried: int
    reason: str | None = None
    closed_at: dt.datetime | None = None
    created_at: dt.datetime
    updated_at: dt.datetime


class CarryoverCancel(InModel):
    """Muhandis qarzni qo'lda bekor qilganda (sabab majburiy)."""
    reason: Reason