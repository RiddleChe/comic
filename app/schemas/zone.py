from uuid import UUID

from pydantic import BaseModel


class ZoneResponse(BaseModel):
    id: UUID
    name: str
    capacity: int
    description: str | None = None
    is_active: bool

    model_config = {"from_attributes": True}


class ZoneCreate(BaseModel):
    name: str
    capacity: int
    description: str | None = None


class ZoneUpdate(BaseModel):
    name: str | None = None
    capacity: int | None = None
    description: str | None = None
    is_active: bool | None = None
