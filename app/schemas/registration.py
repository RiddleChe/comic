import re
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, computed_field, field_validator


class RegistrationCreate(BaseModel):
    name: str
    phone: str

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        if not re.match(r"^\+?[0-9]{10,15}$", v):
            raise ValueError("Неверный формат телефона")
        return v


class RegistrationPublicResponse(BaseModel):
    id: UUID
    event_id: UUID
    event_title: str | None = None
    event_date: datetime | None = None
    visitor_name: str | None = None
    phone: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class VisitorBrief(BaseModel):
    id: UUID
    name: str
    phone: str

    model_config = {"from_attributes": True}


class RegistrationAdminResponse(BaseModel):
    id: UUID
    event_id: UUID
    visitor_id: UUID
    visitor: VisitorBrief
    attended: bool
    seen_at: datetime | None = None
    created_at: datetime

    @computed_field
    @property
    def is_new(self) -> bool:
        return self.seen_at is None

    model_config = {"from_attributes": True}


class AttendanceUpdate(BaseModel):
    attended: bool
