import re
from datetime import date, datetime, timedelta
from uuid import UUID

from pydantic import BaseModel, computed_field, field_validator


class VisitorBrief(BaseModel):
    id: UUID
    name: str
    phone: str

    model_config = {"from_attributes": True}


class BookingCreate(BaseModel):
    name: str
    phone: str
    zone_id: UUID
    start_time: datetime
    duration_min: int
    guests_count: int = 1

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        if not re.match(r"^\+?[0-9]{10,15}$", v):
            raise ValueError("Неверный формат телефона")
        return v

    @field_validator("duration_min")
    @classmethod
    def validate_duration(cls, v: int) -> int:
        if v < 30:
            raise ValueError("Минимальная длительность бронирования — 30 минут")
        return v

    @field_validator("guests_count")
    @classmethod
    def validate_guests(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Минимум 1 гость")
        return v


class BookingPublicResponse(BaseModel):
    id: UUID
    zone_id: UUID
    zone_name: str | None = None
    start_time: datetime
    duration_min: int
    guests_count: int
    status: str
    created_at: datetime

    @computed_field
    @property
    def end_time(self) -> datetime:
        return self.start_time + timedelta(minutes=self.duration_min)

    model_config = {"from_attributes": True}


class BookingAdminResponse(BaseModel):
    id: UUID
    zone_id: UUID
    zone_name: str | None = None
    visitor_id: UUID
    visitor: VisitorBrief
    start_time: datetime
    duration_min: int
    guests_count: int
    status: str
    seen_at: datetime | None = None
    created_at: datetime

    @computed_field
    @property
    def end_time(self) -> datetime:
        return self.start_time + timedelta(minutes=self.duration_min)

    @computed_field
    @property
    def is_new(self) -> bool:
        return self.seen_at is None

    model_config = {"from_attributes": True}


class BookingUpdate(BaseModel):
    status: str | None = None


class BookingSlot(BaseModel):
    start_time: datetime
    end_time: datetime
    guests_occupied: int


class ZoneAvailabilityResponse(BaseModel):
    zone_id: UUID
    date: date
    capacity: int
    occupied_slots: list[BookingSlot]
