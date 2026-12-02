from __future__ import annotations

from datetime import datetime

from domain.models import DetectionModel
from domain.repositories import DetectionRepository


class DetectionService:
    def __init__(self, detections: DetectionRepository):
        self.detections = detections

    def record(self, detection: DetectionModel) -> bool:
        """Store a detection; returns False if it was already stored (duplicate event)."""
        return self.detections.save(detection)

    def list_by_camera(self, camera_id: str, start: datetime, end: datetime) -> list[DetectionModel]:
        return self.detections.list_by_camera(camera_id, start, end)

    def list_by_zone(self, zone_id: str, start: datetime, end: datetime) -> list[DetectionModel]:
        return self.detections.list_by_zone(zone_id, start, end)

    def list_by_site(self, site_id: str, start: datetime, end: datetime) -> list[DetectionModel]:
        return self.detections.list_by_site(site_id, start, end)
