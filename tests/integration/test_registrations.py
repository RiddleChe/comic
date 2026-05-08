"""Integration tests for Stage 6 — Event Registrations."""
import uuid
from datetime import datetime, timedelta, timezone

import pytest

from app.config import settings
from app.models.event import Event
from app.models.registration import Registration
from app.models.venue import Venue
from app.models.visitor import Visitor
from app.models.zone import Zone

VENUE_ID = uuid.UUID(settings.venue_id)


# ─── helpers ────────────────────────────────────────────────────────────────


def _make_venue(db) -> Venue:
    v = Venue(id=VENUE_ID, name="Комикс", address="ул. Тест, 1", tariff_info={})
    db.add(v)
    db.flush()
    return v


def _make_event(
    db,
    *,
    is_published: bool = True,
    max_participants: int | None = None,
) -> Event:
    e = Event(
        venue_id=VENUE_ID,
        title="Тестовое мероприятие",
        event_date=datetime.now(timezone.utc) + timedelta(days=7),
        is_published=is_published,
        max_participants=max_participants,
    )
    db.add(e)
    db.flush()
    return e


def _make_visitor(db, phone: str = "+79001234567") -> Visitor:
    v = Visitor(name="Посетитель", phone=phone)
    db.add(v)
    db.flush()
    return v


def _make_registration(db, event: Event, visitor: Visitor) -> Registration:
    r = Registration(event_id=event.id, visitor_id=visitor.id)
    db.add(r)
    db.flush()
    return r


# ─── POST /api/v1/events/{id}/register ──────────────────────────────────────


class TestRegisterForEvent:
    def test_success(self, client, db):
        _make_venue(db)
        event = _make_event(db)
        response = client.post(f"/api/v1/events/{event.id}/register", json={
            "name": "Иван", "phone": "+79001234567",
        })
        assert response.status_code == 201
        data = response.json()
        assert data["event_id"] == str(event.id)
        assert "id" in data

    def test_creates_visitor_upsert(self, client, db):
        """Registering twice with same phone creates visitor only once."""
        _make_venue(db)
        event1 = _make_event(db)
        event2 = _make_event(db)
        phone = "+79009876543"
        client.post(f"/api/v1/events/{event1.id}/register", json={"name": "Мария", "phone": phone})
        client.post(f"/api/v1/events/{event2.id}/register", json={"name": "Мария", "phone": phone})
        visitors = db.query(Visitor).filter(Visitor.phone == phone).all()
        assert len(visitors) == 1

    def test_duplicate_registration_returns_409(self, client, db):
        _make_venue(db)
        event = _make_event(db)
        payload = {"name": "Иван", "phone": "+79001234567"}
        r1 = client.post(f"/api/v1/events/{event.id}/register", json=payload)
        assert r1.status_code == 201
        r2 = client.post(f"/api/v1/events/{event.id}/register", json=payload)
        assert r2.status_code == 409

    def test_fourth_registration_at_limit_3_returns_409(self, client, db):
        """CLAUDE.md checkpoint: 4-я регистрация при лимите 3 → 409."""
        _make_venue(db)
        event = _make_event(db, max_participants=3)
        for i in range(3):
            visitor = _make_visitor(db, f"+7900123456{i}")
            _make_registration(db, event, visitor)
        response = client.post(f"/api/v1/events/{event.id}/register", json={
            "name": "Четвёртый", "phone": "+79004444444",
        })
        assert response.status_code == 409

    def test_no_limit_allows_many_registrations(self, client, db):
        _make_venue(db)
        event = _make_event(db, max_participants=None)
        for i in range(5):
            r = client.post(f"/api/v1/events/{event.id}/register", json={
                "name": f"Гость{i}", "phone": f"+7900123456{i}",
            })
            assert r.status_code == 201

    def test_unpublished_event_returns_404(self, client, db):
        _make_venue(db)
        event = _make_event(db, is_published=False)
        response = client.post(f"/api/v1/events/{event.id}/register", json={
            "name": "Иван", "phone": "+79001234567",
        })
        assert response.status_code == 404

    def test_nonexistent_event_returns_404(self, client):
        response = client.post(f"/api/v1/events/{uuid.uuid4()}/register", json={
            "name": "Иван", "phone": "+79001234567",
        })
        assert response.status_code == 404

    def test_invalid_phone_returns_422(self, client, db):
        _make_venue(db)
        event = _make_event(db)
        response = client.post(f"/api/v1/events/{event.id}/register", json={
            "name": "Иван", "phone": "abc",
        })
        assert response.status_code == 422


# ─── DELETE /api/v1/registrations/{id}?phone= ───────────────────────────────


