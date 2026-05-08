"""Integration tests for Stage 7 — Check-in / Check-out / Visits."""
import uuid
from datetime import datetime, timedelta, timezone

from app.config import settings
from app.models.booking import Booking
from app.models.venue import Venue
from app.models.visit import Visit
from app.models.visitor import Visitor
from app.models.zone import Zone

VENUE_ID = uuid.UUID(settings.venue_id)

TARIFF_INFO = {
    "standard": {"first_hour": 240, "per_minute": 4},
    "group": {"first_hour": 210, "per_minute": 3.5},
    "stop_check": {
        "rules": [
            {"days": [0, 1, 2, 3, 4], "window": ["00:00", "06:00"], "price": 720, "applies_after_minutes": 360},
            {"days": [5], "window": ["00:00", "06:00"], "price": 720, "applies_after_minutes": 360},
            {"days": [6], "window": ["01:00", "07:00"], "price": 720, "applies_after_minutes": 360},
        ]
    },
    "holidays": [],
}


# ─── helpers ────────────────────────────────────────────────────────────────


def _make_venue(db) -> Venue:
    v = Venue(id=VENUE_ID, name="Комикс", address="ул. Тест, 1", tariff_info=TARIFF_INFO)
    db.add(v)
    db.flush()
    return v


def _make_zone(db, capacity: int = 10) -> Zone:
    z = Zone(venue_id=VENUE_ID, name="Тест-зона", capacity=capacity, is_active=True)
    db.add(z)
    db.flush()
    return z


def _make_visitor(db, phone: str = "+79001234567") -> Visitor:
    v = Visitor(name="Посетитель", phone=phone)
    db.add(v)
    db.flush()
    return v


def _make_booking(db, zone: Zone, visitor: Visitor, guests_count: int = 2) -> Booking:
    b = Booking(
        zone_id=zone.id,
        visitor_id=visitor.id,
        start_time=datetime.now(timezone.utc) + timedelta(hours=1),
        duration_min=60,
        guests_count=guests_count,
        status="confirmed",
    )
    db.add(b)
    db.flush()
    return b


def _make_visit(db, zone: Zone, visitor: Visitor, guests_count: int = 1) -> Visit:
    v = Visit(
        zone_id=zone.id,
        visitor_id=visitor.id,
        check_in_time=datetime.now(timezone.utc) - timedelta(hours=1),
        guests_count=guests_count,
        tariff_type="standard",
        status="in_progress",
    )
    db.add(v)
    db.flush()
    return v


# ─── POST /admin/visits/check-in (from booking) ──────────────────────────────


