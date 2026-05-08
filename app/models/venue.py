import uuid
from sqlalchemy import Column, String, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from app.database import Base


class Venue(Base):
    __tablename__ = "venues"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    address = Column(Text)
    phone = Column(String(20))
    vk_url = Column(String(255))
    working_hours = Column(String(100))
    tariff_info = Column(JSONB)
