import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'confirmed', 'cancelled', 'completed', 'no_show')",
            name="ck_bookings_status",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    zone_id = Column(UUID(as_uuid=True), ForeignKey("zones.id"), nullable=False)
    visitor_id = Column(UUID(as_uuid=True), ForeignKey("visitors.id"), nullable=False)
    start_time = Column(DateTime(timezone=True), nullable=False)
    duration_min = Column(Integer, nullable=False)
    guests_count = Column(Integer, nullable=False, default=1)
    status = Column(String(20), default="pending", nullable=False)
    seen_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    visitor = relationship("Visitor", foreign_keys=[visitor_id])
    zone = relationship("Zone", foreign_keys=[zone_id])

    @property
    def zone_name(self) -> str | None:
        return self.zone.name if self.zone else None
