import uuid
from datetime import date, datetime, timedelta, timezone

import pytest

from app.config import settings
from app.models.booking import Booking
from app.models.venue import Venue
from app.models.visitor import Visitor
from app.models.zone import Zone
from app.services.booking_service import check_zone_availability

VENUE_ID = uuid.UUID(settings.venue_id)

# ───────── helpers ─────────

def _make_venue(db) -> Venue:
    v = Venue(id=VENUE_ID, name="Комикс", address="ул. Тест, 1", tariff_info={})
    db.add(v)
    db.flush()
    return v


def _make_zone(db, capacity: int = 10, is_active: bool = True) -> Zone:
    z = Zone(venue_id=VENUE_ID, name="Тест-зона", capacity=capacity, is_active=is_active)
    db.add(z)
    db.flush()
    return z


def _make_visitor(db, phone: str = "+79001234567") -> Visitor:
    v = Visitor(name="Посетитель", phone=phone)
    db.add(v)
    db.flush()
    return v


def _make_booking(
    db,
    zone: Zone,
    visitor: Visitor,
    *,
    guests_count: int = 1,
    start_time: datetime | None = None,
    duration_min: int = 60,
    status: str = "pending",
) -> Booking:
    if start_time is None:
        start_time = datetime.now(timezone.utc) + timedelta(hours=2)
    b = Booking(
        zone_id=zone.id,
        visitor_id=visitor.id,
        start_time=start_time,
        duration_min=duration_min,
        guests_count=guests_count,
        status=status,
    )
    db.add(b)
    db.flush()
    return b


def _future(days: int = 1, hours: int = 12) -> datetime:
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    return today + timedelta(days=days, hours=hours)


# ───────── check_zone_availability (DB-level unit tests) ─────────

class TestCheckZoneAvailability:
    def test_capacity_5_can_add_3_not_4(self, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=5)
        visitor = _make_visitor(db)
        start = _future(1)
        _make_booking(db, zone, visitor, guests_count=2, start_time=start, duration_min=120)

        assert check_zone_availability(db, zone.id, start, 60, 3) is True
        assert check_zone_availability(db, zone.id, start, 60, 4) is False

    def test_non_overlapping_always_available(self, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=5)
        visitor = _make_visitor(db)
        start1 = _future(1, hours=10)
        start2 = _future(1, hours=12)  # 2 hours after start1+60min → no overlap
        _make_booking(db, zone, visitor, guests_count=5, start_time=start1, duration_min=60)

        assert check_zone_availability(db, zone.id, start2, 60, 5) is True

    def test_partial_overlap_counted_correctly(self, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=10)
        visitor = _make_visitor(db)
        start = _future(1)
        _make_booking(db, zone, visitor, guests_count=7, start_time=start, duration_min=120)

        # new slot [start+60, start+180) overlaps existing — 7+4=11 > 10
        assert check_zone_availability(db, zone.id, start + timedelta(hours=1), 120, 4) is False
        # 7+3=10 ≤ 10
        assert check_zone_availability(db, zone.id, start + timedelta(hours=1), 120, 3) is True

    def test_boundary_not_counted(self, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=5)
        visitor = _make_visitor(db)
        start = _future(1)
        _make_booking(db, zone, visitor, guests_count=5, start_time=start, duration_min=60)

        # new booking starts exactly when old ends → not an overlap
        assert check_zone_availability(db, zone.id, start + timedelta(hours=1), 60, 5) is True

    def test_cancelled_bookings_not_counted(self, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=3)
        visitor = _make_visitor(db)
        start = _future(1)
        _make_booking(db, zone, visitor, guests_count=3, start_time=start, status="cancelled")

        assert check_zone_availability(db, zone.id, start, 60, 3) is True


# ───────── POST /api/v1/bookings ─────────