class TestCancelRegistration:
    def test_cancel_with_correct_phone(self, client, db):
        _make_venue(db)
        event = _make_event(db)
        visitor = _make_visitor(db, "+79001234567")
        reg = _make_registration(db, event, visitor)

        response = client.delete(
            f"/api/v1/registrations/{reg.id}", params={"phone": "+79001234567"}
        )
        assert response.status_code == 200
        assert response.json()["message"] == "Регистрация отменена"

    def test_cancel_wrong_phone_returns_403(self, client, db):
        _make_venue(db)
        event = _make_event(db)
        visitor = _make_visitor(db, "+79001234567")
        reg = _make_registration(db, event, visitor)

        response = client.delete(
            f"/api/v1/registrations/{reg.id}", params={"phone": "+79009999999"}
        )
        assert response.status_code == 403

    def test_cancel_nonexistent_returns_404(self, client):
        response = client.delete(
            f"/api/v1/registrations/{uuid.uuid4()}", params={"phone": "+79001234567"}
        )
        assert response.status_code == 404


# ─── GET /api/v1/admin/events/{id}/registrations ────────────────────────────


class TestAdminListRegistrations:
    def test_returns_visitor_info(self, client, db, owner_headers):
        _make_venue(db)
        event = _make_event(db)
        visitor = _make_visitor(db, "+79001234567")
        _make_registration(db, event, visitor)

        response = client.get(
            f"/api/v1/admin/events/{event.id}/registrations",
            headers=owner_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["visitor"]["phone"] == "+79001234567"
        assert data[0]["is_new"] is True
        assert data[0]["attended"] is False

    def test_admin_role_can_list(self, client, db, admin_headers):
        _make_venue(db)
        event = _make_event(db)
        response = client.get(
            f"/api/v1/admin/events/{event.id}/registrations",
            headers=admin_headers,
        )
        assert response.status_code == 200

    def test_requires_auth(self, client, db):
        _make_venue(db)
        event = _make_event(db)
        response = client.get(f"/api/v1/admin/events/{event.id}/registrations")
        assert response.status_code == 401

    def test_event_not_found_returns_404(self, client, owner_headers):
        response = client.get(
            f"/api/v1/admin/events/{uuid.uuid4()}/registrations",
            headers=owner_headers,
        )
        assert response.status_code == 404


# ─── POST /api/v1/admin/registrations/{id}/mark-seen ────────────────────────


class TestMarkSeen:
    def test_mark_seen_sets_is_new_false(self, client, db, owner_headers):
        _make_venue(db)
        event = _make_event(db)
        visitor = _make_visitor(db)
        reg = _make_registration(db, event, visitor)

        response = client.post(
            f"/api/v1/admin/registrations/{reg.id}/mark-seen",
            headers=owner_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["is_new"] is False
        assert data["seen_at"] is not None

    def test_idempotent_when_already_seen(self, client, db, owner_headers):
        _make_venue(db)
        event = _make_event(db)
        visitor = _make_visitor(db)
        reg = _make_registration(db, event, visitor)

        client.post(f"/api/v1/admin/registrations/{reg.id}/mark-seen", headers=owner_headers)
        r2 = client.post(f"/api/v1/admin/registrations/{reg.id}/mark-seen", headers=owner_headers)
        assert r2.status_code == 200
        assert r2.json()["is_new"] is False

    def test_not_found_returns_404(self, client, owner_headers):
        response = client.post(
            f"/api/v1/admin/registrations/{uuid.uuid4()}/mark-seen",
            headers=owner_headers,
        )
        assert response.status_code == 404


# ─── PATCH /api/v1/admin/registrations/{id}/attendance ──────────────────────


class TestUpdateAttendance:
    def test_mark_attended(self, client, db, owner_headers):
        _make_venue(db)
        event = _make_event(db)
        visitor = _make_visitor(db)
        reg = _make_registration(db, event, visitor)

        response = client.patch(
            f"/api/v1/admin/registrations/{reg.id}/attendance",
            json={"attended": True},
            headers=owner_headers,
        )
        assert response.status_code == 200
        assert response.json()["attended"] is True

    def test_unmark_attendance(self, client, db, owner_headers):
        _make_venue(db)
        event = _make_event(db)
        visitor = _make_visitor(db)
        reg = _make_registration(db, event, visitor)
        reg.attended = True
        db.flush()

        response = client.patch(
            f"/api/v1/admin/registrations/{reg.id}/attendance",
            json={"attended": False},
            headers=owner_headers,
        )
        assert response.status_code == 200
        assert response.json()["attended"] is False

    def test_admin_role_can_update(self, client, db, admin_headers):
        _make_venue(db)
        event = _make_event(db)
        visitor = _make_visitor(db)
        reg = _make_registration(db, event, visitor)

        response = client.patch(
            f"/api/v1/admin/registrations/{reg.id}/attendance",
            json={"attended": True},
            headers=admin_headers,
        )
        assert response.status_code == 200

    def test_not_found_returns_404(self, client, owner_headers):
        response = client.patch(
            f"/api/v1/admin/registrations/{uuid.uuid4()}/attendance",
            json={"attended": True},
            headers=owner_headers,
        )
        assert response.status_code == 404
