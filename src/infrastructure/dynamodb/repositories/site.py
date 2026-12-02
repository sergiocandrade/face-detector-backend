from __future__ import annotations

from typing import Optional

from domain.models import Site
from infrastructure.dynamodb import keys, mappers
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import GSI1


class DynamoDBSiteRepository(BaseRepository):
    def save(self, site: Site) -> None:
        self.table.put_item(Item=mappers.site_to_item(site))

    def get(self, site_id: str) -> Optional[Site]:
        return self._get_meta(keys.site(site_id), mappers.item_to_site)

    def list_by_organization(self, organization_id: str) -> list[Site]:
        return self._children(GSI1, keys.org(organization_id), "SITE#", mappers.item_to_site)

    def delete(self, site_id: str) -> None:
        self._delete_meta(keys.site(site_id))
