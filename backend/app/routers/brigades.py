from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload, selectinload

from app.database import get_db
from app.models import Brigade, Worker, Shift, ShiftStatus
from app.schemas.brigade import BrigadeCreate, BrigadeUpdate, BrigadeOut
from app.core.deps import get_current_user, require_head_or_admin

router = APIRouter(prefix="/api/brigades", tags=["brigades"])


def _to_out(b: Brigade) -> BrigadeOut:
    """Brigada uchun output (Tezkor va to'g'ri hisob)"""
    leader_name = None
    if b.leader:
        leader_name = b.leader.full_name
    
    # Faol ishchilar soni (barcha faol brigada a'zolari)
    workers_count = len([w for w in b.workers if w.is_active])
    
    return BrigadeOut(
        id=b.id,
        name=b.name,
        leader_id=b.leader_id,
        is_active=b.is_active,
        created_at=b.created_at,
        leader_name=leader_name,
        workers_count=workers_count
    )


@router.get("", response_model=list[BrigadeOut])
def list_brigades(
    active_only: bool = Query(True, description="Faqat faol brigadalar"),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """Brigadalar ro'yxati (Eager loading bilan tezlashtirilgan)"""
    # ✅ N+1 so'rovlar muammosini oldini olish:
    q = db.query(Brigade).options(
        joinedload(Brigade.leader),
        selectinload(Brigade.workers)
    )
    
    if active_only:
        q = q.filter(Brigade.is_active == True)
    
    brigades = q.order_by(Brigade.name).all()
    return [_to_out(b) for b in brigades]


@router.get("/{brigade_id}", response_model=BrigadeOut)
def get_brigade(brigade_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Brigada batafsil ma'lumoti"""
    b = db.query(Brigade).options(
        joinedload(Brigade.leader),
        selectinload(Brigade.workers)
    ).filter(Brigade.id == brigade_id).first()
    
    if not b:
        raise HTTPException(404, "Brigada topilmadi")
    return _to_out(b)


@router.post("", response_model=BrigadeOut, status_code=status.HTTP_201_CREATED)
def create_brigade(
    body: BrigadeCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_head_or_admin)
):
    """Yangi brigada yaratish"""
    clean_name = body.name.strip()
    if not clean_name:
        raise HTTPException(400, "Brigada nomi bo'sh bo'lishi mumkin emas")

    # Unikal nom tekshiruvi
    existing = db.query(Brigade).filter(Brigade.name.ilike(clean_name)).first()
    if existing:
        raise HTTPException(400, f"'{clean_name}' nomli brigada allaqachon mavjud")
    
    # Leader mavjudligini tekshirish
    if body.leader_id:
        leader = db.query(Worker).filter(
            Worker.id == body.leader_id,
            Worker.is_active == True
        ).first()
        if not leader:
            raise HTTPException(400, "Brigada boshlig'i sifatida tanlangan ishchi topilmadi yoki nofaol")
    
    b = Brigade(
        name=clean_name,
        leader_id=body.leader_id,
        is_active=True
    )
    db.add(b)
    db.commit()
    db.refresh(b)
    
    return _to_out(b)


@router.patch("/{brigade_id}", response_model=BrigadeOut)
def update_brigade(
    brigade_id: int,
    body: BrigadeUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_head_or_admin)
):
    """Brigadani tahrirlash"""
    b = db.query(Brigade).options(
        joinedload(Brigade.leader),
        selectinload(Brigade.workers)
    ).filter(Brigade.id == brigade_id).first()
    
    if not b:
        raise HTTPException(404, "Brigada topilmadi")
    
    # Nom o'zgarsa unikal tekshirish
    if body.name:
        clean_name = body.name.strip()
        if clean_name.lower() != b.name.lower():
            existing = db.query(Brigade).filter(
                Brigade.name.ilike(clean_name),
                Brigade.id != brigade_id
            ).first()
            if existing:
                raise HTTPException(400, f"'{clean_name}' nomli brigada allaqachon mavjud")
        b.name = clean_name
    
    # Leader o'zgarsa tekshirish
    if body.leader_id is not None:
        if body.leader_id != b.leader_id:
            if body.leader_id != 0:
                leader = db.query(Worker).filter(
                    Worker.id == body.leader_id,
                    Worker.is_active == True
                ).first()
                if not leader:
                    raise HTTPException(400, "Brigada boshlig'i sifatida tanlangan ishchi topilmadi yoki nofaol")
                b.leader_id = body.leader_id
            else:
                b.leader_id = None
    
    if body.is_active is not None:
        b.is_active = body.is_active

    db.commit()
    db.refresh(b)
    
    return _to_out(b)


@router.delete("/{brigade_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_brigade(
    brigade_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_head_or_admin)
):
    """Brigadani o'chirish (soft delete)"""
    b = db.query(Brigade).options(selectinload(Brigade.workers)).filter(Brigade.id == brigade_id).first()
    if not b:
        raise HTTPException(404, "Brigada topilmadi")
    
    # 🛑 XAVFSIZLIK: Faol ochiq smenasi bor brigadani o'chirib bo'lmaydi!
    active_shift = db.query(Shift).filter(
        Shift.brigade_id == brigade_id,
        Shift.status == ShiftStatus.OPEN
    ).first()
    if active_shift:
        raise HTTPException(
            status_code=400,
            detail=f"Ushbu brigadada hozirda ochiq smena mavjud ({active_shift.shift_date}). Avval smenani yoping!"
        )

    # Soft delete - tarix saqlanadi
    b.is_active = False
    
    # Brigada bilan bog'liq ishchilarni ajratish
    for worker in b.workers:
        if worker.is_active:
            worker.brigade_id = None
    
    db.commit()