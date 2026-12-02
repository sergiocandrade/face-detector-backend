from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import Field

from domain.models.common import Model, Status, utc_now


class CameraModel(Model):
    """Physical camera / video stream. Its id is the device_id in file names."""

    camera_id: str  # e.g. "cam_sp01_ent_01"
    zone_id: str
    site_id: str
    organization_id: str
    name: str
    node_id: Optional[str] = None  # node currently processing this camera
    # Do not store stream credentials here; keep them in Secrets Manager.
    stream_url: Optional[str] = None
    # Face box height / frame height above which a face counts as "close".
    close_face_ratio: Optional[float] = Field(default=None, gt=0, le=1)
    status: Status = Status.ACTIVE
    created_at: datetime = Field(default_factory=utc_now)
