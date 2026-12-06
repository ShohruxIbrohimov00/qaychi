import datetime as dt

from pydantic import Field

from app.schemas.common import InModel, ORMModel


class BrigadeCreate(InModel):
    name: str = Field(min_length=2, max_length=100)
    leader_id: int | None = None


class BrigadeUpdate(InModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    leader_id: int | None = None
    is_active: bool | None = None


class BrigadeOut(ORMModel):
    id: int
    name: str
    leader_id: int | None = None
    is_active: bool = True
    created_at: dt.datetime
    leader_name: str | None = None     
    workers_count: int = 0             