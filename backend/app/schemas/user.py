from pydantic import Field, model_validator

from app.models import UserRole
from app.schemas.common import InModel, ORMModel


class UserOut(ORMModel):
    id: int
    username: str
    full_name: str
    role: UserRole
    is_active: bool = True
    can_edit_norms: bool = False
    can_revise_approved_acts: bool = False


class UserCreate(InModel):
    username: str = Field(min_length=3, max_length=50)
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=6, max_length=128)
    role: UserRole = UserRole.WORKER
    can_edit_norms: bool = False
    can_revise_approved_acts: bool = False


class UserUpdate(InModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    role: UserRole | None = None
    is_active: bool | None = None
    can_edit_norms: bool | None = None
    can_revise_approved_acts: bool | None = None
    password: str | None = Field(default=None, min_length=6, max_length=128)


class PasswordChange(InModel):
    old_password: str
    new_password: str = Field(min_length=6, max_length=128)

    @model_validator(mode="after")
    def _differs(self):
        if self.old_password == self.new_password:
            raise ValueError("Yangi parol eskisidan farq qilishi kerak")
        return self