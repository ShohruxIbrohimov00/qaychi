# app/schemas/reason.py
import datetime as dt

from pydantic import Field

from app.models import ReasonCategory, ReasonKind
from app.schemas.common import InModel, ORMModel


class WorkReasonCreate(InModel):
    category: ReasonCategory
    kind: ReasonKind
    name: str = Field(min_length=2, max_length=200)
    sort_order: int = 0          # 0 = ro'yxat oxiriga qo'shiladi


class WorkReasonUpdate(InModel):
    """Kategoriya va tur o'zgartirilmaydi (tarix uchun)."""
    name: str | None = Field(default=None, min_length=2, max_length=200)
    sort_order: int | None = None
    is_active: bool | None = None


class WorkReasonOut(ORMModel):
    id: int
    category: ReasonCategory
    kind: ReasonKind
    name: str
    sort_order: int
    is_active: bool
    created_at: dt.datetime
    updated_at: dt.datetime