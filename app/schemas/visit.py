import re
from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, field_validator, model_validator


class VisitorBrief(BaseModel):
    id: UUID
    name: str
    phone: str

    model_config = {"from_attributes": True}


class CheckInRequest(BaseModel):
    booking_id: UUID | None = None
    tariff_type: Literal["standard", "group"]
    # Walk-in fields (required when booking_id is None)
    name: str | None = None
    phone: str | None = None
    zone_id: UUID | None = None
    guests_count: int = 1

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str | None) -> str | None:
        if v is not None and not re.match(r"^\+?[0-9]{10,15}$", v):
            raise ValueError("Неверный формат телефона")
        return v

    @field_validator("guests_count")
    @classmethod
    def validate_guests(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Минимум 1 гость")
        return v

    @model_validator(mode="after")
    def validate_walkin_fields(self) -> "CheckInRequest":
        if self.booking_id is None:
            missing = [f for f in ("name", "phone", "zone_id") if not getattr(self, f)]
            if missing:
                raise ValueError(
                    f"Поля {', '.join(missing)} обязательны для check-in без брони"
                )
        return self


class VisitResponse(BaseModel):
    id: UUID
    zone_id: UUID
    visitor_id: UUID
    visitor: VisitorBrief
    booking_id: UUID | None = None
    check_in_time: datetime
    check_out_time: datetime | None = None
    tariff_type: str | None = None
    guests_count: int
    final_price: Decimal | None = None
    calculation_details: dict | None = None
    status: str

    model_config = {"from_attributes": True}


class VisitCalculationResponse(BaseModel):
    visit_id: UUID
    status: str
    check_in_time: datetime
    current_duration_minutes: int
    estimated_price: float | None = None
    calculation_details: dict | None = None