class TestCreateBooking:
    def test_success(self, client, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=10)
        response = client.post("/api/v1/bookings", json={
            "name": "Иван",
            "phone": "+79001234567",
            "zone_id": str(zone.id),
            "start_time": _future(1).isoformat(),
            "duration_min": 60,
            "guests_count": 2,
        })
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "pending"
        assert data["guests_count"] == 2

    def test_creates_visitor_upsert(self, client, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=10)
        phone = "+79009876543"
        # book twice with same phone — visitor created once
        for _ in range(2):
            client.post("/api/v1/bookings", json={
                "name": "Мария",
                "phone": phone,
                "zone_id": str(zone.id),
                "start_time": (_future(1) + timedelta(hours=_)).isoformat(),
                "duration_min": 60,
                "guests_count": 1,
            })
        visitors = db.query(Visitor).filter(Visitor.phone == phone).all()
        assert len(visitors) == 1

    def test_zone_capacity_5_can_add_3_not_4(self, client, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=5)
        visitor = _make_visitor(db)
        start = _future(1)
        _make_booking(db, zone, visitor, guests_count=2, start_time=start, duration_min=120)

        r_ok = client.post("/api/v1/bookings", json={
            "name": "Мария", "phone": "+79007654321",
            "zone_id": str(zone.id),
            "start_time": start.isoformat(), "duration_min": 60, "guests_count": 3,
        })
        assert r_ok.status_code == 201

        r_fail = client.post("/api/v1/bookings", json={
            "name": "Петр", "phone": "+79005551234",
            "zone_id": str(zone.id),
            "start_time": start.isoformat(), "duration_min": 60, "guests_count": 4,
        })
        assert r_fail.status_code == 409

    def test_non_overlapping_available(self, client, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=5)
        visitor = _make_visitor(db)
        start1 = _future(1, hours=10)
        start2 = _future(1, hours=12)
        _make_booking(db, zone, visitor, guests_count=5, start_time=start1, duration_min=60)

        r = client.post("/api/v1/bookings", json={
            "name": "Мария", "phone": "+79007654321",
            "zone_id": str(zone.id),
            "start_time": start2.isoformat(), "duration_min": 60, "guests_count": 5,
        })
        assert r.status_code == 201

    def test_booking_horizon_8_days_returns_422(self, client, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=10)
        too_far = (datetime.now(timezone.utc) + timedelta(days=8)).isoformat()
        response = client.post("/api/v1/bookings", json={
            "name": "Иван", "phone": "+79001234567",
            "zone_id": str(zone.id),
            "start_time": too_far, "duration_min": 60, "guests_count": 1,
        })
        assert response.status_code == 422

    def test_invalid_phone_returns_422(self, client, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=10)
        response = client.post("/api/v1/bookings", json={
            "name": "Иван", "phone": "abc",
            "zone_id": str(zone.id),
            "start_time": _future(1).isoformat(), "duration_min": 60, "guests_count": 1,
        })
        assert response.status_code == 422

    def test_duration_below_30_returns_422(self, client, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=10)
        response = client.post("/api/v1/bookings", json={
            "name": "Иван", "phone": "+79001234567",
            "zone_id": str(zone.id),
            "start_time": _future(1).isoformat(), "duration_min": 20, "guests_count": 1,
        })
        assert response.status_code == 422

    def test_inactive_zone_returns_404(self, client, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=10, is_active=False)
        response = client.post("/api/v1/bookings", json={
            "name": "Иван", "phone": "+79001234567",
            "zone_id": str(zone.id),
            "start_time": _future(1).isoformat(), "duration_min": 60, "guests_count": 1,
        })
        assert response.status_code == 404


# ───────── DELETE /api/v1/bookings/{id}?phone= ─────────

class TestCancelBooking:
    def test_cancel_with_correct_phone(self, client, db):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db, phone="+79001234567")
        booking = _make_booking(db, zone, visitor)

        response = client.delete(f"/api/v1/bookings/{booking.id}", params={"phone": "+79001234567"})
        assert response.status_code == 200
        assert response.json()["message"] == "Бронирование отменено"
        db.expire(booking)
        assert booking.status == "cancelled"

    def test_cancel_wrong_phone_returns_403(self, client, db):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db, phone="+79001234567")
        booking = _make_booking(db, zone, visitor)

        response = client.delete(f"/api/v1/bookings/{booking.id}", params={"phone": "+79009999999"})
        assert response.status_code == 403

    def test_cancel_nonexistent_returns_404(self, client):
        response = client.delete(f"/api/v1/bookings/{uuid.uuid4()}", params={"phone": "+79001234567"})
        assert response.status_code == 404

    def test_cancel_already_cancelled_returns_409(self, client, db):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db, phone="+79001234567")
        booking = _make_booking(db, zone, visitor, status="cancelled")

        response = client.delete(f"/api/v1/bookings/{booking.id}", params={"phone": "+79001234567"})
        assert response.status_code == 409


