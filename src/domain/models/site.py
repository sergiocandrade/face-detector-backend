from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import Field

from domain.models.common import Model, Status, utc_now


class Site(Model):
    """Physical place being monitored: a building, store, campus."""

    site_id: str  # e.g. "site_sp01"
    organization_id: str
    name: str
    address: Optional[str] = None
    timezone: str = "UTC"  # IANA name, e.g. "America/Sao_Paulo"
    status: Status = Status.ACTIVE
    created_at: datetime = Field(default_factory=utc_now)
