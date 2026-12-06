"""
Umumiy sxemalar.

Qoidalar:
  * Kirish (Create/Update/Action) sxemalari InModel dan — matnlar avtomatik strip qilinadi.
  * Chiqish (Out) sxemalari ORMModel dan (from_attributes) va ALOHIDA yoziladi: kirish
    validatorlari eski ma'lumotni o'qishda xato bermasligi uchun.
  * Barcha datetime — naive UTC (models.py bilan bir xil).
"""

import datetime as dt
import math
from typing import Annotated, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")

TxkType = Annotated[str, Field(min_length=1, max_length=50)]
NonNegFloat = Annotated[float, Field(ge=0)]
Reason = Annotated[str, Field(min_length=3, max_length=1000)]


class InModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Msg(BaseModel):
    detail: str


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    pages: int

    @classmethod
    def build(cls, items: list, total: int, page: int, page_size: int) -> "Page":
        return cls(
            items=items, total=total, page=page, page_size=page_size,
            pages=max(1, math.ceil(total / page_size)) if page_size else 1,
        )


class ApproverOut(BaseModel):
    """Tasdiqlash zanjiridagi bitta qadam (dalolatnoma, transport tarixi)."""
    step: str                      # master / chief / tn / manager
    user_id: int | None = None
    user_name: str | None = None
    at: dt.datetime | None = None