import os
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def server_port() -> int:
    """Return a valid local HTTP port after the environment file is loaded."""
    value = os.environ.get("MINDLY_PORT", "5000")
    try:
        port = int(value)
    except (TypeError, ValueError):
        raise ValueError("MINDLY_PORT harus berupa angka antara 1 dan 65535.") from None
    if not 1 <= port <= 65535:
        raise ValueError("MINDLY_PORT harus antara 1 dan 65535.")
    return port


def load_env_file(path: Path) -> None:
    """Load local KEY=VALUE settings without replacing inherited environment."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.removeprefix("export ").strip()
        if key and key.replace("_", "").isalnum():
            os.environ.setdefault(key, value.strip().strip("\"'"))


def settings(*, load_env=True):
    if load_env:
        load_env_file(ROOT / ".env")
    secret_file = ROOT / "instance" / "secret.key"
    return {
        "SECRET_KEY": os.environ.get("MINDLY_SECRET_KEY")
        or (secret_file.read_text().strip() if secret_file.exists() else None),
        "DATABASE": str(ROOT / "instance" / "mindly.sqlite"),
        "MODEL_DIR": ROOT / "ai" / "ml" / "artifacts",
        "COUNSELOR_USERNAME": os.environ.get("MINDLY_COUNSELOR_USERNAME", ""),
        "COUNSELOR_PASSWORD_HASH": os.environ.get("MINDLY_COUNSELOR_PASSWORD_HASH", ""),
        "COUNSELOR_CONTACT": os.environ.get("MINDLY_COUNSELOR_CONTACT", ""),
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": os.environ.get("MINDLY_COOKIE_SECURE", "0") == "1",
        "PERMANENT_SESSION_LIFETIME": timedelta(minutes=30),
        "MAX_CONTENT_LENGTH": 16 * 1024,
    }
