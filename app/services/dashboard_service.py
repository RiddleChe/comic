from datetime import timedelta
from uuid import UUID

from sqlalchemy import cast, func
from sqlalchemy.dialects.postgresql import INTERVAL
from sqlalchemy.orm import Session, joinedload

from app.core.timezone import now_moscow
from app.models.booking import Booking
from app.models.event import Event
from app.models.registration import Registration
from app.models.visit import Visit
from app.models.zone import Zone


def get_dashboard(db: Session, venue_id: UUID) -> dict:
    now = now_moscow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)

    # ── Widget 1: bookings today ─────────────────────────────────────────────
    bookings_today = (
        db.query(Booking)
        .options(joinedload(Booking.visitor))
        .filter(
            Booking.start_time >= today_start,
            Booking.start_time < today_end,
            Booking.status.in_(["pending", "confirmed"]),
        )
        .order_by(Booking.start_time)
        .all()
    )
    new_count = sum(1 for b in bookings_today if b.seen_at is None)

    # ── Widget 2: upcoming events (next 7 days) ──────────────────────────────
    horizon = now + timedelta(days=7)
    events = (
        db.query(Event)
        .filter(
            Event.venue_id == venue_id,
            Event.is_published.is_(True),
            Event.event_date >= now,
            Event.event_date <= horizon,
        )
        .order_by(Event.event_date)
        .all()
    )

    upcoming_events = []
    for event in events:
        registered = (
            db.query(Registration)
            .filter(Registration.event_id == event.id)
            .count()
        )
        attended = (
            db.query(Registration)
            .filter(Registration.event_id == event.id, Registration.attended.is_(True))
            .count()
        )
        free_spots = (event.max_participants - registered) if event.max_participants else None
        upcoming_events.append({
            "event_id": event.id,
            "title": event.title,
            "event_date": event.event_date,
            "registered_count": registered,
            "attended_count": attended,
            "free_spots": free_spots,
        })

    # ── Widget 3: zone occupancy ─────────────────────────────────────────────
    zones = (
        db.query(Zone)
        .filter(Zone.venue_id == venue_id, Zone.is_active.is_(True))
        .order_by(Zone.name)
        .all()
    )

    booking_end_expr = Booking.start_time + cast(
        func.concat(Booking.duration_min, " minutes"),
        INTERVAL,
    )

    zone_occupancy = []
    for zone in zones:
        current_bookings = (
            db.query(Booking)
            .filter(
                Booking.zone_id == zone.id,
                Booking.status.in_(["pending", "confirmed"]),
                Booking.start_time <= now,
                booking_end_expr > now,
            )
            .all()
        )
        currently_booked_guests = sum(b.guests_count for b in current_bookings)
        active_visits = (
            db.query(Visit)
            .filter(Visit.zone_id == zone.id, Visit.status == "in_progress")
            .all()
        )
        active_visitors = sum(v.guests_count for v in active_visits)
        occupancy_pct = (
            round(active_visitors / zone.capacity * 100, 1) if zone.capacity > 0 else 0.0
        )
        zone_occupancy.append({
            "zone_id": zone.id,
            "zone_name": zone.name,
            "capacity": zone.capacity,
            "currently_booked_guests": currently_booked_guests,
            "active_visitors": active_visitors,
            "occupancy_percent": occupancy_pct,
        })

    return {
        "bookings_today": {
            "count": len(bookings_today),
            "new_count": new_count,
            "bookings": bookings_today,
        },
        "upcoming_events": upcoming_events,
        "zone_occupancy": zone_occupancy,
    }
