from pydantic import BaseModel, Field

class WorkTypeSchema(BaseModel):
    key: str
    label: str
    color: str
    bg: str
    dot: str
    icon: str

class AppSettingsSchema(BaseModel):
    workTypes: list[WorkTypeSchema] = Field(default_factory=list)
    nearLimit: float = 30.0
    toInterval: float = 250.0