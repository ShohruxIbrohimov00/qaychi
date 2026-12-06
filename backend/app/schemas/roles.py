
from pydantic import Field

from app.models import UserRole
from app.schemas.common import InModel, ORMModel


class RoleOut(ORMModel):
    code: UserRole
    name: str
    description: str


class RoleUpdate(InModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(max_length=500)
