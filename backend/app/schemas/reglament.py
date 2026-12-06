import datetime as dt
from pydantic import BaseModel, Field, model_validator

from app.models import SectionType, WorkType
from app.schemas.common import InModel, NonNegFloat, ORMModel, TxkType
from app.schemas.safety_measure import SafetyMeasureShortOut


# ═══════════════ EHTIYOT QISM ═══════════════
class PartItemCreate(InModel):
    id: int | None = None
    consumable_id: int | None = None      # katalogdagi qism (ehtiyot qismlar sahifasi)
    name: str = Field(min_length=1, max_length=200)
    part_number: str | None = Field(default=None, max_length=50)
    quantity: float = Field(default=1.0, gt=0)
    unit: str = Field(default="dona", max_length=20)


class PartItemOut(ORMModel):
    id: int
    work_id: int
    consumable_id: int | None = None
    name: str
    part_number: str | None = None
    quantity: float
    unit: str


# ═══════════════ ISH / PUNKT ═══════════════
class ReglamentWorkCreate(InModel):
    item_number: str = Field(min_length=1, max_length=30, description="Punkt raqami, masalan '53'")
    name: str = Field(min_length=2, max_length=300)
    work_type: WorkType
    unit: str = Field(default="soat", max_length=30)
    norm_hours: NonNegFloat = 0.0
    description: str | None = None
    reference_page: str | None = Field(default=None, max_length=30)
    sort_order: int = 0
    parts: list[PartItemCreate] = Field(default_factory=list)

    # ✅ YANGI: Biriktirilayotgan xavfsizlik qoidasi ID si (ixtiyoriy)
    safety_measure_id: int | None = Field(default=None, description="Tegishli xavfsizlik qoidasi ID si")


class ReglamentWorkUpdate(InModel):
    item_number: str | None = Field(default=None, min_length=1, max_length=30)
    name: str | None = Field(default=None, min_length=2, max_length=300)
    work_type: WorkType | None = None
    unit: str | None = Field(default=None, max_length=30)
    norm_hours: NonNegFloat | None = None
    description: str | None = None
    reference_page: str | None = Field(default=None, max_length=30)
    sort_order: int | None = None
    is_active: bool | None = None
    change_reason: str | None = None
    parts: list[PartItemCreate] | None = None

    # ✅ YANGI: Qoidani o'zgartirish yoki olib tashlash (null qilish)
    safety_measure_id: int | None = None


class ReglamentWorkOut(ORMModel):
    id: int
    section_id: int
    item_number: str
    name: str
    work_type: WorkType
    unit: str
    norm_hours: float
    description: str | None = None
    reference_page: str | None = None
    sort_order: int
    is_active: bool = True
    parts: list[PartItemOut] = []

    # ✅ YANGI: Qoida ID si va uning qisqacha ma'lumotlari (kodi, nomi)
    safety_measure_id: int | None = None
    safety_measure: SafetyMeasureShortOut | None = None


class ReglamentWorkHistoryOut(ORMModel):
    id: int
    work_id: int
    action: str
    field_name: str | None = None
    old_value: str | None = None
    new_value: str | None = None
    changed_by_id: int | None = None
    changed_by_name: str
    reason: str | None = None
    changed_at: dt.datetime


# ═══════════════ BO'LIM (TXK TURI / BOSQICH) ═══════════════
class ReglamentSectionCreate(InModel):
    txk_type: TxkType                              # "TXK-1", "TXK-2" ...
    hour: int = Field(gt=0, le=100000)             # 250, 500, 1000, 4000
    title: str = Field(min_length=2, max_length=200)
    section_type: SectionType
    sort_order: int = 0
    works: list[ReglamentWorkCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def _unique_items(self):
        nums = [w.item_number for w in self.works]
        if len(nums) != len(set(nums)):
            raise ValueError("Bo'lim ichida punkt raqamlari takrorlangan")
        return self


class ReglamentSectionUpdate(InModel):
    txk_type: TxkType | None = None
    hour: int | None = Field(default=None, gt=0, le=100000)
    title: str | None = Field(default=None, min_length=2, max_length=200)
    section_type: SectionType | None = None
    sort_order: int | None = None


class ReglamentSectionOut(ORMModel):
    id: int
    reglament_id: int
    txk_type: str
    hour: int
    title: str
    section_type: SectionType
    sort_order: int
    works: list[ReglamentWorkOut] = []


# ═══════════════ REGLAMENT (MARKA / MODEL) ═══════════════

# ═══════════════ REGLAMENT (MARKA / MODEL) ═══════════════

class ReglamentCreate(InModel):
    manufacturer: str = Field(min_length=1, max_length=80)
    model: str = Field(min_length=1, max_length=80)
    cycle_hours: int | None = None
    sections: list[ReglamentSectionCreate] = Field(default_factory=list)
    machine_ids: list[int] | None = Field(default=None)


class ReglamentUpdate(InModel):
    cycle_hours: int | None = None
    is_active: bool | None = None


class ReglamentOut(ORMModel):
    id: int
    manufacturer: str
    model: str
    cycle_hours: int = 0
    is_active: bool
    created_at: dt.datetime
    updated_at: dt.datetime
    sections: list[ReglamentSectionOut] = []


class ModelReglamentOut(BaseModel):
    """Reglament sahifasining chap ro'yxati: bitta qator = bitta texnika marka/modeli."""
    key: str
    manufacturer: str
    model: str
    machines_count: int = 0
    garage_numbers: list[str] = []
    has_machines: bool = True
    reglament_id: int | None = None     # None — bu model uchun hali davriylik kiritilmagan
    cycle_hours: int = 0
    txk_types: list[str] = []
    sections_count: int = 0
    works_count: int = 0


class ReglamentListOut(BaseModel):
    id: int
    manufacturer: str
    model: str
    cycle_hours: int = 0
    is_active: bool
    txk_types: list[str] = []
    sections_count: int = 0
    works_count: int = 0
