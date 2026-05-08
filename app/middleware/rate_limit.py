from collections import defaultdict
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

# В продакшене заменить на Redis
_attempts: dict[str, list[datetime]] = defaultdict(list)

_WINDOW = timedelta(minutes=15)
_MAX = 5


def check_rate_limit(ip: str) -> None:
    now = datetime.now(timezone.utc)
    cutoff = now - _WINDOW
    _attempts[ip] = [t for t in _attempts[ip] if t > cutoff]
    if len(_attempts[ip]) >= _MAX:
        oldest = min(_attempts[ip])
        retry_after = max(1, int((oldest + _WINDOW - now).total_seconds()))
        raise HTTPException(
            status_code=429,
            detail="Слишком много попыток входа. Попробуйте через 15 минут.",
            headers={"Retry-After": str(retry_after)},
        )
    _attempts[ip].append(now)
