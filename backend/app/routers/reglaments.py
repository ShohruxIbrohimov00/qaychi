# app/routers/reglaments.py
import datetime as dt
from datetime import datetime, date, time
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import (
    Reglament, ReglamentSection, ReglamentWork, PartItem, Machine,
    ReglamentWorkHistory, User, UserRole, SafetyMeasure
)
from app.schemas.reglament import (
    ReglamentCreate, ReglamentUpdate, ReglamentOut, ReglamentListOut,
    ReglamentSectionCreate, ReglamentSectionUpdate, ReglamentSectionOut,
    ReglamentWorkCreate, ReglamentWorkOut, ReglamentWorkUpdate,
    ReglamentWorkHistoryOut, PartItemOut, ModelReglamentOut,
)
from app.core.deps import get_current_user
# ✅ SOF TOSHKENT VAQTI STANDARTI IMPORT QILINDI
from app.core.utils import now_tashkent
# ✅ Davriylik va punkt raqami qoidalari (yagona manba)
from app.core.reglament_rules import (
    interval_error, capacity_error, number_for_position,
)
from app.core.model_key import canonical_brand, canonical_model, model_key
from app.services.reglament_link import ensure_reglament, link_machines_of
from app.services.consumables import build_part_item

router = APIRouter(prefix="/api/reglaments", tags=["reglaments"])


class WorkReorderBody(BaseModel):
    """Bo'limdagi FAOL ishlarning yangi tartibi (id lar ro'yxati, yuqoridan pastga)."""
    work_ids: list[int]


def _check_interval(hour):
    err = interval_error(hour)
    if err:
        raise HTTPException(400, err)


def _check_capacity(hour, count):
    err = capacity_error(hour, count)
    if err:
        raise HTTPException(400, err)


def _kind(section_type) -> str:
    return getattr(section_type, "value", str(section_type)).lower()


def _default_txk_type(hour: int, section_type) -> str:
    """Bo'lim turi nomi: takroriy — "TXK-500", dastlabki — "TXK-500-Dastlabki" (rejalar shu nom bilan bog'lanadi)."""
    return f"TXK-{hour}" if _kind(section_type) == "recurring" else f"TXK-{hour}-Dastlabki"


def _schedule_cycle(sections) -> int:
    """TXK jadvali sikli (app/services/txk_cycle.py bilan bir xil): eng katta takroriy, 250 ga karrali bo'lim."""
    hours = [s.hour for s in sections if _kind(s.section_type) == "recurring" and s.hour and s.hour % 250 == 0]
    return max(hours) if hours else 0


def _sync_cycle(db, reglament_id: int) -> None:
    r = db.get(Reglament, reglament_id)
    if r is not None:
        db.flush()
        db.refresh(r, ["sections"])
        r.cycle_hours = _schedule_cycle(r.sections)


def _active_works_sorted(section) -> list:
    """Bo'limdagi faol ishlar: sort_order, keyin id bo'yicha."""
    return sorted(
        [w for w in section.works if w.is_active],
        key=lambda w: ((w.sort_order or 0), w.id),
    )


def _renumber_section(db, section, ordered_active, user, now, reason, skip_log_ids=()):
    """
    Faol ishlarga bo'limdagi O'RNIGA qarab punkt raqami beradi (davriylik diapazoni boshidan,
    bo'shliqsiz). Raqam o'zgargan ishlar tarixga yoziladi.

    Unique cheklov bo'lsa ham xato bermasligi uchun ikki bosqichli:
      1) o'zgaradiganlar vaqtinchalik nomga o'tadi, 2) yakuniy raqam beriladi.
    """
    hour = section.hour
    _check_capacity(hour, len(ordered_active))

    targets = {w.id: str(number_for_position(hour, i)) for i, w in enumerate(ordered_active)}
    target_values = set(targets.values())

    # Arxivdagi (o'chirilgan) ishlar band qilib turgan raqamlarni bo'shatish
    for w in section.works:
        if not w.is_active and str(w.item_number) in target_values:
            w.item_number = f"del-{w.id}"

    olds = {w.id: str(w.item_number) for w in ordered_active}
    changed = [w for w in ordered_active if olds[w.id] != targets[w.id]]

    for w in changed:
        w.item_number = f"~{w.id}"
    db.flush()

    user_name = user.full_name or user.username
    for i, w in enumerate(ordered_active):
        w.item_number = targets[w.id]
        w.sort_order = int(targets[w.id])
    db.flush()

    for w in changed:
        if w.id in skip_log_ids:
            continue
        db.add(ReglamentWorkHistory(
            work_id=w.id,
            action="reordered",
            field_name="item_number",
            old_value=olds[w.id],
            new_value=targets[w.id],
            changed_by_id=user.id,
            changed_by_name=user_name,
            reason=reason,
            changed_at=now,
        ))


