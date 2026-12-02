from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import Field

from domain.models.common import Model, Status, utc_now


class Node(Model):
    """Edge computer (GPU box, Jetson) that runs detection and uploads to S3."""

    node_id: str  # e.g. "node_sp01_01"
    site_id: str
    organization_id: str
    name: str
    hostname: Optional[str] = None
    software_version: Optional[str] = None
    last_seen_at: Optional[datetime] = None  # updated by a heartbeat
    status: Status = Status.ACTIVE
    created_at: datetime = Field(default_factory=utc_now)
