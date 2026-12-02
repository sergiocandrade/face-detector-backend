from __future__ import annotations

import uuid
from datetime import datetime

from domain.models import DetectionModel, utc_now
from domain.services.camera import CameraService
from domain.services.detection import DetectionService


class ReceiveDetectionUseCase:
    def __init__(
        self,
        camera_service: CameraService,
        detection_service: DetectionService,
    ) -> None:
        self.camera_service = camera_service
        self.detection_service = detection_service

    def execute(
        self,
        node_id: str,
        camera_id: str,
        confidence: float,
        generated_at: datetime,
    ) -> DetectionModel:
        camera = self.camera_service.get(camera_id=camera_id)
        self.camera_service.validate_node(camera=camera, node_id=node_id)

        detection = DetectionModel(
            detection_id=str(uuid.uuid4()),
            camera_id=camera.camera_id,
            zone_id=camera.zone_id,
            site_id=camera.site_id,
            organization_id=camera.organization_id,
            node_id=node_id,
            # TODO: real S3 location and face count once the edge sends them.
            bucket="bucket",
            object_key="object_key",
            count=0,
            confidence=confidence,
            generated_at=generated_at,
            received_at=utc_now(),
        )
        self.detection_service.record(detection=detection)
        return detection
