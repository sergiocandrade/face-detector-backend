from __future__ import annotations

from typing import Optional

from domain.models import Zone
from infrastructure.dynamodb import keys, mappers
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import GSI1


class DynamoDBZoneRepository(BaseRepository):
    def save(self, zone: Zone) -> None:
        self.table.put_item(Item=mappers.zone_to_item(zone))

    def get(self, zone_id: str) -> Optional[Zone]:
        return self._get_meta(keys.zone(zone_id), mappers.item_to_zone)

    def list_by_site(self, site_id: str) -> list[Zone]:
        return self._children(GSI1, keys.site(site_id), "ZONE#", mappers.item_to_zone)

    def delete(self, zone_id: str) -> None:
        self._delete_meta(keys.zone(zone_id))
