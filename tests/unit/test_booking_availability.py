"""
Unit tests for bookings_overlap — pure function, no DB required.

Interval notation: [start, end) — end is exclusive (start2 == end1 is NOT an overlap).
"""
from datetime import datetime, timedelta, timezone

from app.services.booking_service import bookings_overlap

# Fixed base time for all tests
T = datetime(2025, 6, 15, 12, 0, 0, tzinfo=timezone.utc)


class TestBookingsOverlap:
    # ── identical & fully nested ──────────────────────────────────────────────

    def test_identical_intervals_overlap(self):
        assert bookings_overlap(T, 60, T, 60) is True

    def test_new_fully_inside_old(self):
        # old: [12:00, 14:00), new: [12:30, 13:00)  →  overlap
        assert bookings_overlap(T, 120, T + timedelta(minutes=30), 30) is True

    def test_old_fully_inside_new(self):
        # old: [12:30, 13:00), new: [12:00, 14:00)  →  overlap
        assert bookings_overlap(T + timedelta(minutes=30), 30, T, 120) is True

    # ── partial overlaps ──────────────────────────────────────────────────────

    def test_new_starts_during_old(self):
        # old: [12:00, 13:00), new: [12:30, 13:30)  →  overlap
        assert bookings_overlap(T, 60, T + timedelta(minutes=30), 60) is True

    def test_old_starts_during_new(self):
        # old: [12:30, 13:30), new: [12:00, 13:00)  →  overlap
        assert bookings_overlap(T + timedelta(minutes=30), 60, T, 60) is True

    def test_one_minute_overlap(self):
        # old: [12:00, 13:00), new: [12:59, 14:00)  →  1-minute overlap
        assert bookings_overlap(T, 60, T + timedelta(minutes=59), 60) is True

    # ── boundary — exactly touching is NOT an overlap ─────────────────────────

    def test_boundary_new_starts_when_old_ends(self):
        # old: [12:00, 13:00), new: [13:00, 14:00)  →  NOT overlap
        assert bookings_overlap(T, 60, T + timedelta(hours=1), 60) is False

    def test_boundary_old_starts_when_new_ends(self):
        # old: [13:00, 14:00), new: [12:00, 13:00)  →  NOT overlap
        assert bookings_overlap(T + timedelta(hours=1), 60, T, 60) is False

    # ── no overlap ────────────────────────────────────────────────────────────

    def test_no_overlap_new_before_old(self):
        # old: [14:00, 15:00), new: [12:00, 13:00)  →  no overlap
        assert bookings_overlap(T + timedelta(hours=2), 60, T, 60) is False

    def test_no_overlap_new_after_old(self):
        # old: [12:00, 13:00), new: [14:00, 15:00)  →  no overlap
        assert bookings_overlap(T, 60, T + timedelta(hours=2), 60) is False

    def test_no_overlap_one_minute_gap(self):
        # old: [12:00, 13:00), new: [13:01, 14:00)  →  no overlap
        assert bookings_overlap(T, 60, T + timedelta(hours=1, minutes=1), 60) is False
