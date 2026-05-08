from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.core.exceptions import ConflictError, NotFoundError
from app.database import get_db
from app.models.event_category import EventCategory
from app.models.user import User
from app.schemas.event_category import EventCategoryCreate, EventCategoryResponse, EventCategoryUpdate

router = APIRouter()


def _get_or_404(cat_id: UUID, db: Session) -> EventCategory:
    cat = db.query(EventCategory).filter(EventCategory.id == cat_id).first()
    if not cat:
        raise NotFoundError("Категория не найдена")
    return cat


@router.get("/admin/event-categories", response_model=list[EventCategoryResponse], tags=["Admin: Event Categories"])
def list_categories(
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    return db.query(EventCategory).order_by(EventCategory.name).all()


@router.post("/admin/event-categories", response_model=EventCategoryResponse, status_code=201, tags=["Admin: Event Categories"])
def create_category(
    body: EventCategoryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    existing = db.query(EventCategory).filter(EventCategory.name == body.name).first()
    if existing:
        raise ConflictError("Категория с таким названием уже существует")
    cat = EventCategory(name=body.name)
    db.add(cat)
    db.flush()
    return cat


@router.patch("/admin/event-categories/{cat_id}", response_model=EventCategoryResponse, tags=["Admin: Event Categories"])
def update_category(
    cat_id: UUID,
    body: EventCategoryUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    cat = _get_or_404(cat_id, db)
    cat.name = body.name
    db.flush()
    return cat


@router.delete("/admin/event-categories/{cat_id}", status_code=204, tags=["Admin: Event Categories"])
def delete_category(
    cat_id: UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("owner")),
):
    cat = _get_or_404(cat_id, db)
    db.delete(cat)
    db.flush()
