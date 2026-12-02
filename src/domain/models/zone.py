from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import Field

from domain.models.common import Model, Status, utc_now


class Zone(Model):
    """Area inside a site: entrance, lobby, parking."""

    zone_id: str  # e.g. "zone_sp01_entrance"
    site_id: str
    organization_id: str
    name: str
    description: Optional[str] = None
    status: Status = Status.ACTIVE
    created_at: datetime = Field(default_factory=utc_now)
