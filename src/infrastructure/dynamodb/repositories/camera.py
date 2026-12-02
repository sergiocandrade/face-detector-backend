from __future__ import annotations

from typing import Optional

from domain.models import CameraModel
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import BY_NODE, BY_ZONE


class DynamoDBCameraRepository(BaseRepository[CameraModel]):
    model = CameraModel

    def __init__(self, table):
        super().__init__(table)

    def save(self, camera: CameraModel) -> None:
        # node_id is left out when None, so unassigned cameras stay out of by_node.
        self._put(camera)

    def get(self, camera_id: str) -> Optional[CameraModel]:
        return self._get(camera_id=camera_id)

    def list_by_zone(self, zone_id: str) -> list[CameraModel]:
        return self._by_index(BY_ZONE, "zone_id", zone_id)

    def list_by_node(self, node_id: str) -> list[CameraModel]:
        return self._by_index(BY_NODE, "node_id", node_id)

    def delete(self, camera_id: str) -> None:
        self._delete(camera_id=camera_id)
