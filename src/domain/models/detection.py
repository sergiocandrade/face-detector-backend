from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import Field

from domain.models.common import Model


class DetectionModel(Model):
    """One face captured by a camera (an image in S3 plus this record)."""

    detection_id: str  # unique id (UUID); the image is at bucket/object_key
    camera_id: str
    zone_id: str
    site_id: str
    organization_id: str
    bucket: str
    object_key: str
    count: int = Field(ge=0)
    confidence: float
    detected_at: datetime  # from the file name (camera clock)
    received_at: datetime  # when the backend processed it
    node_id: Optional[str] = None
    size_bytes: Optional[int] = Field(default=None, ge=0)
