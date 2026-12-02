from __future__ import annotations

from datetime import datetime

from pydantic import Field

from domain.models.common import Model, Status, utc_now


class Organization(Model):
    """Customer or company that owns sites (tenant)."""

    organization_id: str  # e.g. "org_acme"
    name: str
    status: Status = Status.ACTIVE
    created_at: datetime = Field(default_factory=utc_now)
