from uuid import UUID

from pydantic import BaseModel


class EventCategoryResponse(BaseModel):
    id: UUID
    name: str

    model_config = {"from_attributes": True}


class EventCategoryCreate(BaseModel):
    name: str


class EventCategoryUpdate(BaseModel):
    name: str
