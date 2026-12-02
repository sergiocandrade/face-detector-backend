from __future__ import annotations

from typing import Optional

from domain.exceptions.camera import CameraNotAssociatedwithNode, CameraNotFoundException
from domain.models import Camera
from domain.repositories import CameraRepository, NodeRepository, ZoneRepository
from domain.services.errors import NotFoundError


class CameraService:
    def __init__(self, cameras: CameraRepository, zones: ZoneRepository,
                 nodes: NodeRepository):
        self.cameras = cameras
        self.zones = zones
        self.nodes = nodes

    def create(self, camera_id: str, zone_id: str, name: str,
               node_id: Optional[str] = None,
               stream_url: Optional[str] = None,
               close_face_ratio: Optional[float] = None) -> Camera:
        """site_id and organization_id are copied from the zone."""
        zone = self.zones.get(zone_id)
        if zone is None:
            raise NotFoundError("Zone", zone_id)
        if node_id is not None:
            self._require_node(node_id)
        camera = Camera(camera_id=camera_id, zone_id=zone_id,
                        site_id=zone.site_id,
                        organization_id=zone.organization_id, name=name,
                        node_id=node_id, stream_url=stream_url,
                        close_face_ratio=close_face_ratio)
        self.cameras.save(camera)
        return camera

    def get(self, camera_id: str) -> Camera:
        camera = self.cameras.get(camera_id)
        if camera is None:
            raise CameraNotFoundException("Camera", camera_id)
        return camera

    def list_by_zone(self, zone_id: str) -> list[Camera]:
        return self.cameras.list_by_zone(zone_id)

    def list_by_node(self, node_id: str) -> list[Camera]:
        return self.cameras.list_by_node(node_id)

    def assign_node(self, camera_id: str, node_id: Optional[str]) -> Camera:
        """Move a camera to another node (or None to unassign); its id stays the same."""
        camera = self.get(camera_id)
        if node_id is not None:
            self._require_node(node_id)
        camera.node_id = node_id
        self.cameras.save(camera)
        return camera

    def delete(self, camera_id: str) -> None:
        self.cameras.delete(camera_id)

    def _require_node(self, node_id: str) -> None:
        if self.nodes.get(node_id) is None:
            raise NotFoundError("Node", node_id)

    def validate_node(camera:Camera, node_id):
        if camera.node_id != node_id:
            raise CameraNotAssociatedwithNode()

