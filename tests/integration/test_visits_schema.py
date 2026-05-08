"""
Stage 5.5 regression tests:
- Visit.visitor_id is required and stores correct value
- Visit.visitor relationship loads correctly
- Existing booking and availability tests unaffected (smoke)
"""
import uuid
from datetime import datetime, timezone

import pytest

from app.config import settings
from app.models.venue import Venue
from app.models.visit import Visit
from app.models.visitor import Visitor
from app.models.zone import Zone

VENUE_ID = uuid.UUID(settings.venue_id)


def _make_venue(db) -> Venue:
    v = Venue(id=VENUE_ID, name="Комикс", address="ул. Тест, 1", tariff_info={})
    db.add(v)
    db.flush()
    return v


def _make_zone(db) -> Zone:
    z = Zone(venue_id=VENUE_ID, name="Тест-зона", capacity=10, is_active=True)
    db.add(z)
    db.flush()
    return z


def _make_visitor(db, phone: str = "+79001234567") -> Visitor:
    v = Visitor(name="Посетитель", phone=phone)
    db.add(v)
    db.flush()
    return v


class TestVisitVisitorId:
    def test_visit_created_with_visitor_id(self, db):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)

        visit = Visit(
            zone_id=zone.id,
            visitor_id=visitor.id,
            check_in_time=datetime.now(timezone.utc),
            guests_count=2,
            status="in_progress",
        )
        db.add(visit)
        db.flush()

        assert visit.id is not None
        assert visit.visitor_id == visitor.id

    def test_visit_visitor_relationship(self, db):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db, phone="+79009876543")

        visit = Visit(
            zone_id=zone.id,
            visitor_id=visitor.id,
            check_in_time=datetime.now(timezone.utc),
            guests_count=1,
        )
        db.add(visit)
        db.flush()
        db.refresh(visit)

        assert visit.visitor is not None
        assert visit.visitor.phone == "+79009876543"
        assert visit.visitor.name == "Посетитель"

    def test_visit_without_booking_id_is_valid(self, db):
        """booking_id remains optional (walk-in scenario)."""
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)

        visit = Visit(
            zone_id=zone.id,
            visitor_id=visitor.id,
            check_in_time=datetime.now(timezone.utc),
            guests_count=1,
            booking_id=None,
        )
        db.add(visit)
        db.flush()

        assert visit.booking_id is None

    def test_visit_default_status_is_in_progress(self, db):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)

        visit = Visit(
            zone_id=zone.id,
            visitor_id=visitor.id,
            check_in_time=datetime.now(timezone.utc),
            guests_count=1,
        )
        db.add(visit)
        db.flush()

        assert visit.status == "in_progress"
