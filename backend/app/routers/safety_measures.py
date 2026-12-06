# app/routers/safety_measures.py
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import SafetyMeasure, User, UserRole, ReglamentWork
from app.schemas.safety_measure import (
    SafetyMeasureOut, SafetyMeasureCreate, SafetyMeasureUpdate,
    BriefingResolveIn, BriefingResolveOut, BriefingItemOut,
)
from app.core.deps import get_current_user

router = APIRouter(prefix="/api/safety-measures", tags=["safety-measures"])


def _require_safety_officer(user: User):
    """Mehnat muhofazasi muhandisi yoki admin ruxsati"""
    role_val = getattr(user.role, "value", user.role)
    if role_val not in ["admin", "engineer", "chief"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Xavfsizlik qoidalarini faqat muhandis yoki admin boshqara oladi"
        )


# 1. Ro'yxatni olish
@router.get("", response_model=list[SafetyMeasureOut])
def list_measures(
    search: str | None = Query(None, description="Qidiruv (nomi yoki kodi bo'yicha)"),
    active_only: bool = Query(True),
    hazard_group: int | None = Query(None, ge=1, le=3, description="Xavf guruhi bo'yicha filtr"),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Xavfsizlik qoidalari ro'yxati"""
    q = db.query(SafetyMeasure)
    if active_only:
        q = q.filter(SafetyMeasure.is_active == True)
    if hazard_group:
        q = q.filter(SafetyMeasure.hazard_group == hazard_group)
    if search and search.strip():
        like = f"%{search.strip().lower()}%"
        q = q.filter(
            (SafetyMeasure.title.ilike(like)) |
            (SafetyMeasure.code.ilike(like)) |
            (SafetyMeasure.description.ilike(like))
        )
    return q.order_by(SafetyMeasure.hazard_group.desc(), SafetyMeasure.title).all()


# 2. Bir nechta ish uchun kerakli instruktajlarni hisoblash (1/2/3-guruh mantiqi)
@router.post("/resolve-briefing", response_model=BriefingResolveOut)
def resolve_briefing(
    body: BriefingResolveIn,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """
    1-guruh: barcha 1-guruh ishlar uchun bitta qoida (birinchi tanlangan ishniki).
    2-guruh: takrorlanmas qoidalar, har biri bir marta.
    3-guruh: har bir ish uchun alohida qoida.
    """
    works = (
        db.query(ReglamentWork)
        .filter(ReglamentWork.id.in_(body.work_ids), ReglamentWork.is_active == True)
        .all()
    )
    by_id = {w.id: w for w in works}
    ordered = [by_id[i] for i in dict.fromkeys(body.work_ids) if i in by_id]  # tanlov tartibi

    measure_ids = {w.safety_measure_id for w in ordered if w.safety_measure_id}
    measures = {
        m.id: m
        for m in db.query(SafetyMeasure).filter(SafetyMeasure.id.in_(measure_ids)).all()
    } if measure_ids else {}

    skipped: list[int] = [i for i in body.work_ids if i not in by_id]
    g1: list[tuple[ReglamentWork, SafetyMeasure]] = []
    g2: dict[int, list[ReglamentWork]] = {}
    g3: list[tuple[ReglamentWork, SafetyMeasure]] = []

    for w in ordered:
        m = measures.get(w.safety_measure_id) if w.safety_measure_id else None
        if not m:
            skipped.append(w.id)
            continue
        if m.hazard_group == 3:
            g3.append((w, m))
        elif m.hazard_group == 2:
            g2.setdefault(m.id, []).append(w)
        else:
            g1.append((w, m))

    items: list[BriefingItemOut] = []

    # 3-guruh: har bir ish alohida
    for w, m in g3:
        items.append(BriefingItemOut(
            hazard_group=3, measure=m, work_ids=[w.id], work_names=[w.name],
        ))

    # 2-guruh: qoida bo'yicha guruhlab, bir marta
    for mid, ws in g2.items():
        items.append(BriefingItemOut(
            hazard_group=2, measure=measures[mid],
            work_ids=[w.id for w in ws], work_names=[w.name for w in ws],
        ))

    # 1-guruh: hammasi uchun bitta (birinchisi)
    if g1:
        items.append(BriefingItemOut(
            hazard_group=1, measure=g1[0][1],
            work_ids=[w.id for w, _ in g1], work_names=[w.name for w, _ in g1],
        ))

    return BriefingResolveOut(items=items, skipped_work_ids=skipped)


# 3. Bitta qoidani olish
@router.get("/{measure_id}", response_model=SafetyMeasureOut)
def get_measure(measure_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Bitta qoidani batafsil ko'rish"""
    m = db.query(SafetyMeasure).filter(SafetyMeasure.id == measure_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Xavfsizlik qoidasi topilmadi")
    return m


# 4. Yangi qoida yaratish (Unikal kod tekshiruvi bilan)
@router.post("", response_model=SafetyMeasureOut, status_code=status.HTTP_201_CREATED)
def create_measure(
    body: SafetyMeasureCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_safety_officer(current_user)

    clean_code = body.code.strip() if body.code else None
    clean_title = body.title.strip()

    if len(clean_title) < 3:
        raise HTTPException(
            status_code=422,
            detail="Qoida sarlavhasi kamida 3 ta belgidan iborat bo'lishi kerak"
        )

    if clean_code:
        existing = db.query(SafetyMeasure).filter(
            SafetyMeasure.code.ilike(clean_code),
            SafetyMeasure.is_active == True
        ).first()
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"'{clean_code}' kodi allaqachon boshqa qoidada ({existing.title}) mavjud!"
            )

    m = SafetyMeasure(
        code=clean_code,
        title=clean_title,
        description=body.description.strip() if body.description else None,
        content=body.content.strip(),
        hazard_group=body.hazard_group,
        is_active=True,
        created_by_id=current_user.id,
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


# 5. Tahrirlash
@router.patch("/{measure_id}", response_model=SafetyMeasureOut)
def update_measure(
    measure_id: int,
    body: SafetyMeasureUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_safety_officer(current_user)

    m = db.query(SafetyMeasure).filter(SafetyMeasure.id == measure_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Xavfsizlik qoidasi topilmadi")

    update_data = body.model_dump(exclude_unset=True)

    # hazard_group None bo'lib kelsa e'tiborsiz qoldiramiz (NOT NULL ustun)
    if "hazard_group" in update_data and update_data["hazard_group"] is None:
        update_data.pop("hazard_group")

    if "code" in update_data and update_data["code"]:
        clean_code = update_data["code"].strip()
        existing = db.query(SafetyMeasure).filter(
            SafetyMeasure.code.ilike(clean_code),
            SafetyMeasure.id != measure_id,
            SafetyMeasure.is_active == True
        ).first()
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"'{clean_code}' kodi boshqa qoidada mavjud!"
            )
        update_data["code"] = clean_code

    for k, v in update_data.items():
        if isinstance(v, str):
            v = v.strip()
        setattr(m, k, v)

    db.commit()
    db.refresh(m)
    return m


# 6. O'chirish (Soft delete va reglament bog'lanishi tekshiruvi bilan)
@router.delete("/{measure_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_measure(
    measure_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _require_safety_officer(current_user)

    m = db.query(SafetyMeasure).filter(SafetyMeasure.id == measure_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Xavfsizlik qoidasi topilmadi")

    linked_work = db.query(ReglamentWork).filter(
        ReglamentWork.safety_measure_id == measure_id,
        ReglamentWork.is_active == True
    ).first()
    if linked_work:
        raise HTTPException(
            status_code=400,
            detail=f"Ushbu qoidani o'chirib bo'lmaydi! U '{linked_work.name}' reglament ishiga biriktirilgan. Avval o'sha ishdan qoidani uzing."
        )

    m.is_active = False
    db.commit()