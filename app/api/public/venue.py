import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.models.venue import Venue
from app.schemas.venue import VenueResponse

router = APIRouter()


@router.get("/venue", response_model=VenueResponse, tags=["Public: Venue"])
def get_venue(db: Session = Depends(get_db)):
    venue = db.query(Venue).filter(Venue.id == uuid.UUID(settings.venue_id)).first()
    if not venue:
        raise NotFoundError("Заведение не найдено")
    return venue
