# app/services/consumables.py
"""
Ehtiyot qismlar mantiqi (yagona joy):

  * Katalog: har bir qism (nom + tur + brend + katalog raqami) faqat BIR MARTA saqlanadi —
    dedupe_key buni ma'lumotlar bazasi darajasida (UNIQUE) kafolatlaydi.
  * Modelga bog'lanish: bitta qism bir nechta modelga, har biriga o'z miqdori va
    davriyligi bilan bog'lanadi. Texnikalar uchun alohida nusxa YARATILMAYDI —
    texnika o'z modelining qismlarini model_key orqali oladi.
  * Reglament: punktga material qo'shilganda u katalog qismiga (consumable_id) ulanadi
    va shu model + davriylik bog'lanishi avtomatik yaratiladi.
"""
from __future__ import annotations

import re
import unicodedata

from sqlalchemy.orm import Session

from app.core.model_key import canonical_brand, canonical_model, model_key
from app.models import Consumable, ConsumableModel
from app.schemas.consumable import ConsumableOut


def _n(value: str | None) -> str:
    s = unicodedata.normalize("NFKC", value or "").lower()
    return re.sub(r"\s+", " ", s).strip()


def make_dedupe_key(name: str | None, consumable_type: str | None, brand: str | None, part_number: str | None) -> str:
    return "|".join([_n(name), _n(consumable_type), _n(brand), _n(part_number).replace(" ", "")])


def clean_text(value: str | None) -> str | None:
    s = re.sub(r"\s+", " ", (value or "")).strip()
    return s or None


def find_catalog_item(db: Session, name, consumable_type, brand, part_number) -> Consumable | None:
    key = make_dedupe_key(name, consumable_type, brand, part_number)
    return db.query(Consumable).filter(Consumable.dedupe_key == key).first()


def get_or_create_catalog_item(
    db: Session, *, name: str, consumable_type: str, brand: str | None = None,
    part_number: str | None = None, unit: str = "dona",
) -> tuple[Consumable, bool]:
    existing = find_catalog_item(db, name, consumable_type, brand, part_number)
    if existing:
        if not existing.is_active:
            existing.is_active = True
        return existing, False
    item = Consumable(
        name=clean_text(name),
        consumable_type=consumable_type,
        brand=clean_text(brand),
        part_number=clean_text(part_number),
        unit=clean_text(unit) or "dona",
        dedupe_key=make_dedupe_key(name, consumable_type, brand, part_number),
        is_active=True,
    )
    db.add(item)
    db.flush()
    return item, True


def ensure_link(
    db: Session, item: Consumable, manufacturer: str, model: str,
    interval_hours: int, quantity: float | None = None,
) -> tuple[ConsumableModel, bool]:
    """Qismni modelga (shu davriylik bilan) bog'laydi; mavjud bo'lsa — miqdorini yangilaydi."""
    key = model_key(manufacturer, model)
    link = db.query(ConsumableModel).filter(
        ConsumableModel.consumable_id == item.id,
        ConsumableModel.model_key == key,
        ConsumableModel.interval_hours == int(interval_hours),
    ).first()
    if link:
        if quantity is not None:
            link.quantity = float(quantity)
        return link, False
    link = ConsumableModel(
        consumable_id=item.id,
        manufacturer=canonical_brand(manufacturer),
        model=canonical_model(model),
        model_key=key,
        quantity=float(quantity if quantity is not None else 1.0),
        interval_hours=int(interval_hours),
    )
    db.add(link)
    db.flush()
    return link, True


def link_to_out(link: ConsumableModel) -> ConsumableOut:
    c = link.consumable
    return ConsumableOut(
        id=c.id,
        link_id=link.id,
        manufacturer=link.manufacturer,
        model=link.model,
        name=c.name,
        consumable_type=c.consumable_type,
        brand=c.brand,
        part_number=c.part_number,
        unit=c.unit,
        quantity=link.quantity,
        interval_hours=link.interval_hours,
        created_at=link.created_at,
    )


def resolve_part_consumable(db: Session, p: dict, mk: str) -> Consumable | None:
    """
    Reglament materiali uchun katalog qismini topadi:
      1) consumable_id berilgan bo'lsa — o'sha;
      2) aks holda nom (+ katalog raqami) bo'yicha; bir nechta bo'lsa — shu modelga bog'langani.
    Topilmasa None (erkin matnli material sifatida qoladi).
    """
    cid = p.get("consumable_id")
    if cid:
        item = db.get(Consumable, int(cid))
        if item:
            return item
    name = _n(p.get("name"))
    if not name:
        return None
    pn = _n(p.get("part_number")).replace(" ", "")
    cands = [
        c for c in db.query(Consumable).filter(Consumable.is_active == True).all()  # noqa: E712
        if _n(c.name) == name and (not pn or _n(c.part_number).replace(" ", "") == pn)
    ]
    if not cands:
        return None
    for c in cands:
        if any(l.model_key == mk for l in c.model_links):
            return c
    return cands[0]


def build_part_item(db: Session, work_id: int, p: dict, reglament, section_hour: int):
    """
    Reglament punkti uchun PartItem yaratadi: katalog qismiga ulaydi va shu model +
    bo'lim davriyligi bo'yicha model bog'lanishini avtomatik yaratadi.
    """
    from app.models import PartItem  # sikl importdan qochish

    mk = model_key(reglament.manufacturer, reglament.model) if reglament else ""
    item = resolve_part_consumable(db, p, mk)
    qty = float(p.get("quantity") or 1)
    part = PartItem(
        work_id=work_id,
        consumable_id=item.id if item else None,
        name=(item.name if item else clean_text(p.get("name"))) or "Material",
        part_number=item.part_number if item else clean_text(p.get("part_number")),
        quantity=qty,
        unit=(item.unit if item else clean_text(p.get("unit"))) or "dona",
    )
    db.add(part)
    if item and mk and section_hour:
        ensure_link(db, item, reglament.manufacturer, reglament.model, section_hour, qty)
    return part


def find_by_name(db: Session, name: str | None, consumable_type: str | None = None) -> Consumable | None:
    """
    Nom (+ tur) bo'yicha katalog qismi — brend/katalog raqamiga qaramay.
    Import fayllari va eski jadvaldagi "brand" qiymatlari aslida texnika markasi bo'lgani uchun
    ular qismni ajratishda ishlatilmaydi.
    """
    key = _n(name)
    if not key:
        return None
    cands = [c for c in db.query(Consumable).all() if _n(c.name) == key]
    if consumable_type:
        typed = [c for c in cands if c.consumable_type == consumable_type]
        cands = typed or cands
    cands.sort(key=lambda c: (not c.is_active, c.id))
    return cands[0] if cands else None


def get_or_create_by_name(db: Session, *, name: str, consumable_type: str, unit: str = "dona") -> Consumable:
    """Nom bo'yicha topadi; yo'q bo'lsa brend va katalog raqamisiz yaratadi (keyin interfeysda to'ldiriladi)."""
    item = find_by_name(db, name, consumable_type)
    if item:
        if not item.is_active:
            item.is_active = True
        return item
    item, _ = get_or_create_catalog_item(db, name=name, consumable_type=consumable_type, unit=unit)
    return item
