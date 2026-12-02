from __future__ import annotations

import uuid
from datetime import datetime, timezone

from domain.models import DetectionModel, utc_now
from domain.repositories import ImageStorage
from domain.services.camera import CameraService
from domain.services.detection import DetectionService
from domain.services.image import detect_image_type


class ReceiveDetectionUseCase:
    def __init__(
        self,
        camera_service: CameraService,
        detection_service: DetectionService,
        image_storage: ImageStorage,
    ) -> None:
        self.camera_service = camera_service
        self.detection_service = detection_service
        self.image_storage = image_storage

    def execute(
        self,
        node_id: str,
        camera_id: str,
        confidence: float,
        detected_at: datetime,
        image: bytes,
    ) -> DetectionModel:
        camera = self.camera_service.get(camera_id=camera_id)
        self.camera_service.validate_node(camera=camera, node_id=node_id)
        content_type, extension = detect_image_type(image)

        detection_id = str(uuid.uuid4())
        object_key = self._object_key(camera.organization_id, camera.site_id,
                                      camera.camera_id, detected_at, detection_id, extension)
        self.image_storage.save(key=object_key, content=image, content_type=content_type)

        detection = DetectionModel(
            detection_id=detection_id,
            camera_id=camera.camera_id,
            zone_id=camera.zone_id,
            site_id=camera.site_id,
            organization_id=camera.organization_id,
            node_id=node_id,
            bucket=self.image_storage.bucket,
            object_key=object_key,
            size_bytes=len(image),
            # TODO: face count once the edge sends it.
            count=0,
            confidence=confidence,
            detected_at=detected_at,
            received_at=utc_now(),
        )
        self.detection_service.record(detection=detection)
        return detection

    @staticmethod
    def _object_key(organization_id: str, site_id: str, camera_id: str,
                    detected_at: datetime, detection_id: str, extension: str) -> str:
        """e.g. org_a/site_sp01/cam_01/2026/12/02/<id>.jpg (date in UTC)."""
        if detected_at.tzinfo is None:
            detected_at = detected_at.replace(tzinfo=timezone.utc)
        day = detected_at.astimezone(timezone.utc).strftime("%Y/%m/%d")
        return f"{organization_id}/{site_id}/{camera_id}/{day}/{detection_id}.{extension}"
