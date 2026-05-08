"""
Unit tests for tariff_calculator.calculate_price — no DB, no HTTP.

TARIFF_INFO mirrors the structure from CLAUDE.md section 9.4.

Stop-check rule: triggers when check-in is inside the night window AND
the visit can accumulate >= applies_after_minutes (360) inside that window.
  - Weekday / Saturday window: 00:00–06:00  (360 min available from midnight)
  - Sunday window:              01:00–07:00

All stop-check and holiday tests use Moscow timezone (_dt_msk) because
the calculator evaluates day-of-week and time-of-day in Moscow time.

Test dates chosen to avoid holidays defined in TARIFF_INFO:
  - 2026-02-09  Monday   (plain weekday)
  - 2026-11-07  Saturday
  - 2026-11-08  Sunday
  - 2026-12-31  New Year holiday (disable_stop_check + custom tariffs)
"""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from app.services.tariff_calculator import calculate_price

_MSK = ZoneInfo("Europe/Moscow")

# ── tariff fixture ───────────────────────────────────────────────────────────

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
    "holidays": [
        {
            "date_from": "2026-12-31",
            "date_to": "2026-12-31",
            "tariffs": {
                "standard": {"first_hour": 480, "per_minute": 8},
                "group": {"first_hour": 420, "per_minute": 7},
            },
            "disable_stop_check": True,
        },
        {
            "date_from": "2026-03-08",
            "date_to": "2026-03-09",
            "disable_stop_check": True,
        },
    ],
}


def _dt(year, month, day, hour=0, minute=0) -> datetime:
    """UTC datetime — for tests that don't involve timezone-sensitive logic."""
    return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)


def _dt_msk(year, month, day, hour=0, minute=0) -> datetime:
    """Moscow-timezone datetime — for stop-check and holiday tests."""
    return datetime(year, month, day, hour, minute, tzinfo=_MSK)


# ── standard tariff ──────────────────────────────────────────────────────────


def test_standard_1_hour():
    """1h weekday → 240₽ (first_hour charge only)."""
    check_in = _dt(2026, 2, 9, 14)  # Monday 14:00
    result = calculate_price(check_in, check_in + timedelta(hours=1), "standard", TARIFF_INFO)
    assert result["final_price"] == 240.0
    assert result["calculation_details"]["base_charge"] == 240.0
    assert result["calculation_details"]["per_minute_charge"] == 0.0
    assert result["calculation_details"]["stop_check_applied"] is False


def test_standard_2_hours():
    """2h weekday → 480₽ (240 first_hour + 60 min × 4₽)."""
    check_in = _dt(2026, 2, 9, 14)
    result = calculate_price(check_in, check_in + timedelta(hours=2), "standard", TARIFF_INFO)
    assert result["final_price"] == 480.0
    assert result["calculation_details"]["per_minute_charge"] == 240.0


def test_standard_less_than_1_hour():
    """30 min → charged as first_hour (240₽ minimum)."""
    check_in = _dt(2026, 2, 9, 14)
    result = calculate_price(check_in, check_in + timedelta(minutes=30), "standard", TARIFF_INFO)
    assert result["final_price"] == 240.0
    assert result["calculation_details"]["per_minute_charge"] == 0.0


# ── stop-check ───────────────────────────────────────────────────────────────


def test_stop_check_weekday():
    """
    7h Monday check-in at 00:00 MSK → stop-check triggers.
    Time in window (00:00-06:00 MSK) = min(360, 420) = 360 = applies_after_minutes.
    final_price = stop_check_price = 720₽ (flat fee, replaces per-minute).
    """
    check_in = _dt_msk(2026, 2, 9, 0, 0)  # Monday 00:00 MSK
    result = calculate_price(check_in, check_in + timedelta(hours=7), "standard", TARIFF_INFO)
    assert result["calculation_details"]["stop_check_applied"] is True
    assert result["calculation_details"]["stop_check_price"] == 720.0
    assert result["final_price"] == 720.0


def test_stop_check_saturday():
    """7h Saturday 00:00 MSK → stop-check works (days=[5], window 00:00-06:00 MSK)."""
    check_in = _dt_msk(2026, 11, 7, 0, 0)  # Saturday midnight MSK
    result = calculate_price(check_in, check_in + timedelta(hours=7), "standard", TARIFF_INFO)
    assert result["calculation_details"]["stop_check_applied"] is True
    assert result["final_price"] == 720.0


