import datetime as dt
from typing import Literal
from pydantic import Field, field_validator
from app.core.html_sanitize import sanitize_html
from app.schemas.common import InModel, ORMModel

HazardGroup = Literal[1, 2, 3]


class _SafeContentMixin:
    """content maydonidagi HTML har doim tozalanadi (kirishda ham, chiqishda ham)."""

    @field_validator("content", mode="after", check_fields=False)
    @classmethod
    def _clean_content(cls, v):
        return sanitize_html(v)


# ═══════════════ QOIDA YARATISH ═══════════════
class SafetyMeasureCreate(_SafeContentMixin, InModel):
    code: str | None = Field(default=None, max_length=50, description="Qoida kodi, masalan 'XQ-01'")
    title: str = Field(min_length=3, max_length=300, description="Qoida nomi")
    description: str | None = Field(default=None, max_length=500, description="Qisqacha mazmun")
    content: str = Field(min_length=5, description="Batafsil xavfsizlik qoidalari va punktlari")
    hazard_group: HazardGroup = Field(default=2, description="1-oddiy, 2-o'rtacha, 3-xavfli")


# ═══════════════ QOIDANI TAHRIRLASH ═══════════════
class SafetyMeasureUpdate(_SafeContentMixin, InModel):
    code: str | None = Field(default=None, max_length=50)
    title: str | None = Field(default=None, min_length=3, max_length=300)
    description: str | None = None
    content: str | None = Field(default=None, min_length=5)
    hazard_group: HazardGroup | None = None
    is_active: bool | None = None


# ═══════════════ IXCHAM CHIQISH (Reglament ishlari va Dropdown uchun) ═══════════════
class SafetyMeasureShortOut(ORMModel):
    id: int
    code: str | None = None
    title: str
    description: str | None = None
    hazard_group: int


# ═══════════════ TO'LIQ CHIQISH (Batafsil ma'lumotlar bilan) ═══════════════
class SafetyMeasureOut(_SafeContentMixin, ORMModel):
    id: int
    code: str | None = None
    title: str
    description: str | None = None
    content: str
    hazard_group: int
    is_active: bool
    created_by_id: int | None = None
    created_at: dt.datetime
    updated_at: dt.datetime


# ═══════════════ BIR NECHTA ISHNI BIRDAN BOSHLASH: KERAKLI INSTRUKTAJLAR ═══════════════
class BriefingResolveIn(InModel):
    work_ids: list[int] = Field(min_length=1, max_length=30, description="Tanlangan reglament ish IDlari")


class BriefingItemOut(ORMModel):
    hazard_group: int
    measure: SafetyMeasureOut
    work_ids: list[int]          # bu instruktaj qaysi ishlarni qoplaydi
    work_names: list[str]


class BriefingResolveOut(ORMModel):
    items: list[BriefingItemOut]  # tartib: 3 → 2 → 1
    skipped_work_ids: list[int]   # qoidasi biriktirilmagan ishlar