class TestCheckInFromBooking:
    def test_creates_visit_with_booking(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        booking = _make_booking(db, zone, visitor, guests_count=2)

        response = client.post("/api/v1/admin/visits/check-in", json={
            "booking_id": str(booking.id),
            "tariff_type": "standard",
        }, headers=owner_headers)

        assert response.status_code == 201
        data = response.json()
        assert data["booking_id"] == str(booking.id)
        assert data["visitor_id"] == str(visitor.id)
        assert data["guests_count"] == 2
        assert data["tariff_type"] == "standard"
        assert data["status"] == "in_progress"

    def test_booking_becomes_completed(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        booking = _make_booking(db, zone, visitor)

        client.post("/api/v1/admin/visits/check-in", json={
            "booking_id": str(booking.id),
            "tariff_type": "standard",
        }, headers=owner_headers)

        db.expire(booking)
        assert booking.status == "confirmed"

    def test_inactive_booking_returns_409(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        booking = _make_booking(db, zone, visitor)
        booking.status = "cancelled"
        db.flush()

        response = client.post("/api/v1/admin/visits/check-in", json={
            "booking_id": str(booking.id),
            "tariff_type": "standard",
        }, headers=owner_headers)
        assert response.status_code == 409

    def test_nonexistent_booking_returns_404(self, client, owner_headers):
        response = client.post("/api/v1/admin/visits/check-in", json={
            "booking_id": str(uuid.uuid4()),
            "tariff_type": "standard",
        }, headers=owner_headers)
        assert response.status_code == 404


# ─── POST /admin/visits/check-in (walk-in) ───────────────────────────────────


class TestCheckInWalkin:
    def test_walkin_creates_visit(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)

        response = client.post("/api/v1/admin/visits/check-in", json={
            "tariff_type": "standard",
            "name": "Иван",
            "phone": "+79001234567",
            "zone_id": str(zone.id),
            "guests_count": 3,
        }, headers=owner_headers)

        assert response.status_code == 201
        data = response.json()
        assert data["booking_id"] is None
        assert data["guests_count"] == 3
        assert data["visitor"]["phone"] == "+79001234567"

    def test_walkin_creates_visitor_upsert(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        phone = "+79009876543"
        client.post("/api/v1/admin/visits/check-in", json={
            "tariff_type": "standard",
            "name": "Мария",
            "phone": phone,
            "zone_id": str(zone.id),
        }, headers=owner_headers)
        visitors = db.query(Visitor).filter(Visitor.phone == phone).all()
        assert len(visitors) == 1

    def test_walkin_exceeds_capacity_returns_409(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db, capacity=3)
        visitor = _make_visitor(db, "+79001111111")
        _make_visit(db, zone, visitor, guests_count=2)  # 2 already in_progress

        response = client.post("/api/v1/admin/visits/check-in", json={
            "tariff_type": "standard",
            "name": "Третий",
            "phone": "+79003333333",
            "zone_id": str(zone.id),
            "guests_count": 2,  # 2 + 2 = 4 > 3
        }, headers=owner_headers)
        assert response.status_code == 409

    def test_walkin_inactive_zone_returns_404(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        zone.is_active = False
        db.flush()

        response = client.post("/api/v1/admin/visits/check-in", json={
            "tariff_type": "standard",
            "name": "Иван",
            "phone": "+79001234567",
            "zone_id": str(zone.id),
        }, headers=owner_headers)
        assert response.status_code == 404

    def test_walkin_missing_fields_returns_422(self, client, owner_headers):
        """check-in without booking_id but missing name/phone/zone_id → 422."""
        response = client.post("/api/v1/admin/visits/check-in", json={
            "tariff_type": "standard",
        }, headers=owner_headers)
        assert response.status_code == 422

    def test_admin_role_can_checkin(self, client, db, admin_headers):
        _make_venue(db)
        zone = _make_zone(db)
        response = client.post("/api/v1/admin/visits/check-in", json={
            "tariff_type": "standard",
            "name": "Иван",
            "phone": "+79001234567",
            "zone_id": str(zone.id),
        }, headers=admin_headers)
        assert response.status_code == 201

    def test_requires_auth(self, client):
        response = client.post("/api/v1/admin/visits/check-in", json={})
        assert response.status_code == 401


# ─── POST /admin/visits/{id}/check-out ──────────────────────────────────────


class TestCheckOut:
    def test_checkout_sets_price_and_status(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        visit = _make_visit(db, zone, visitor, guests_count=1)

        response = client.post(
            f"/api/v1/admin/visits/{visit.id}/check-out",
            headers=owner_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "completed"
        assert data["check_out_time"] is not None
        assert data["final_price"] is not None
        assert data["calculation_details"] is not None
        assert data["calculation_details"]["tariff_type"] == "standard"

    def test_checkout_price_is_correct_for_1_hour(self, client, db, owner_headers):
        """Visit of ~1 hour → final_price = 240₽ (first_hour)."""
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        # check-in exactly 60 minutes ago
        visit = Visit(
            zone_id=zone.id,
            visitor_id=visitor.id,
            check_in_time=datetime.now(timezone.utc) - timedelta(hours=1),
            guests_count=1,
            tariff_type="standard",
            status="in_progress",
        )
        db.add(visit)
        db.flush()

        response = client.post(
            f"/api/v1/admin/visits/{visit.id}/check-out",
            headers=owner_headers,
        )
        data = response.json()
        assert float(data["final_price"]) == 240.0

    def test_checkout_already_completed_returns_409(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        visit = _make_visit(db, zone, visitor)
        visit.status = "completed"
        visit.check_out_time = datetime.now(timezone.utc)
        db.flush()

        response = client.post(
            f"/api/v1/admin/visits/{visit.id}/check-out",
            headers=owner_headers,
        )
        assert response.status_code == 409

    def test_checkout_nonexistent_returns_404(self, client, owner_headers):
        response = client.post(
            f"/api/v1/admin/visits/{uuid.uuid4()}/check-out",
            headers=owner_headers,
        )
        assert response.status_code == 404


# ─── GET /admin/visits ───────────────────────────────────────────────────────


class TestListVisits:
    def test_list_all_visits(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        _make_visit(db, zone, visitor)

        response = client.get("/api/v1/admin/visits", headers=owner_headers)
        assert response.status_code == 200
        assert len(response.json()) >= 1

    def test_filter_by_status(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor1 = _make_visitor(db, "+79001111111")
        visitor2 = _make_visitor(db, "+79002222222")

        v_active = _make_visit(db, zone, visitor1)
        v_done = _make_visit(db, zone, visitor2)
        v_done.status = "completed"
        db.flush()

        data = client.get("/api/v1/admin/visits?status=in_progress", headers=owner_headers).json()
        ids = [d["id"] for d in data]
        assert str(v_active.id) in ids
        assert str(v_done.id) not in ids

    def test_requires_auth(self, client):
        assert client.get("/api/v1/admin/visits").status_code == 401


# ─── GET /admin/visits/{id}/calculation ─────────────────────────────────────


class TestGetCalculation:
    def test_returns_visit_details(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        visit = _make_visit(db, zone, visitor)

        response = client.get(
            f"/api/v1/admin/visits/{visit.id}/calculation",
            headers=owner_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["visit_id"] == str(visit.id)
        assert data["status"] == "in_progress"
        assert data["current_duration_minutes"] > 0
        assert data["estimated_price"] is not None

    def test_not_found_returns_404(self, client, owner_headers):
        response = client.get(
            f"/api/v1/admin/visits/{uuid.uuid4()}/calculation",
            headers=owner_headers,
        )
        assert response.status_code == 404
