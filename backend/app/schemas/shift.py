import datetime as dt

from pydantic import BaseModel, Field, model_validator

from app.models import ShiftStatus, ShiftType
from app.schemas.common import InModel, ORMModel
from app.schemas.shift_roster import RosterEntryIn, ShiftRosterOut


class ShiftOpen(InModel):
    """3.2-1: usta smena xodimlari ma'lumotlarini belgilab smenani ochadi."""
    shift_date: dt.date                 # smena BOSHLANGAN sana (tungi smena uchun ham)
    shift_type: ShiftType
    brigade_id: int
    planned_end_at: dt.datetime | None = None
    notes: str | None = None
    roster: list[RosterEntryIn] = Field(min_length=1)

    @model_validator(mode="after")
    def _unique_workers(self):
        ids = [r.worker_id for r in self.roster]
        if len(ids) != len(set(ids)):
            raise ValueError("Bir ishchi smena tarkibida ikki marta kelgan")
        if not any(r.is_present for r in self.roster):
            raise ValueError("Smenada kamida bitta ishchi bo'lishi kerak")
        return self


class ShiftClose(InModel):
    notes: str | None = None


class ShiftOut(ORMModel):
    id: int
    shift_date: dt.date
    shift_type: ShiftType
    brigade_id: int
    master_id: int | None = None
    status: ShiftStatus
    opened_at: dt.datetime | None = None
    closed_at: dt.datetime | None = None
    planned_end_at: dt.datetime | None = None
    notes: str | None = None
    created_at: dt.datetime
    present_workers_count: int = 0       # model property
    brigade_name: str | None = None      # service
    master_name: str | None = None       # service
    roster: list[ShiftRosterOut] = []


class ShiftCloseOut(BaseModel):
    shift: ShiftOut
    act_ids: list[int]                   # smena yopilganda shakllangan dalolatnomalar