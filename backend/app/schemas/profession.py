from pydantic import BaseModel, Field, ConfigDict


class ProfessionCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)


class ProfessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    is_active: bool