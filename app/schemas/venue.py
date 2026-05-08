from uuid import UUID
from typing import Any

from pydantic import BaseModel


class VenueResponse(BaseModel):
    id: UUID
    name: str
    description: str | None = None
    address: str | None = None
    phone: str | None = None
    vk_url: str | None = None
    working_hours: str | None = None
    tariff_info: dict[str, Any] | None = None

    model_config = {"from_attributes": True}


class VenueUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    address: str | None = None
    phone: str | None = None
    vk_url: str | None = None
    working_hours: str | None = None
    tariff_info: dict[str, Any] | None = None
