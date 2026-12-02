from __future__ import annotations

from datetime import datetime
from typing import Optional, Protocol

from domain.models import DetectionModel


class DetectionRepository(Protocol):
    def save(self, detection: DetectionModel) -> bool:
        """Insert; returns False if this detection was already stored."""
        ...

    def list_by_camera(
        self, camera_id: str, start: datetime, end: datetime
    ) -> list[DetectionModel]: ...

    def list_by_zone(
        self, zone_id: str, start: datetime, end: datetime
    ) -> list[DetectionModel]: ...

    def list_by_site(
        self, site_id: str, start: datetime, end: datetime
    ) -> list[DetectionModel]: ...
