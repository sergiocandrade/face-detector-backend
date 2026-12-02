from __future__ import annotations

from typing import Optional

from domain.models import Camera
from infrastructure.dynamodb import keys, mappers
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import GSI1, GSI2


class DynamoDBCameraRepository(BaseRepository):
    def save(self, camera: Camera) -> None:
        self.table.put_item(Item=mappers.camera_to_item(camera))

    def get(self, camera_id: str) -> Optional[Camera]:
        return self._get_meta(keys.camera(camera_id), mappers.item_to_camera)

    def list_by_zone(self, zone_id: str) -> list[Camera]:
        return self._children(GSI1, keys.zone(zone_id), "CAMERA#", mappers.item_to_camera)

    def list_by_node(self, node_id: str) -> list[Camera]:
        return self._children(GSI2, keys.node(node_id), "CAMERA#", mappers.item_to_camera)

    def delete(self, camera_id: str) -> None:
        self._delete_meta(keys.camera(camera_id))
