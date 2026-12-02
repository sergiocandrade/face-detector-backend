from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import Field

from domain.models.common import Model, Status, utc_now


class NodeTokenModel(Model):
    """Access token a node uses to call the edge API. Only its hash is stored."""

    token_hash: str  # SHA-256 hex of the token
    node_id: str
    expires_at: Optional[datetime] = None  # None = never expires
    status: Status = Status.ACTIVE  # set INACTIVE to revoke
    created_at: datetime = Field(default_factory=utc_now)
