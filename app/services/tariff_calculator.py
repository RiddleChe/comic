"""
Pure tariff calculation — no SQLAlchemy, no HTTP, only datetime + dict.
All time-of-day and day-of-week logic uses Moscow timezone (UTC+3).
"""
from datetime import date, datetime
from typing import Optional
from zoneinfo import ZoneInfo

_MOSCOW = ZoneInfo("Europe/Moscow")


def _parse_window_minutes(time_str: str) -> int:
    h, m = time_str.split(":")
    return int(h) * 60 + int(m)


def _active_holiday(check_in: datetime, holidays: list) -> Optional[dict]:
    """Return the first holiday whose date range covers check_in date in Moscow timezone."""
    check_date = check_in.astimezone(_MOSCOW).date()
    for h in holidays:
        if date.fromisoformat(h["date_from"]) <= check_date <= date.fromisoformat(h["date_to"]):
            return h
    return None


def _matching_stop_check_rule(
    check_in: datetime,
    duration_min: int,
    rules: list,
) -> Optional[dict]:
    """
    Return the first stop-check rule that applies, or None.
    Day-of-week and time-of-day are evaluated in Moscow timezone.

    A rule matches when:
      1. check_in weekday (Moscow) is in rule["days"]
      2. check_in time (Moscow) falls within rule["window"]
      3. the time the visit can spend inside the window
         (min(window_end - check_in_moscow, duration_min)) >= rule["applies_after_minutes"]
    """
    check_in_msk = check_in.astimezone(_MOSCOW)
    check_in_day = check_in_msk.weekday()       # 0=Mon … 6=Sun
    check_in_min = check_in_msk.hour * 60 + check_in_msk.minute

    for rule in rules:
        if check_in_day not in rule["days"]:
            continue

        win_start = _parse_window_minutes(rule["window"][0])
        win_end = _parse_window_minutes(rule["window"][1])

        if not (win_start <= check_in_min < win_end):
            continue

        # How many minutes of the visit can fall inside the window
        available_in_window = win_end - check_in_min
        time_in_window = min(available_in_window, duration_min)

        if time_in_window >= rule["applies_after_minutes"]:
            return rule

    return None


def calculate_price(
    check_in: datetime,
    check_out: datetime,
    tariff_type: str,
    tariff_info: dict,
    guests_count: int = 1,
) -> dict:
    """
    Returns:
        {
            "final_price": float,          # price_per_person * guests_count
            "calculation_details": { ... }
        }
    """
    duration_min = int((check_out - check_in).total_seconds() / 60)

    # ── holidays ────────────────────────────────────────────────────────────
    holiday = _active_holiday(check_in, tariff_info.get("holidays", []))
    holiday_applied = False
    holiday_period = None
    disable_stop_check = False

    if holiday:
        holiday_applied = True
        holiday_period = holiday["date_from"]
        disable_stop_check = holiday.get("disable_stop_check", False)
        effective_tariff = (
            holiday["tariffs"][tariff_type]
            if "tariffs" in holiday and tariff_type in holiday["tariffs"]
            else tariff_info[tariff_type]
        )
    else:
        effective_tariff = tariff_info[tariff_type]

    first_hour: float = effective_tariff["first_hour"]
    per_minute: float = effective_tariff["per_minute"]

    # ── base calculation ─────────────────────────────────────────────────────
    base_charge = first_hour
    per_minute_charge = max(0.0, (duration_min - 60) * per_minute) if duration_min > 60 else 0.0

    # ── stop-check ──────────────────────────────────────────────────────────
    stop_check_applied = False
    stop_check_price: Optional[float] = None

    if not disable_stop_check:
        rules = tariff_info.get("stop_check", {}).get("rules", [])
        rule = _matching_stop_check_rule(check_in, duration_min, rules)
        if rule:
            stop_check_applied = True
            stop_check_price = float(rule["price"])

    # ── price per person ─────────────────────────────────────────────────────
    if stop_check_applied:
        price_per_person = stop_check_price
    else:
        price_per_person = base_charge + per_minute_charge

    final_price = price_per_person * guests_count

    return {
        "final_price": final_price,
        "calculation_details": {
            "duration_minutes": duration_min,
            "tariff_type": tariff_type,
            "base_charge": base_charge,
            "per_minute_charge": per_minute_charge,
            "stop_check_applied": stop_check_applied,
            "stop_check_price": stop_check_price,
            "holiday_applied": holiday_applied,
            "holiday_period": holiday_period,
            "guests_count": guests_count,
            "price_per_person": price_per_person,
        },
    }
