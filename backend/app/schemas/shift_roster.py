import datetime as dt

from pydantic import Field, model_validator

from app.schemas.common import InModel, ORMModel


class RosterEntryIn(InModel):
    """Smena tarkibidagi bitta ishchi (3.2-1)."""
    worker_id: int
    is_present: bool = True
    absence_reason: str | None = Field(default=None, max_length=255)
    replacement_worker_id: int | None = None

    @model_validator(mode="after")
    def _absence(self):
        if not self.is_present:
            if not self.absence_reason or len(self.absence_reason) < 3:
                raise ValueError("Kelmagan ishchi uchun sabab ko'rsatilishi shart")
        elif self.absence_reason or self.replacement_worker_id:
            raise ValueError("Sabab/almashtiruvchi faqat kelmagan ishchi uchun")
        return self


class ShiftRosterCreate(RosterEntryIn):
    shift_id: int


class ShiftRosterAbsence(InModel):
    absence_reason: str = Field(min_length=3, max_length=255)
    replacement_worker_id: int | None = None


class ShiftRosterOut(ORMModel):
    id: int
    shift_id: int
    worker_id: int
    brigade_id: int | None = None
    tabel_number: str
    is_present: bool
    absence_reason: str | None = None
    replacement_worker_id: int | None = None
    created_at: dt.datetime
    worker_name: str | None = None                # service to'ldiradi
    worker_profession: str | None = None
    replacement_worker_name: str | None = None