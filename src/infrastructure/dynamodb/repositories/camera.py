from __future__ import annotations

from typing import Optional

from domain.models import Camera
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import BY_NODE, BY_ZONE


class DynamoDBCameraRepository(BaseRepository[Camera]):
    model = Camera

    def __init__(self, table_name):
        super().__init__(table_name)

    def save(self, camera: Camera) -> None:
        # node_id is left out when None, so unassigned cameras stay out of by_node.
        self._put(camera)

    def get(self, camera_id: str) -> Optional[Camera]:
        return self._get(camera_id=camera_id)

    def list_by_zone(self, zone_id: str) -> list[Camera]:
        return self._by_index(BY_ZONE, "zone_id", zone_id)

    def list_by_node(self, node_id: str) -> list[Camera]:
        return self._by_index(BY_NODE, "node_id", node_id)

    def delete(self, camera_id: str) -> None:
        self._delete(camera_id=camera_id)
