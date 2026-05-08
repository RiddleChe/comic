"""Integration tests for Stage 8 — Dashboard."""
import uuid
from datetime import datetime, timedelta, timezone

from app.config import settings
from app.core.timezone import now_moscow
from app.models.booking import Booking
from app.models.event import Event
from app.models.registration import Registration
from app.models.venue import Venue
from app.models.visit import Visit
from app.models.visitor import Visitor
from app.models.zone import Zone

VENUE_ID = uuid.UUID(settings.venue_id)


# ─── helpers ────────────────────────────────────────────────────────────────


def _make_venue(db) -> Venue:
    v = Venue(id=VENUE_ID, name="Комикс", address="ул. Тест, 1", tariff_info={})
    db.add(v)
    db.flush()
    return v


def _make_zone(db, name: str = "Зона", capacity: int = 10) -> Zone:
    z = Zone(venue_id=VENUE_ID, name=name, capacity=capacity, is_active=True)
    db.add(z)
    db.flush()
    return z


def _make_visitor(db, phone: str = "+79001234567") -> Visitor:
    v = Visitor(name="Посетитель", phone=phone)
    db.add(v)
    db.flush()
    return v


def _today_at(hour: int = 12):
    today_msk = now_moscow().replace(hour=0, minute=0, second=0, microsecond=0)
    return today_msk + timedelta(hours=hour)


def _make_booking(db, zone: Zone, visitor: Visitor, *, today: bool = True, seen: bool = False) -> Booking:
    start = _today_at(14) if today else datetime.now(timezone.utc) + timedelta(days=3)
    b = Booking(
        zone_id=zone.id,
        visitor_id=visitor.id,
        start_time=start,
        duration_min=60,
        guests_count=2,
        status="confirmed",
        seen_at=datetime.now(timezone.utc) if seen else None,
    )
    db.add(b)
    db.flush()
    return b


def _make_booking_now(db, zone: Zone, visitor: Visitor, guests_count: int = 2) -> Booking:
    """Creates a booking that started 30 min ago and ends in 30 min (currently active)."""
    start = datetime.now(timezone.utc) - timedelta(minutes=30)
    b = Booking(
        zone_id=zone.id,
        visitor_id=visitor.id,
        start_time=start,
        duration_min=60,
        guests_count=guests_count,
        status="confirmed",
    )
    db.add(b)
    db.flush()
    return b


def _make_event(db, *, days_ahead: int = 3, max_participants: int | None = 10) -> Event:
    e = Event(
        venue_id=VENUE_ID,
        title="Тест-ивент",
        event_date=datetime.now(timezone.utc) + timedelta(days=days_ahead),
        is_published=True,
        max_participants=max_participants,
    )
    db.add(e)
    db.flush()
    return e


def _make_registration(db, event: Event, visitor: Visitor, attended: bool = False) -> Registration:
    r = Registration(event_id=event.id, visitor_id=visitor.id, attended=attended)
    db.add(r)
    db.flush()
    return r


def _make_visit(db, zone: Zone, visitor: Visitor, guests_count: int = 1) -> Visit:
    v = Visit(
        zone_id=zone.id,
        visitor_id=visitor.id,
        check_in_time=datetime.now(timezone.utc) - timedelta(minutes=30),
        guests_count=guests_count,
        tariff_type="standard",
        status="in_progress",
    )
    db.add(v)
    db.flush()
    return v


# ─── GET /api/v1/admin/dashboard ─────────────────────────────────────────────


class TestDashboardStructure:
    def test_returns_three_widgets(self, client, db, owner_headers):
        _make_venue(db)
        response = client.get("/api/v1/admin/dashboard", headers=owner_headers)
        assert response.status_code == 200
        data = response.json()
        assert "bookings_today" in data
        assert "upcoming_events" in data
        assert "zone_occupancy" in data

    def test_admin_role_can_access(self, client, db, admin_headers):
        _make_venue(db)
        response = client.get("/api/v1/admin/dashboard", headers=admin_headers)
        assert response.status_code == 200

    def test_requires_auth(self, client):
        assert client.get("/api/v1/admin/dashboard").status_code == 401


