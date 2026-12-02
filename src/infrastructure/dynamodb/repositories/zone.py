from __future__ import annotations

from typing import Optional

from domain.models import Zone
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import BY_SITE


class DynamoDBZoneRepository(BaseRepository[Zone]):
    model = Zone

    def save(self, zone: Zone) -> None:
        self._put(zone)

    def get(self, zone_id: str) -> Optional[Zone]:
        return self._get(zone_id=zone_id)

    def list_by_site(self, site_id: str) -> list[Zone]:
        return self._by_index(BY_SITE, "site_id", site_id)

    def delete(self, zone_id: str) -> None:
        self._delete(zone_id=zone_id)
