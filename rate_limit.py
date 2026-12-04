import time
from collections import defaultdict

MAX_ATTEMPTS = 5
WINDOW_SECONDS = 60

_attempts: dict[str, list[float]] = defaultdict(list)


def is_rate_limited(key: str) -> bool:
    now = time.time()
    _attempts[key] = [t for t in _attempts[key] if now - t < WINDOW_SECONDS]
    return len(_attempts[key]) >= MAX_ATTEMPTS


def record_attempt(key: str) -> None:
    _attempts[key].append(time.time())


def reset_attempt(key: str) -> None:
    _attempts.pop(key, None)