class TestBookingsTodayWidget:
    def test_counts_todays_bookings(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        v1 = _make_visitor(db, "+79001111111")
        v2 = _make_visitor(db, "+79002222222")
        _make_booking(db, zone, v1, today=True)
        _make_booking(db, zone, v2, today=True)

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        assert data["bookings_today"]["count"] == 2

    def test_excludes_future_day_bookings(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        _make_booking(db, zone, visitor, today=False)  # 3 days ahead

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        assert data["bookings_today"]["count"] == 0

    def test_new_count_counts_unseen(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        v1 = _make_visitor(db, "+79001111111")
        v2 = _make_visitor(db, "+79002222222")
        _make_booking(db, zone, v1, today=True, seen=False)  # new
        _make_booking(db, zone, v2, today=True, seen=True)   # seen

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        assert data["bookings_today"]["new_count"] == 1

    def test_booking_includes_visitor_info(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db, "+79001234567")
        _make_booking(db, zone, visitor)

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        bookings = data["bookings_today"]["bookings"]
        assert len(bookings) == 1
        assert bookings[0]["visitor"]["phone"] == "+79001234567"


class TestUpcomingEventsWidget:
    def test_shows_events_in_next_7_days(self, client, db, owner_headers):
        _make_venue(db)
        _make_event(db, days_ahead=3)
        _make_event(db, days_ahead=6)

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        assert len(data["upcoming_events"]) == 2

    def test_excludes_events_beyond_7_days(self, client, db, owner_headers):
        _make_venue(db)
        _make_event(db, days_ahead=8)

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        assert len(data["upcoming_events"]) == 0

    def test_excludes_unpublished_events(self, client, db, owner_headers):
        _make_venue(db)
        e = _make_event(db, days_ahead=3)
        e.is_published = False
        db.flush()

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        assert len(data["upcoming_events"]) == 0

    def test_shows_registration_count(self, client, db, owner_headers):
        _make_venue(db)
        event = _make_event(db, days_ahead=3, max_participants=10)
        v1 = _make_visitor(db, "+79001111111")
        v2 = _make_visitor(db, "+79002222222")
        _make_registration(db, event, v1)
        _make_registration(db, event, v2)

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        ev = data["upcoming_events"][0]
        assert ev["registered_count"] == 2
        assert ev["free_spots"] == 8  # 10 - 2

    def test_shows_attended_count(self, client, db, owner_headers):
        _make_venue(db)
        event = _make_event(db, days_ahead=3)
        v1 = _make_visitor(db, "+79001111111")
        v2 = _make_visitor(db, "+79002222222")
        _make_registration(db, event, v1, attended=True)
        _make_registration(db, event, v2, attended=False)

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        ev = data["upcoming_events"][0]
        assert ev["attended_count"] == 1

    def test_free_spots_none_when_no_limit(self, client, db, owner_headers):
        _make_venue(db)
        _make_event(db, days_ahead=3, max_participants=None)

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        assert data["upcoming_events"][0]["free_spots"] is None


class TestZoneOccupancyWidget:
    def test_shows_active_zones(self, client, db, owner_headers):
        _make_venue(db)
        _make_zone(db, name="Зона А", capacity=10)
        _make_zone(db, name="Зона Б", capacity=5)

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        assert len(data["zone_occupancy"]) == 2

    def test_excludes_inactive_zones(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db, capacity=10)
        zone.is_active = False
        db.flush()

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        assert len(data["zone_occupancy"]) == 0

    def test_occupancy_percent_reflects_active_visits(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db, capacity=10)
        visitor = _make_visitor(db)
        _make_visit(db, zone, visitor, guests_count=5)  # 5 out of 10 = 50%

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        zone_data = data["zone_occupancy"][0]
        assert zone_data["active_visitors"] == 5
        assert zone_data["occupancy_percent"] == 50.0

    def test_currently_booked_guests(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        v1 = _make_visitor(db, "+79001111111")
        v2 = _make_visitor(db, "+79002222222")
        _make_booking_now(db, zone, v1, guests_count=2)        # happening right now
        _make_booking(db, zone, v2, today=False)               # future, not now

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        assert data["zone_occupancy"][0]["currently_booked_guests"] == 2

    def test_zero_occupancy_when_no_visits(self, client, db, owner_headers):
        _make_venue(db)
        _make_zone(db, capacity=10)

        data = client.get("/api/v1/admin/dashboard", headers=owner_headers).json()
        zone_data = data["zone_occupancy"][0]
        assert zone_data["active_visitors"] == 0
        assert zone_data["occupancy_percent"] == 0.0