# ───────── GET /api/v1/zones/{id}/availability ─────────

class TestZoneAvailability:
    def test_returns_occupied_slots(self, client, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=10)
        visitor = _make_visitor(db)
        today = datetime.now(timezone.utc).date()
        start = datetime(today.year, today.month, today.day, 14, 0, tzinfo=timezone.utc)
        _make_booking(db, zone, visitor, guests_count=3, start_time=start, duration_min=60)

        response = client.get(f"/api/v1/zones/{zone.id}/availability", params={"date": str(today)})
        assert response.status_code == 200
        data = response.json()
        assert data["capacity"] == 10
        assert len(data["occupied_slots"]) == 1
        assert data["occupied_slots"][0]["guests_occupied"] == 3

    def test_excludes_cancelled_bookings(self, client, db):
        _make_venue(db)
        zone = _make_zone(db, capacity=10)
        visitor = _make_visitor(db)
        today = datetime.now(timezone.utc).date()
        start = datetime(today.year, today.month, today.day, 14, 0, tzinfo=timezone.utc)
        _make_booking(db, zone, visitor, guests_count=3, start_time=start, status="cancelled")

        data = client.get(f"/api/v1/zones/{zone.id}/availability", params={"date": str(today)}).json()
        assert data["occupied_slots"] == []

    def test_returns_empty_when_no_bookings(self, client, db):
        _make_venue(db)
        zone = _make_zone(db)
        today = datetime.now(timezone.utc).date()
        data = client.get(f"/api/v1/zones/{zone.id}/availability", params={"date": str(today)}).json()
        assert data["occupied_slots"] == []

    def test_inactive_zone_returns_404(self, client, db):
        _make_venue(db)
        zone = _make_zone(db, is_active=False)
        today = datetime.now(timezone.utc).date()
        response = client.get(f"/api/v1/zones/{zone.id}/availability", params={"date": str(today)})
        assert response.status_code == 404


# ───────── Admin: GET/PATCH /api/v1/admin/bookings ─────────

class TestAdminBookings:
    def test_list_returns_visitor_info(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db, phone="+79001234567")
        _make_booking(db, zone, visitor)

        response = client.get("/api/v1/admin/bookings", headers=owner_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["visitor"]["phone"] == "+79001234567"

    def test_is_new_true_before_seen(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        _make_booking(db, zone, visitor)

        data = client.get("/api/v1/admin/bookings", headers=owner_headers).json()
        assert data[0]["is_new"] is True

    def test_mark_seen_sets_is_new_false(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        booking = _make_booking(db, zone, visitor)

        response = client.post(f"/api/v1/admin/bookings/{booking.id}/mark-seen", headers=owner_headers)
        assert response.status_code == 200
        assert response.json()["is_new"] is False
        assert response.json()["seen_at"] is not None

    def test_update_status(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor = _make_visitor(db)
        booking = _make_booking(db, zone, visitor)

        response = client.patch(
            f"/api/v1/admin/bookings/{booking.id}",
            json={"status": "confirmed"},
            headers=owner_headers,
        )
        assert response.status_code == 200
        assert response.json()["status"] == "confirmed"

    def test_filter_by_date(self, client, db, owner_headers):
        _make_venue(db)
        zone = _make_zone(db)
        visitor1 = _make_visitor(db, phone="+79001111111")
        visitor2 = _make_visitor(db, phone="+79002222222")
        today = datetime.now(timezone.utc).date()
        today_start = datetime(today.year, today.month, today.day, 10, 0, tzinfo=timezone.utc)
        far_future = today_start + timedelta(days=3)
        _make_booking(db, zone, visitor1, start_time=today_start)
        _make_booking(db, zone, visitor2, start_time=far_future)

        data = client.get(
            "/api/v1/admin/bookings", params={"date": str(today)}, headers=owner_headers
        ).json()
        assert len(data) == 1

    def test_admin_role_can_list(self, client, db, admin_headers):
        _make_venue(db)
        response = client.get("/api/v1/admin/bookings", headers=admin_headers)
        assert response.status_code == 200

    def test_requires_auth(self, client):
        assert client.get("/api/v1/admin/bookings").status_code == 401
