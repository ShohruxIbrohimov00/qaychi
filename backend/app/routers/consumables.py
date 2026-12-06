# app/routers/consumables.py
"""
Ehtiyot qismlar API:
  * /api/consumables/catalog ...   — katalog (har bir qism bir marta) va modellarga biriktirish
  * /api/consumables               — tekis ro'yxat: qism × model (reglament sahifasi va boshqalar uchun)
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user, require_head_or_admin
from app.core.model_key import model_key
from app.core.reglament_rules import interval_error
from app.database import get_db
from app.models import Consumable, ConsumableModel, PartItem
from app.schemas.consumable import (
    CatalogItemCreate, CatalogItemOut, CatalogItemUpdate,
    ConsumableLinkCreate, ConsumableLinkOut, ConsumableLinkUpdate, ConsumableOut,
)
from app.services.consumables import (
    clean_text, ensure_link, find_catalog_item, get_or_create_catalog_item,
    link_to_out, make_dedupe_key,
)

router = APIRouter(prefix="/api/consumables", tags=["consumables"])


def _check_interval(hours: int | None) -> None:
    """Davriylik reglament bo'limlari bilan bir xil ro'yxatdan bo'lishi shart (aks holda hech bir bo'limga mos kelmaydi)."""
    if hours is None:
        return
    err = interval_error(hours)
    if err:
        raise HTTPException(400, err)


def _usage_counts(db: Session, ids: list[int] | None = None) -> dict[int, int]:
    q = db.query(PartItem.consumable_id, func.count(PartItem.id)).filter(PartItem.consumable_id.isnot(None))
    if ids is not None:
        q = q.filter(PartItem.consumable_id.in_(ids))
    return dict(q.group_by(PartItem.consumable_id).all())


def _item_out(item: Consumable, usage: dict[int, int]) -> CatalogItemOut:
    return CatalogItemOut(
        id=item.id,
        name=item.name,
        consumable_type=item.consumable_type,
        brand=item.brand,
        part_number=item.part_number,
        unit=item.unit,
        is_active=item.is_active,
        models=[ConsumableLinkOut.model_validate(l) for l in item.model_links],
        used_in_reglament_works=usage.get(item.id, 0),
    )


def _get_item(db: Session, item_id: int) -> Consumable:
    item = (
        db.query(Consumable).options(joinedload(Consumable.model_links))
        .filter(Consumable.id == item_id).first()
    )
    if not item:
        raise HTTPException(404, "Ehtiyot qism topilmadi")
    return item


# ═══════════════ 1. TEKIS RO'YXAT (qism × model) ═══════════════
@router.get("", response_model=list[ConsumableOut])
def list_consumables(
    manufacturer: str | None = Query(None, description="Marka"),
    model: str | None = Query(None, description="Model (yozilishi farq qilsa ham topiladi)"),
    consumable_type: str | None = Query(None),
    search: str | None = Query(None),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Har bir qator — bitta qism bitta modelda (miqdori va davriyligi bilan)."""
    q = (
        db.query(ConsumableModel)
        .join(Consumable, Consumable.id == ConsumableModel.consumable_id)
        .options(joinedload(ConsumableModel.consumable))
        .filter(Consumable.is_active == True)  # noqa: E712
    )
    if model:
        q = q.filter(ConsumableModel.model_key == model_key(manufacturer, model))
    if consumable_type:
        q = q.filter(Consumable.consumable_type == consumable_type)
    if search and search.strip():
        like = f"%{search.strip()}%"
        q = q.filter(Consumable.name.ilike(like) | Consumable.part_number.ilike(like) | Consumable.brand.ilike(like))
    rows = q.order_by(
        ConsumableModel.manufacturer, ConsumableModel.model,
        Consumable.consumable_type, ConsumableModel.interval_hours, Consumable.name,
    ).all()
    return [link_to_out(l) for l in rows]


