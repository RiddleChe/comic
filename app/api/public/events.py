import uuid
from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import settings
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.models.event import Event
from app.models.event_category import EventCategory
from app.models.registration import Registration
from app.schemas.event import EventPublicResponse
from app.schemas.event_category import EventCategoryResponse

router = APIRouter()


def _enrich_event(event: Event, db: Session) -> dict:
    registered_count = (
        db.query(func.count(Registration.id))
        .filter(Registration.event_id == event.id)
        .scalar()
    ) or 0
    available_spots = (
        (event.max_participants - registered_count) if event.max_participants else None
    )
    category_name = event.category.name if event.category else None
    return {
        "id": event.id,
        "venue_id": event.venue_id,
        "category_id": event.category_id,
        "category_name": category_name,
        "title": event.title,
        "description": event.description,
        "event_date": event.event_date,
        "max_participants": event.max_participants,
        "registered_count": registered_count,
        "available_spots": available_spots,
    }


@router.get("/event-categories", response_model=list[EventCategoryResponse], tags=["Public: Events"])
def get_event_categories(db: Session = Depends(get_db)):
    return db.query(EventCategory).order_by(EventCategory.name).all()


@router.get("/events", response_model=list[EventPublicResponse], tags=["Public: Events"])
def get_events(
    db: Session = Depends(get_db),
    category_id: Optional[UUID] = Query(None),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
):
    query = db.query(Event).filter(
        Event.venue_id == uuid.UUID(settings.venue_id),
        Event.is_published.is_(True),
    )
    if category_id:
        query = query.filter(Event.category_id == category_id)
    if date_from:
        query = query.filter(Event.event_date >= date_from)
    if date_to:
        query = query.filter(Event.event_date <= date_to)
    events = query.order_by(Event.event_date).all()
    return [_enrich_event(e, db) for e in events]


@router.get("/events/{event_id}", response_model=EventPublicResponse, tags=["Public: Events"])
def get_event(event_id: UUID, db: Session = Depends(get_db)):
    event = db.query(Event).filter(
        Event.id == event_id,
        Event.is_published.is_(True),
    ).first()
    if not event:
        raise NotFoundError("Мероприятие не найдено")
    return _enrich_event(event, db)