def test_no_stop_check_sunday_day():
    """7h Sunday 12:00 MSK → stop-check does NOT work (not in window 01:00-07:00 MSK)."""
    check_in = _dt_msk(2026, 11, 8, 12, 0)  # Sunday noon MSK
    result = calculate_price(check_in, check_in + timedelta(hours=7), "standard", TARIFF_INFO)
    assert result["calculation_details"]["stop_check_applied"] is False
    # Normal price: 240 + 360 min × 4₽ = 1680₽
    assert result["final_price"] == 1680.0


def test_stop_check_not_triggered_short_stay_in_window():
    """5h Monday 00:00 MSK → time in window = min(360, 300) = 300 < 360 → no stop-check."""
    check_in = _dt_msk(2026, 2, 9, 0, 0)
    result = calculate_price(check_in, check_in + timedelta(hours=5), "standard", TARIFF_INFO)
    assert result["calculation_details"]["stop_check_applied"] is False
    # Normal: 240 + (300-60)*4 = 240 + 960 = 1200₽
    assert result["final_price"] == 1200.0


def test_stop_check_not_triggered_late_checkin():
    """7h Monday 01:00 MSK → time in window (01:00-06:00 MSK) = 300 min < 360 → no stop-check."""
    check_in = _dt_msk(2026, 2, 9, 1, 0)
    result = calculate_price(check_in, check_in + timedelta(hours=7), "standard", TARIFF_INFO)
    assert result["calculation_details"]["stop_check_applied"] is False


# ── holidays ─────────────────────────────────────────────────────────────────


def test_holiday_new_year():
    """2h on Dec 31 14:00 MSK → holiday tariff (first_hour=480, per_minute=8), stop-check disabled."""
    check_in = _dt_msk(2026, 12, 31, 14)
    result = calculate_price(check_in, check_in + timedelta(hours=2), "standard", TARIFF_INFO)
    assert result["calculation_details"]["holiday_applied"] is True
    assert result["calculation_details"]["holiday_period"] == "2026-12-31"
    assert result["calculation_details"]["stop_check_applied"] is False
    # 480 + 60 min × 8₽ = 960₽
    assert result["final_price"] == 960.0


def test_holiday_disables_stop_check():
    """Dec 31 00:00 MSK — stop-check would trigger (360 min in window), but holiday disables it."""
    check_in = _dt_msk(2026, 12, 31, 0, 0)  # midnight MSK, window 00:00-06:00, 360 min available
    result = calculate_price(check_in, check_in + timedelta(hours=7), "standard", TARIFF_INFO)
    assert result["calculation_details"]["stop_check_applied"] is False
    assert result["calculation_details"]["holiday_applied"] is True


def test_no_holiday_outside_period():
    """Feb 9 14:00 MSK is not a holiday."""
    check_in = _dt_msk(2026, 2, 9, 14)
    result = calculate_price(check_in, check_in + timedelta(hours=2), "standard", TARIFF_INFO)
    assert result["calculation_details"]["holiday_applied"] is False


# ── group tariff ─────────────────────────────────────────────────────────────


def test_group_tariff():
    """4 people, 1h, group tariff → 210₽ × 4 = 840₽."""
    check_in = _dt(2026, 2, 9, 14)
    result = calculate_price(check_in, check_in + timedelta(hours=1), "group", TARIFF_INFO, guests_count=4)
    assert result["final_price"] == 840.0
    assert result["calculation_details"]["price_per_person"] == 210.0
    assert result["calculation_details"]["guests_count"] == 4


def test_group_tariff_2_hours():
    """2 people, 2h, group tariff → (210 + 60 × 3.5) × 2 = (210 + 210) × 2 = 840₽."""
    check_in = _dt(2026, 2, 9, 14)
    result = calculate_price(check_in, check_in + timedelta(hours=2), "group", TARIFF_INFO, guests_count=2)
    assert result["calculation_details"]["price_per_person"] == 420.0
    assert result["final_price"] == 840.0


# ── calculation_details structure ─────────────────────────────────────────────


def test_calculation_details_keys():
    """Response always contains all required fields."""
    check_in = _dt(2026, 2, 9, 14)
    result = calculate_price(check_in, check_in + timedelta(hours=2), "standard", TARIFF_INFO)
    details = result["calculation_details"]
    required = {
        "duration_minutes", "tariff_type", "base_charge", "per_minute_charge",
        "stop_check_applied", "stop_check_price", "holiday_applied",
        "holiday_period", "guests_count", "price_per_person",
    }
    assert required.issubset(details.keys())
    assert details["duration_minutes"] == 120
    assert details["tariff_type"] == "standard"
