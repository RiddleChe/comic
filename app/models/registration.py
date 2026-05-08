import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, Boolean, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Registration(Base):
    __tablename__ = "registrations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), ForeignKey("events.id"), nullable=False)
    visitor_id = Column(UUID(as_uuid=True), ForeignKey("visitors.id"), nullable=False)
    attended = Column(Boolean, default=False, nullable=False)
    seen_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    __table_args__ = (UniqueConstraint("event_id", "visitor_id", name="uq_registration_event_visitor"),)

    visitor = relationship("Visitor", foreign_keys=[visitor_id])
    event = relationship("Event", foreign_keys=[event_id])

    @property
    def event_title(self) -> str | None:
        return self.event.title if self.event else None

    @property
    def event_date(self):
        return self.event.event_date if self.event else None

    @property
    def visitor_name(self) -> str | None:
        return self.visitor.name if self.visitor else None

    @property
    def phone(self) -> str | None:
        return self.visitor.phone if self.visitor else None