def _section_out(db, section_id):
    return (
        db.query(ReglamentSection)
        .options(
            joinedload(ReglamentSection.works).joinedload(ReglamentWork.parts),
            joinedload(ReglamentSection.works).joinedload(ReglamentWork.safety_measure),
        )
        .filter(ReglamentSection.id == section_id)
        .first()
    )


def _require_can_edit_norms(user: User):
    """TZ 3.3: Me'yoriy vaqtni o'zgartirish huquqi"""
    role_val = getattr(user.role, "value", user.role)
    if role_val not in ["admin", "engineer"] and not getattr(user, "can_edit_norms", False):
        raise HTTPException(403, "Me'yoriy vaqtni o'zgartirish huquqi yo'q")


# ═══════ 1. Texnika modellari (reglamentlar shu ro'yxat orqali ko'rinadi) ═══════
def _detail_query(db: Session):
    return db.query(Reglament).options(
        joinedload(Reglament.sections).joinedload(ReglamentSection.works).joinedload(ReglamentWork.parts),
        joinedload(Reglament.sections).joinedload(ReglamentSection.works).joinedload(ReglamentWork.safety_measure),
    )


def _reglament_detail(db: Session, reglament_id: int) -> Reglament:
    r = _detail_query(db).filter(Reglament.id == reglament_id).first()
    if not r:
        raise HTTPException(404, "Reglament topilmadi")
    for section in r.sections:
        section.works = [w for w in section.works if w.is_active]
    return r


def _reglament_stats(r: Reglament) -> tuple[list[str], int, int, int]:
    """(txk_types, bo'limlar soni, faol ishlar soni, sikl soati)"""
    txk_types = sorted({s.txk_type for s in r.sections})
    works_count = sum(1 for s in r.sections for w in s.works if w.is_active)
    cycle = _schedule_cycle(r.sections)
    return txk_types, len(r.sections), works_count, cycle


