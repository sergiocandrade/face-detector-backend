"""Key value helpers. Table layouts are described in table.py."""

from datetime import datetime, timezone


def utc_iso(value: datetime) -> str:
    """Normalize to UTC so string order == time order."""
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def detection_sk(generated_at: datetime, detection_id: str) -> str:
    return f"{utc_iso(generated_at)}#{detection_id}"


def detection_range(start: datetime, end: datetime) -> tuple[str, str]:
    """Inclusive detection_sk range covering every detection between start and end."""
    return utc_iso(start), f"{utc_iso(end)}#￿"
