from __future__ import annotations

from domain.exceptions.camera import CameraNotAssociatedwithNode, CameraNotFoundException
from domain.models import CameraModel
from domain.repositories import CameraRepository


class CameraService:
    def __init__(self, cameras: CameraRepository):
        self.cameras = cameras

    def get(self, camera_id: str) -> CameraModel:
        camera = self.cameras.get(camera_id)
        if camera is None:
            raise CameraNotFoundException()
        return camera

    def validate_node(self, camera: CameraModel, node_id: str) -> None:
        if camera.node_id != node_id:
            raise CameraNotAssociatedwithNode()