@router.get("/models", response_model=list[ModelReglamentOut])
def list_models(
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """
    Har bir texnika MARKA/MODELi — bitta qator. Reglament modelga avtomatik bog'lanadi,
    alohida nom yoki "reglament yaratish" yo'q. Texnikasi hali yo'q, lekin reglamenti
    kiritilgan modellar ham ko'rsatiladi (has_machines=False).
    """
    regs = (
        db.query(Reglament)
        .options(joinedload(Reglament.sections).joinedload(ReglamentSection.works))
        .filter(Reglament.is_active == True)  # noqa: E712
        .order_by(Reglament.id)
        .all()
    )
    regs_by_key: dict[str, Reglament] = {}
    for r in regs:
        k = model_key(r.manufacturer, r.model)
        if k and k not in regs_by_key:
            regs_by_key[k] = r

    groups: dict[str, dict] = {}
    for m in db.query(Machine).filter(Machine.is_active == True).all():  # noqa: E712
        k = model_key(m.manufacturer, m.model)
        if not k:
            continue
        g = groups.setdefault(k, {
            "manufacturer": canonical_brand(m.manufacturer),
            "model": canonical_model(m.model),
            "garage_numbers": [],
        })
        g["garage_numbers"].append(m.garage_number)

    for k, r in regs_by_key.items():
        groups.setdefault(k, {
            "manufacturer": canonical_brand(r.manufacturer),
            "model": canonical_model(r.model),
            "garage_numbers": [],
        })

    result: list[ModelReglamentOut] = []
    for k, g in groups.items():
        r = regs_by_key.get(k)
        txk_types, sections_count, works_count, cycle = _reglament_stats(r) if r else ([], 0, 0, 0)
        result.append(ModelReglamentOut(
            key=k,
            manufacturer=r.manufacturer if r else g["manufacturer"],
            model=r.model if r else g["model"],
            machines_count=len(g["garage_numbers"]),
            garage_numbers=sorted(g["garage_numbers"]),
            has_machines=bool(g["garage_numbers"]),
            reglament_id=r.id if r else None,
            cycle_hours=cycle,
            txk_types=txk_types,
            sections_count=sections_count,
            works_count=works_count,
        ))
    result.sort(key=lambda x: (x.manufacturer.lower(), x.model.lower()))
    return result


@router.get("", response_model=list[ReglamentListOut])
def list_reglaments(
    active_only: bool = Query(True),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Reglamentlar ro'yxati (qisqacha) — boshqa sahifalar uchun"""
    q = db.query(Reglament).options(joinedload(Reglament.sections).joinedload(ReglamentSection.works))
    if active_only:
        q = q.filter(Reglament.is_active == True)  # noqa: E712

    result = []
    for r in q.order_by(Reglament.manufacturer, Reglament.model).all():
        txk_types, sections_count, works_count, cycle = _reglament_stats(r)
        result.append(ReglamentListOut(
            id=r.id,
            manufacturer=r.manufacturer,
            model=r.model,
            cycle_hours=cycle or 0,
            is_active=r.is_active,
            txk_types=txk_types,
            sections_count=sections_count,
            works_count=works_count,
        ))
    return result


# ═══════ 2. Model uchun reglamentni ochish (yo'q bo'lsa avtomatik yaratiladi) ═══════
@router.post("", response_model=ReglamentOut)
def ensure_model_reglament(
    body: ReglamentCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Marka/model uchun reglamentni qaytaradi; mavjud bo'lmasa yaratadi va shu modeldagi
    barcha texnikalarni unga bog'laydi. Bir model uchun ikkinchi reglament hech qachon yaratilmaydi.
    """
    user_role = getattr(current_user.role, "value", current_user.role)
    if user_role not in ["admin", "engineer"]:
        raise HTTPException(403, "Faqat muhandis yoki admin reglamentni o'zgartira oladi")
    if not model_key(body.manufacturer, body.model):
        raise HTTPException(400, "Marka va model ko'rsatilishi shart")

    r, created = ensure_reglament(db, body.manufacturer, body.model)
    if not created:
        link_machines_of(db, r)
    db.commit()
    return _reglament_detail(db, r.id)


# ═══════ 3. Bitta reglamentni batafsil olish ═══════
@router.get("/{reglament_id}", response_model=ReglamentOut)
def get_reglament(reglament_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Reglament batafsil (sections + works + parts + safety_measure)"""
    return _reglament_detail(db, reglament_id)


# ═══════ 4. Reglamentni tahrirlash ═══════
@router.patch("/{reglament_id}", response_model=ReglamentOut)
def update_reglament(
    reglament_id: int,
    body: ReglamentUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Reglament siklini yoki faolligini yangilash"""
    user_role = getattr(current_user.role, "value", current_user.role)
    if user_role not in ["admin", "engineer"]:
        raise HTTPException(403, "Faqat muhandis yoki admin tahrirlashi mumkin")

    r = db.query(Reglament).filter(Reglament.id == reglament_id).first()
    if not r:
        raise HTTPException(404, "Reglament topilmadi")

    update_data = body.model_dump(exclude_unset=True)
    if update_data.get("is_active") and not r.is_active:
        # Bir modelga ikkita faol reglament bo'lmasligi kerak
        key = model_key(r.manufacturer, r.model)
        clash = [
            x for x in db.query(Reglament).filter(Reglament.is_active == True, Reglament.id != r.id).all()  # noqa: E712
            if model_key(x.manufacturer, x.model) == key
        ]
        if clash:
            raise HTTPException(400, f"{r.manufacturer} {r.model} modeli uchun faol reglament allaqachon bor")
    for k, v in update_data.items():
        setattr(r, k, v)
    if r.is_active:
        link_machines_of(db, r)

    db.commit()
    return _reglament_detail(db, r.id)


# ═══════ 5. Reglamentga yangi bo'lim qo'shish ═══════
@router.post("/{reglament_id}/sections", response_model=ReglamentSectionOut, status_code=status.HTTP_201_CREATED)
def add_section(
    reglament_id: int,
    body: ReglamentSectionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user_role = getattr(current_user.role, "value", current_user.role)
    if user_role not in ["admin", "engineer"]:
        raise HTTPException(403, "Faqat muhandis yoki admin qo'sha oladi")

    reglament = db.query(Reglament).filter(Reglament.id == reglament_id).first()
    if not reglament:
        raise HTTPException(404, "Reglament topilmadi")

    _check_interval(body.hour)
    _check_capacity(body.hour, len(getattr(body, "works", []) or []))

    existing = db.query(ReglamentSection).filter(
        ReglamentSection.reglament_id == reglament_id,
        ReglamentSection.section_type == body.section_type,
        ReglamentSection.hour == body.hour,
    ).first()
    
    if existing:
        type_label = "Dastlabki" if body.section_type == "initial" else "Takroriy"
        raise HTTPException(
            status_code=400, 
            detail=f"{type_label} {body.hour} soatlik TXK bo'limi allaqachon mavjud!"
        )

    now = now_tashkent()

    # Dastlabki bo'lim nomi takroriy bilan aralashmasin ("TXK-250" -> "TXK-250-Dastlabki")
    txk_type = body.txk_type
    if not txk_type or txk_type == f"TXK-{body.hour}":
        txk_type = _default_txk_type(body.hour, body.section_type)

    section = ReglamentSection(
        reglament_id=reglament.id,
        txk_type=txk_type,
        hour=body.hour,
        title=body.title,
        section_type=body.section_type,
        sort_order=body.sort_order or body.hour,
    )
    db.add(section)
    db.flush()

    works_to_add = getattr(body, 'works', []) or []
    for idx, w_in in enumerate(works_to_add):
        w_dict = w_in.model_dump(exclude={"parts", "item_number", "sort_order"})
        num = number_for_position(body.hour, idx)
        w = ReglamentWork(section_id=section.id, item_number=str(num), sort_order=num, **w_dict)
        db.add(w)
        db.flush()

        db.add(ReglamentWorkHistory(
            work_id=w.id,
            action="created",
            changed_by_id=current_user.id,
            changed_by_name=current_user.full_name or current_user.username,
            reason="Yangi bo'lim yaratildi",
            changed_at=now,
        ))

        for p_in in (getattr(w_in, 'parts', []) or []):
            build_part_item(db, w.id, p_in.model_dump(), reglament, section.hour)

    _sync_cycle(db, reglament.id)
    db.commit()
    db.refresh(section)

    return (
        db.query(ReglamentSection)
        .options(
            joinedload(ReglamentSection.works).joinedload(ReglamentWork.parts),
            joinedload(ReglamentSection.works).joinedload(ReglamentWork.safety_measure),
        )
        .filter(ReglamentSection.id == section.id)
        .first()
    )


# ═══════ 6. Bo'limni tahrirlash ═══════
@router.patch("/sections/{section_id}", response_model=ReglamentSectionOut)
def update_section(
    section_id: int,
    body: ReglamentSectionUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user_role = getattr(current_user.role, "value", current_user.role)
    if user_role not in ["admin", "engineer"]:
        raise HTTPException(403, "Faqat muhandis yoki admin tahrirlashi mumkin")

    section = db.query(ReglamentSection).filter(ReglamentSection.id == section_id).first()
    if not section:
        raise HTTPException(404, "Bo'lim topilmadi")

    update_data = body.model_dump(exclude_unset=True)

    # ✅ Davriylik yoki tur o'zgarsa — ruxsat etilganmi, sig'adimi, boshqa bo'lim bilan to'qnashmaydimi
    new_hour = update_data.get("hour") or section.hour
    new_type = update_data.get("section_type") or section.section_type
    hour_changed = new_hour != section.hour
    type_changed = _kind(new_type) != _kind(section.section_type)
    if hour_changed:
        _check_interval(new_hour)
        _check_capacity(new_hour, len(_active_works_sorted(section)))
    if hour_changed or type_changed:
        clash = db.query(ReglamentSection).filter(
            ReglamentSection.reglament_id == section.reglament_id,
            ReglamentSection.section_type == new_type,
            ReglamentSection.hour == new_hour,
            ReglamentSection.id != section.id,
        ).first()
        if clash:
            label = "Dastlabki" if _kind(new_type) == "initial" else "Takroriy"
            raise HTTPException(400, f"{label} {new_hour} soatlik bo'lim allaqachon mavjud!")
        # Tur nomi faqat soat/tur o'zgarganda yangilanadi (masalan "TXK-2500-Mavsumiy" oddiy tahrirda saqlanadi)
        update_data["txk_type"] = _default_txk_type(new_hour, new_type)
    else:
        update_data.pop("txk_type", None)

    for k, v in update_data.items():
        setattr(section, k, v)

    # Davriylik o'zgardi — ishlar yangi diapazon raqamlarini oladi
    if hour_changed:
        db.flush()
        _renumber_section(
            db, section, _active_works_sorted(section), current_user, now_tashkent(),
            f"Davriylik {new_hour} soatga o'zgartirildi",
        )
    if hour_changed or type_changed:
        _sync_cycle(db, section.reglament_id)

    db.commit()
    db.refresh(section)

    return (
        db.query(ReglamentSection)
        .options(
            joinedload(ReglamentSection.works).joinedload(ReglamentWork.parts),
            joinedload(ReglamentSection.works).joinedload(ReglamentWork.safety_measure),
        )
        .filter(ReglamentSection.id == section.id)
        .first()
    )


# ═══════ 7. Bo'limni o'chirish ═══════
@router.delete("/sections/{section_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_section(
    section_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user_role = getattr(current_user.role, "value", current_user.role)
    if user_role not in ["admin", "engineer"]:
        raise HTTPException(403, "Faqat muhandis yoki admin o'chira oladi")

    section = db.query(ReglamentSection).filter(ReglamentSection.id == section_id).first()
    if not section:
        raise HTTPException(404, "Bo'lim topilmadi")

    linked_orders = db.query(ReglamentWork).filter(
        ReglamentWork.section_id == section_id,
        ReglamentWork.work_orders.any()
    ).first()
    if linked_orders:
        raise HTTPException(400, "Bu bo'limga bog'liq bajarilgan topshiriqlar bor. O'chirib bo'lmaydi.")

    reglament_id = section.reglament_id
    db.delete(section)
    _sync_cycle(db, reglament_id)
    db.commit()


# ═══════ 8. Bo'limga yangi ish qo'shish ═══════
@router.post("/sections/{section_id}/works", response_model=ReglamentWorkOut, status_code=status.HTTP_201_CREATED)
def add_work(
    section_id: int,
    body: ReglamentWorkCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Bo'limga yangi punkt qo'shish (safety_measure_id bilan)"""
    user_role = getattr(current_user.role, "value", current_user.role)
    if user_role not in ["admin", "engineer"]:
        raise HTTPException(403, "Faqat muhandis yoki admin qo'sha oladi")

    section = db.query(ReglamentSection).filter(ReglamentSection.id == section_id).first()
    if not section:
        raise HTTPException(404, "Bo'lim topilmadi")

    # ✅ Punkt raqami QO'LDA berilmaydi: ish bo'limning oxiriga qo'shiladi va
    # davriylik diapazoni bo'yicha avtomatik raqam oladi (body.item_number e'tiborga olinmaydi).
    active = _active_works_sorted(section)
    _check_capacity(section.hour, len(active) + 1)
    now = now_tashkent()

    try:
        work_data = body.model_dump(exclude={"parts", "item_number", "sort_order"})
        last_order = max([(x.sort_order or 0) for x in active], default=0)

        w = ReglamentWork(
            section_id=section.id,
            item_number=f"~{uuid.uuid4().hex[:10]}",   # vaqtinchalik, pastda yakuniy raqam beriladi
            sort_order=last_order + 1,
            **work_data,
        )
        db.add(w)
        db.flush()

        # Yangi ish ro'yxat oxirida; mavjud ishlar ham bo'shliqsiz raqamlanadi
        _renumber_section(
            db, section, active + [w], current_user, now,
            "Yangi ish qo'shilgani sababli raqamlar tartiblandi",
            skip_log_ids={w.id},
        )

        db.add(ReglamentWorkHistory(
            work_id=w.id,
            action="created",
            changed_by_id=current_user.id,
            changed_by_name=current_user.full_name or current_user.username,
            reason="Yangi ish qo'shildi",
            changed_at=now,
        ))

        if body.parts:
            reglament = db.get(Reglament, section.reglament_id)
            for p in body.parts:
                build_part_item(db, w.id, p.model_dump(), reglament, section.hour)

        db.commit()
        db.refresh(w)

        return (
            db.query(ReglamentWork)
            .options(
                joinedload(ReglamentWork.parts),
                joinedload(ReglamentWork.safety_measure),
            )
            .filter(ReglamentWork.id == w.id)
            .first()
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "Baza xatoligi: punkt raqamini berib bo'lmadi. Sahifani yangilab qayta urinib ko'ring.")


# ═══════ 9. Ishni yangilash ═══════
@router.patch("/works/{work_id}", response_model=ReglamentWorkOut)
def update_reglament_work(
    work_id: int,
    body: ReglamentWorkUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Ishni tahrirlash (audit tarixi Toshkent vaqti bilan)"""
    user_role = getattr(current_user.role, "value", current_user.role)
    if user_role not in ["admin", "engineer"]:
        raise HTTPException(403, "Reglament ishini faqat muhandis yoki admin tahrirlay oladi")

    w = (
        db.query(ReglamentWork)
        .options(
            joinedload(ReglamentWork.parts),
            joinedload(ReglamentWork.safety_measure),
        )
        .filter(ReglamentWork.id == work_id)
        .first()
    )
    if not w:
        raise HTTPException(404, "Ish topilmadi")

    if body.norm_hours is not None and float(body.norm_hours) != float(w.norm_hours):
        _require_can_edit_norms(current_user)

    user_full_name = current_user.full_name or current_user.username
    now = now_tashkent()

    # ✅ Punkt raqami va tartib QO'LDA o'zgartirilmaydi (tartibni /sections/{id}/reorder boshqaradi);
    # is_active esa quyida raqamlashni qayta hisoblash bilan birga ishlanadi.
    update_data = body.model_dump(exclude_unset=True, exclude={"change_reason", "parts"})
    for locked in ("item_number", "sort_order", "is_active"):
        update_data.pop(locked, None)

    for field, new_value in update_data.items():
        old_value = getattr(w, field)
        if old_value != new_value:
            db.add(ReglamentWorkHistory(
                work_id=w.id,
                action="updated",
                field_name=field,
                old_value=str(old_value) if old_value is not None else None,
                new_value=str(new_value) if new_value is not None else None,
                changed_by_id=current_user.id,
                changed_by_name=user_full_name,
                reason=body.change_reason,
                changed_at=now,
            ))
            setattr(w, field, new_value)

    if body.is_active is not None and body.is_active != w.is_active:
        action = "restored" if body.is_active else "deactivated"
        db.add(ReglamentWorkHistory(
            work_id=w.id,
            action=action,
            changed_by_id=current_user.id,
            changed_by_name=user_full_name,
            reason=body.change_reason or ("Ish tiklandi" if body.is_active else "Ish o'chirildi (soft delete)"),
            changed_at=now,
        ))

        section = db.query(ReglamentSection).filter(ReglamentSection.id == w.section_id).first()
        if body.is_active:
            # Tiklangan ish ro'yxat oxiriga tushadi
            others = _active_works_sorted(section)
            _check_capacity(section.hour, len(others) + 1)
            w.sort_order = max([(x.sort_order or 0) for x in others], default=0) + 1
            w.is_active = True
            w.item_number = f"~{w.id}"
            db.flush()
            ordered = others + [w]
        else:
            # O'chirilgan ish raqamini bo'shatadi, qolganlar bo'shliqsiz qayta raqamlanadi
            w.is_active = False
            w.item_number = f"del-{w.id}"
            db.flush()
            ordered = _active_works_sorted(section)
        _renumber_section(
            db, section, ordered, current_user, now,
            "Ish tiklangani sababli raqamlar tartiblandi" if body.is_active
            else "Ish o'chirilgani sababli raqamlar tartiblandi",
            skip_log_ids={w.id},
        )

    if body.parts is not None:
        for old_part in list(w.parts):
            db.delete(old_part)
        db.flush()

        part_section = db.get(ReglamentSection, w.section_id)
        part_reglament = db.get(Reglament, part_section.reglament_id) if part_section else None
        for p in body.parts:
            build_part_item(db, w.id, p.model_dump(), part_reglament, part_section.hour if part_section else 0)

    db.commit()
    db.refresh(w)

    return (
        db.query(ReglamentWork)
        .options(
            joinedload(ReglamentWork.parts),
            joinedload(ReglamentWork.safety_measure),
        )
        .filter(ReglamentWork.id == w.id)
        .first()
    )


# ═══════ 10. Ishni o'chirish (soft delete) ═══════
@router.delete("/works/{work_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_work(
    work_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user_role = getattr(current_user.role, "value", current_user.role)
    if user_role not in ["admin", "engineer"]:
        raise HTTPException(403, "Faqat muhandis yoki admin o'chira oladi")

    w = db.query(ReglamentWork).filter(ReglamentWork.id == work_id).first()
    if not w:
        raise HTTPException(404, "Ish topilmadi")

    if w.work_orders:
        raise HTTPException(400, "Bu ishga bog'liq bajarilgan topshiriqlar bor. O'chirib bo'lmaydi.")

    now = now_tashkent()
    section = db.query(ReglamentSection).filter(ReglamentSection.id == w.section_id).first()

    # Raqamni bo'shatamiz (arxiv nomi), qolgan faol ishlar bo'shliqsiz qayta raqamlanadi
    w.is_active = False
    w.item_number = f"del-{w.id}"
    db.flush()

    db.add(ReglamentWorkHistory(
        work_id=w.id,
        action="deactivated",
        changed_by_id=current_user.id,
        changed_by_name=current_user.full_name or current_user.username,
        reason="Ish o'chirildi",
        changed_at=now,
    ))

    _renumber_section(
        db, section, _active_works_sorted(section), current_user, now,
        "Ish o'chirilgani sababli raqamlar tartiblandi",
        skip_log_ids={w.id},
    )

    db.commit()


# ═══════ 10b. Bo'limdagi ishlar tartibini o'zgartirish (sudrab surish) ═══════
@router.put("/sections/{section_id}/reorder", response_model=ReglamentSectionOut)
def reorder_section_works(
    section_id: int,
    body: WorkReorderBody,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Faol ishlarning yangi tartibini qabul qiladi va punkt raqamlarini shu tartibga
    qarab davriylik diapazoni boshidan qayta beradi.
    """
    user_role = getattr(current_user.role, "value", current_user.role)
    if user_role not in ["admin", "engineer"]:
        raise HTTPException(403, "Faqat muhandis yoki admin tartibni o'zgartira oladi")

    section = db.query(ReglamentSection).filter(ReglamentSection.id == section_id).first()
    if not section:
        raise HTTPException(404, "Bo'lim topilmadi")

    active = _active_works_sorted(section)
    by_id = {w.id: w for w in active}

    if len(set(body.work_ids)) != len(body.work_ids) or set(body.work_ids) != set(by_id):
        raise HTTPException(
            409,
            "Ishlar ro'yxati o'zgargan (boshqa foydalanuvchi o'zgartirgan bo'lishi mumkin). "
            "Sahifani yangilab, qayta urinib ko'ring.",
        )

    ordered = [by_id[i] for i in body.work_ids]
    for idx, w in enumerate(ordered, start=1):
        w.sort_order = idx
    db.flush()

    _renumber_section(
        db, section, ordered, current_user, now_tashkent(),
        "Ishlar tartibi o'zgartirildi",
    )
    db.commit()

    return _section_out(db, section.id)


# ═══════ 11. Ish tarixini ko'rish ═══════
@router.get("/works/{work_id}/history", response_model=list[ReglamentWorkHistoryOut])
def work_history(
    work_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    w = db.query(ReglamentWork).filter(ReglamentWork.id == work_id).first()
    if not w:
        raise HTTPException(404, "Ish topilmadi")

    return (
        db.query(ReglamentWorkHistory)
        .filter(ReglamentWorkHistory.work_id == work_id)
        .order_by(ReglamentWorkHistory.changed_at.desc())
        .all()
    )


# ═══════ 12. Reglamentni o'chirish ═══════
@router.delete("/{reglament_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reglament(
    reglament_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user_role = getattr(current_user.role, "value", current_user.role)
    if user_role != "admin":
        raise HTTPException(403, "Faqat admin reglamentni o'chira oladi")

    r = db.query(Reglament).filter(Reglament.id == reglament_id).first()
    if not r:
        raise HTTPException(404, "Reglament topilmadi")

    db.query(Machine).filter(
        Machine.reglament_id == reglament_id,
        Machine.is_active == True
    ).update(
        {"reglament_id": None},
        synchronize_session=False
    )

    r.is_active = False
    db.commit()