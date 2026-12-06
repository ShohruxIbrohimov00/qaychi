from pydantic import BaseModel, Field

from app.schemas.common import InModel
from app.schemas.user import UserOut

__all__ = ["LoginRequest", "LoginResponse", "UserOut"]


class LoginRequest(InModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=4)


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int | None = None     # soniya
    user: UserOut