# ═══════════════ 2. KATALOG ═══════════════
@router.get("/catalog", response_model=list[CatalogItemOut])
def list_catalog(
    search: str | None = Query(None),
    consumable_type: str | None = Query(None),
    include_inactive: bool = Query(False),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(Consumable).options(joinedload(Consumable.model_links))
    if not include_inactive:
        q = q.filter(Consumable.is_active == True)  # noqa: E712
    if consumable_type:
        q = q.filter(Consumable.consumable_type == consumable_type)
    if search and search.strip():
        like = f"%{search.strip()}%"
        q = q.filter(Consumable.name.ilike(like) | Consumable.part_number.ilike(like) | Consumable.brand.ilike(like))
    items = q.order_by(Consumable.consumable_type, Consumable.name).all()
    usage = _usage_counts(db)
    return [_item_out(i, usage) for i in items]


@router.post("/catalog", response_model=CatalogItemOut, status_code=status.HTTP_201_CREATED)
def create_catalog_item(
    body: CatalogItemCreate,
    db: Session = Depends(get_db),
    _=Depends(require_head_or_admin),
):
    """
    Yangi qism. Xuddi shu qism (nom + tur + brend + raqam) katalogda bo'lsa, YANGI NUSXA
    YARATILMAYDI — mavjudi ishlatiladi va faqat modellarga biriktiriladi.
    """
    if body.models:
        _check_interval(body.interval_hours)
    item, _created = get_or_create_catalog_item(
        db, name=body.name, consumable_type=body.consumable_type,
        brand=body.brand, part_number=body.part_number, unit=body.unit,
    )
    for m in body.models:
        ensure_link(db, item, m.manufacturer, m.model, body.interval_hours, body.quantity)
    db.commit()
    return _item_out(_get_item(db, item.id), _usage_counts(db, [item.id]))


@router.patch("/catalog/{item_id}", response_model=CatalogItemOut)
def update_catalog_item(
    item_id: int,
    body: CatalogItemUpdate,
    db: Session = Depends(get_db),
    _=Depends(require_head_or_admin),
):
    """Qism ma'lumotlarini o'zgartirish — u biriktirilgan BARCHA modellarda bir vaqtda yangilanadi."""
    item = _get_item(db, item_id)
    data = body.model_dump(exclude_unset=True)
    for f in ("name", "brand", "part_number", "unit"):
        if f in data:
            data[f] = clean_text(data[f])
    if "name" in data and not data["name"]:
        raise HTTPException(400, "Nomi bo'sh bo'lishi mumkin emas")

    new_vals = {f: data.get(f, getattr(item, f)) for f in ("name", "consumable_type", "brand", "part_number")}
    clash = find_catalog_item(db, **new_vals)
    if clash and clash.id != item.id:
        raise HTTPException(
            409,
            f"Katalogda xuddi shunday qism allaqachon bor: '{clash.name}' (ID #{clash.id}). "
            "Ikkalasini birlashtirish uchun bu qismni o'chirib, o'shanisini modellarga biriktiring.",
        )
    for k, v in data.items():
        setattr(item, k, v)
    item.dedupe_key = make_dedupe_key(**new_vals)

    # Reglament punktlaridagi snapshot nom/raqam ham yangilanadi
    for p in db.query(PartItem).filter(PartItem.consumable_id == item.id).all():
        p.name = item.name
        p.part_number = item.part_number
        p.unit = item.unit

    db.commit()
    return _item_out(_get_item(db, item.id), _usage_counts(db, [item.id]))


@router.delete("/catalog/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_catalog_item(
    item_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_head_or_admin),
):
    item = _get_item(db, item_id)
    used = db.query(PartItem).filter(PartItem.consumable_id == item.id).count()
    if used:
        raise HTTPException(
            400,
            f"Bu qism {used} ta reglament punktida ishlatilgan. Avval reglamentdan olib tashlang "
            "yoki faqat kerakmas modellardan uzing.",
        )
    db.delete(item)
    db.commit()


# ═══════════════ 3. MODELLARGA BIRIKTIRISH ═══════════════
@router.post("/catalog/{item_id}/links", response_model=CatalogItemOut)
def add_links(
    item_id: int,
    body: ConsumableLinkCreate,
    db: Session = Depends(get_db),
    _=Depends(require_head_or_admin),
):
    """Bitta qismni bir nechta modelga birdan biriktirish (mavjud bo'lsa — miqdori yangilanadi)."""
    _check_interval(body.interval_hours)
    item = _get_item(db, item_id)
    seen = set()
    for m in body.models:
        k = model_key(m.manufacturer, m.model)
        if not k or k in seen:
            continue
        seen.add(k)
        ensure_link(db, item, m.manufacturer, m.model, body.interval_hours, body.quantity)
    db.commit()
    db.expire_all()
    return _item_out(_get_item(db, item.id), _usage_counts(db, [item.id]))


@router.patch("/links/{link_id}", response_model=ConsumableOut)
def update_link(
    link_id: int,
    body: ConsumableLinkUpdate,
    db: Session = Depends(get_db),
    _=Depends(require_head_or_admin),
):
    link = db.query(ConsumableModel).options(joinedload(ConsumableModel.consumable)).filter(ConsumableModel.id == link_id).first()
    if not link:
        raise HTTPException(404, "Bog'lanish topilmadi")
    data = body.model_dump(exclude_unset=True)
    if "interval_hours" in data:
        _check_interval(data["interval_hours"])
    if "interval_hours" in data and data["interval_hours"] != link.interval_hours:
        clash = db.query(ConsumableModel).filter(
            ConsumableModel.consumable_id == link.consumable_id,
            ConsumableModel.model_key == link.model_key,
            ConsumableModel.interval_hours == data["interval_hours"],
            ConsumableModel.id != link.id,
        ).first()
        if clash:
            raise HTTPException(409, f"Bu qism shu modelda har {data['interval_hours']} soatlik davriylik bilan allaqachon bor")
    for k, v in data.items():
        setattr(link, k, v)
    db.commit()
    db.refresh(link)
    return link_to_out(link)


@router.delete("/links/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(
    link_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_head_or_admin),
):
    """Qismni modeldan uzish (katalogdagi qismning o'zi qoladi)."""
    link = db.query(ConsumableModel).filter(ConsumableModel.id == link_id).first()
    if not link:
        raise HTTPException(404, "Bog'lanish topilmadi")
    db.delete(link)
    db.commit()
