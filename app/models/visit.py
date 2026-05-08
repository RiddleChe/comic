import uuid
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Numeric, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.database import Base


class Visit(Base):
    __tablename__ = "visits"
    __table_args__ = (
        CheckConstraint(
            "status IN ('in_progress', 'completed', 'cancelled')",
            name="ck_visits_status",
        ),
        CheckConstraint(
            "tariff_type IS NULL OR tariff_type IN ('standard', 'group')",
            name="ck_visits_tariff_type",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    zone_id = Column(UUID(as_uuid=True), ForeignKey("zones.id"), nullable=False)
    visitor_id = Column(UUID(as_uuid=True), ForeignKey("visitors.id"), nullable=False)
    booking_id = Column(UUID(as_uuid=True), ForeignKey("bookings.id"))
    check_in_time = Column(DateTime(timezone=True), nullable=False)
    check_out_time = Column(DateTime(timezone=True))
    tariff_type = Column(String(20))
    guests_count = Column(Integer, nullable=False, default=1)
    final_price = Column(Numeric(10, 2))
    calculation_details = Column(JSONB)
    status = Column(String(20), default="in_progress", nullable=False)

    visitor = relationship("Visitor", foreign_keys=[visitor_id])
