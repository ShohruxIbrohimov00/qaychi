from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import RoleMetadata, UserRole, User
from app.schemas.roles import RoleOut, RoleUpdate
from app.core.deps import get_current_user, require_admin

# Faqat /api prefiksi qo'shildi, main.py ga mos bo'lishi uchun
router = APIRouter(prefix="/api/roles", tags=["Roles"])


@router.get("", response_model=list[RoleOut])
def list_roles(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mavjud rollarni olish. Nom va tavsiflar faqat sozlamalardan (bazadan) olinadi."""
    metadata = {item.code: item for item in db.query(RoleMetadata).all()}

    result = []
    for role in UserRole:
        item = metadata.get(role.value)
        result.append(
            RoleOut(
                code=role,
                name=(item.name if item and item.name else role.value),
                description=(item.description if item and item.description else ""),
            )
        )
    return result


@router.patch("/{code}", response_model=RoleOut)
def update_role(
    code: UserRole,
    payload: RoleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Mavjud rol nomi va tavsifini yangilash (Sozlamalar sahifasidan kiritiladi)."""
    name = payload.name.strip()
    description = payload.description.strip()

    if len(name) < 2:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Rol nomi kamida 2 ta belgidan iborat bo'lishi kerak",
        )

    role_metadata = (
        db.query(RoleMetadata)
        .filter(RoleMetadata.code == code.value)
        .first()
    )

    if role_metadata is None:
        role_metadata = RoleMetadata(code=code.value, name=name, description=description)
        db.add(role_metadata)
    else:
        role_metadata.name = name
        role_metadata.description = description

    try:
        db.commit()
        db.refresh(role_metadata)
    except Exception:
        db.rollback()
        raise

    return RoleOut(
        code=code,
        name=role_metadata.name,
        description=role_metadata.description or "",
    )