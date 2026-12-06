# app/services/reglament_link.py
"""
Reglament <-> texnika bog'lanishi: HAR BIR MARKA/MODEL uchun BITTA faol reglament.

Reglamentga alohida nom berilmaydi va qo'lda "yaratilmaydi": u texnika modeli bilan
avtomatik bog'lanadi (model_key orqali). Model uchun reglament hali bo'lmasa,
foydalanuvchi birinchi davriylikni qo'shganda ensure_reglament() uni o'zi yaratadi.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.model_key import canonical_brand, canonical_model, model_key
from app.models import Machine, Reglament


def active_reglaments_by_key(db: Session) -> dict[str, Reglament]:
    """Faol reglamentlar: model_key -> reglament (bir kalitda bir nechta bo'lsa — ishlari ko'pi)."""
    result: dict[str, Reglament] = {}
    for r in db.query(Reglament).filter(Reglament.is_active == True).order_by(Reglament.id).all():  # noqa: E712
        key = model_key(r.manufacturer, r.model)
        if key and key not in result:
            result[key] = r
    return result


def find_reglament(db: Session, manufacturer: str | None, model: str | None) -> Reglament | None:
    key = model_key(manufacturer, model)
    if not key:
        return None
    return active_reglaments_by_key(db).get(key)


def link_machine(db: Session, machine: Machine, regs_by_key: dict[str, Reglament] | None = None) -> None:
    """Texnikani o'z modelining reglamentiga bog'laydi (topilmasa — bog'lanish olib tashlanadi)."""
    regs = regs_by_key if regs_by_key is not None else active_reglaments_by_key(db)
    r = regs.get(model_key(machine.manufacturer, machine.model))
    machine.reglament_id = r.id if r else None


def link_machines_of(db: Session, reglament: Reglament) -> int:
    """Reglament modeliga mos barcha faol texnikalarni unga bog'laydi. Bog'langanlar sonini qaytaradi."""
    key = model_key(reglament.manufacturer, reglament.model)
    n = 0
    for m in db.query(Machine).filter(Machine.is_active == True).all():  # noqa: E712
        if model_key(m.manufacturer, m.model) == key and m.reglament_id != reglament.id:
            m.reglament_id = reglament.id
            n += 1
    return n


def ensure_reglament(db: Session, manufacturer: str, model: str) -> tuple[Reglament, bool]:
    """Model uchun faol reglamentni qaytaradi; yo'q bo'lsa yaratadi. (reglament, yangimi)"""
    existing = find_reglament(db, manufacturer, model)
    if existing:
        return existing, False

    brand, mdl = canonical_brand(manufacturer), canonical_model(model)
    r = Reglament(
        title=f"{brand} {mdl}".strip(),   # ichki maydon: interfeysda ko'rsatilmaydi
        manufacturer=brand,
        model=mdl,
        version="1",
        cycle_hours=0,
        is_active=True,
    )
    db.add(r)
    db.flush()
    link_machines_of(db, r)
    return r, True
