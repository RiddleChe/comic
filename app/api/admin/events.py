import uuid
from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.config import settings
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.models.event import Event
from app.models.user import User
from app.schemas.event import EventAdminResponse, EventCreate, EventUpdate

router = APIRouter()


def _get_or_404(event_id: UUID, db: Session) -> Event:
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise NotFoundError("Мероприятие не найдено")
    return event


@router.get("/admin/events", response_model=list[EventAdminResponse], tags=["Admin: Events"])
def list_events(
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    return (
        db.query(Event)
        .filter(Event.venue_id == uuid.UUID(settings.venue_id))
        .order_by(Event.event_date)
        .all()
    )


@router.post("/admin/events", response_model=EventAdminResponse, status_code=201, tags=["Admin: Events"])
def create_event(
    body: EventCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    event = Event(venue_id=uuid.UUID(settings.venue_id), **body.model_dump())
    db.add(event)
    db.flush()
    return event


@router.patch("/admin/events/{event_id}", response_model=EventAdminResponse, tags=["Admin: Events"])
def update_event(
    event_id: UUID,
    body: EventUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    event = _get_or_404(event_id, db)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(event, field, value)
    event.updated_at = datetime.now(timezone.utc)
    db.flush()
    return event


@router.patch("/admin/events/{event_id}/publish", response_model=EventAdminResponse, tags=["Admin: Events"])
def publish_event(
    event_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    event = _get_or_404(event_id, db)
    event.is_published = True
    event.updated_at = datetime.now(timezone.utc)
    db.flush()
    return event


@router.delete("/admin/events/{event_id}", status_code=204, tags=["Admin: Events"])
def delete_event(
    event_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    event = _get_or_404(event_id, db)
    db.delete(event)
    db.flush()
