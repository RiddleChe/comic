from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.event import Event
from app.models.registration import Registration
from app.services.visitor_service import get_or_create_by_phone


def register_visitor(
    db: Session,
    event_id: UUID,
    name: str,
    phone: str,
) -> Registration:
    event = db.query(Event).filter(
        Event.id == event_id,
        Event.is_published.is_(True),
    ).first()
    if not event:
        raise NotFoundError("Мероприятие не найдено")

    if event.max_participants:
        current_count = db.query(Registration).filter(
            Registration.event_id == event_id,
        ).count()
        if current_count >= event.max_participants:
            raise ConflictError("Мест нет")

    visitor = get_or_create_by_phone(db, name, phone)

    existing = db.query(Registration).filter(
        Registration.event_id == event_id,
        Registration.visitor_id == visitor.id,
    ).first()
    if existing:
        raise ConflictError("Посетитель уже зарегистрирован на это мероприятие")

    registration = Registration(event_id=event_id, visitor_id=visitor.id)
    db.add(registration)
    db.flush()
    return registration
