from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class EventPublicResponse(BaseModel):
    id: UUID
    venue_id: UUID
    category_id: UUID | None = None
    category_name: str | None = None
    title: str
    description: str | None = None
    event_date: datetime
    max_participants: int | None = None
    registered_count: int = 0
    available_spots: int | None = None

    model_config = {"from_attributes": True}


class EventAdminResponse(EventPublicResponse):
    is_published: bool
    created_at: datetime
    updated_at: datetime


class EventCreate(BaseModel):
    category_id: UUID | None = None
    title: str
    description: str | None = None
    event_date: datetime
    max_participants: int | None = None
    is_published: bool = False


class EventUpdate(BaseModel):
    category_id: UUID | None = None
    title: str | None = None
    description: str | None = None
    event_date: datetime | None = None
    max_participants: int | None = None
    is_published: bool | None = None
