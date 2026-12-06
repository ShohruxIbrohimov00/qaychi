"""
Ehtiyot qismlar: KATALOG (har bir qism bir marta) + MODELGA BOG'LANISH (bir qism — ko'p model).
"""
import datetime as dt
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.schemas.common import InModel, ORMModel

ConsumableType = Literal["oil", "filter", "sapol", "other"]


class ModelRef(InModel):
    """Texnika marka/modeli (yozilishi farq qilsa ham model_key orqali bir xil topiladi)."""
    manufacturer: str = Field(min_length=1, max_length=80)
    model: str = Field(min_length=1, max_length=80)


# ═══════════════ MODELGA BOG'LANISH ═══════════════
class ConsumableLinkOut(ORMModel):
    model_config = ORMModel.model_config | {"protected_namespaces": ()}   # "model_key" maydoni uchun

    id: int
    consumable_id: int
    manufacturer: str
    model: str
    model_key: str
    quantity: float
    interval_hours: int


class ConsumableLinkCreate(InModel):
    """Bitta qismni BIR NECHTA modelga birdan biriktirish."""
    models: list[ModelRef] = Field(min_length=1)
    quantity: float = Field(default=1, gt=0)
    interval_hours: int = Field(gt=0, le=100000)


class ConsumableLinkUpdate(InModel):
    quantity: float | None = Field(default=None, gt=0)
    interval_hours: int | None = Field(default=None, gt=0, le=100000)


# ═══════════════ KATALOG ═══════════════
class CatalogItemCreate(InModel):
    name: str = Field(min_length=2, max_length=200)
    consumable_type: ConsumableType
    brand: str | None = Field(default=None, max_length=100)
    part_number: str | None = Field(default=None, max_length=50)
    unit: str = Field(default="dona", max_length=20)
    # Ixtiyoriy: yaratish bilan birga modellarga biriktirish
    models: list[ModelRef] = Field(default_factory=list)
    quantity: float = Field(default=1, gt=0)
    interval_hours: int | None = Field(default=None, gt=0, le=100000)

    @model_validator(mode="after")
    def _interval_for_models(self):
        if self.models and not self.interval_hours:
            raise ValueError("Modelga biriktirish uchun davriylik (soat) kiritilishi shart")
        return self


class CatalogItemUpdate(InModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    consumable_type: ConsumableType | None = None
    brand: str | None = Field(default=None, max_length=100)
    part_number: str | None = Field(default=None, max_length=50)
    unit: str | None = Field(default=None, max_length=20)


class CatalogItemOut(BaseModel):
    id: int
    name: str
    consumable_type: str
    brand: str | None = None
    part_number: str | None = None
    unit: str
    is_active: bool = True
    models: list[ConsumableLinkOut] = []
    used_in_reglament_works: int = 0     # nechta reglament punktida ishlatilgan


# ═══════════════ TEKIS KO'RINISH (model bo'yicha ro'yxat, reglament sahifasi, muhandis kabineti) ═══════════════
class ConsumableOut(BaseModel):
    """Bitta qator = bitta qism shu modelda. id — katalogdagi qism ID si (reglamentda shu ishlatiladi)."""
    id: int
    link_id: int
    machine_id: int | None = None        # eski mijozlar bilan moslik uchun (doim None)
    manufacturer: str
    model: str
    name: str
    consumable_type: str
    brand: str | None = None
    part_number: str | None = None
    unit: str
    quantity: float
    interval_hours: int
    created_at: dt.datetime | None = None
