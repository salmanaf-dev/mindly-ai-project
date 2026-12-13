import time
from functools import wraps
from hmac import compare_digest

from flask import abort, current_app, session
from werkzeug.security import check_password_hash

from app.database import get_counselor_hash

_FAILED_ATTEMPTS: dict[str, list[float]] = {}
MAX_ATTEMPTS = 5
WINDOW_SECONDS = 300


def is_rate_limited(client_key: str) -> bool:
    now = time.monotonic()
    attempts = [t for t in _FAILED_ATTEMPTS.get(client_key, []) if now - t < WINDOW_SECONDS]
    _FAILED_ATTEMPTS[client_key] = attempts
    return len(attempts) >= MAX_ATTEMPTS


def record_failed_attempt(client_key: str) -> None:
    _FAILED_ATTEMPTS.setdefault(client_key, []).append(time.monotonic())


def clear_failed_attempts(client_key: str) -> None:
    _FAILED_ATTEMPTS.pop(client_key, None)


def authenticate(username, password):
    username = (username or "").strip()
    if not username or not password:
        return False

    # 1. Cek akun tersimpan di SQLite (multi-operator)
    db_hash = get_counselor_hash(username)
    if db_hash:
        return check_password_hash(db_hash, password)

    # 2. Fallback ke environment variable (kompatibel dengan tes & konfigurasi single-account)
    expected = current_app.config["COUNSELOR_USERNAME"]
    password_hash = current_app.config["COUNSELOR_PASSWORD_HASH"]
    if not expected or not password_hash:
        return False
    correct_password = check_password_hash(password_hash, password)
    return compare_digest(username.encode(), expected.encode()) and correct_password


def counselor_required(view):
    @wraps(view)
    def protected(*args, **kwargs):
        if session.get("role") != "counselor":
            abort(401)
        return view(*args, **kwargs)

    return protected
