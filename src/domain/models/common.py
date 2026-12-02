from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Status(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class Model(BaseModel):
    """Base for all models: fields are re-validated when assigned."""

    model_config = ConfigDict(validate_assignment=True)
