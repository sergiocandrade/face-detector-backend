from __future__ import annotations

from typing import Optional

from domain.models import Site
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import BY_ORGANIZATION


class DynamoDBSiteRepository(BaseRepository[Site]):
    model = Site

    def save(self, site: Site) -> None:
        self._put(site)

    def get(self, site_id: str) -> Optional[Site]:
        return self._get(site_id=site_id)

    def list_by_organization(self, organization_id: str) -> list[Site]:
        return self._by_index(BY_ORGANIZATION, "organization_id", organization_id)

    def delete(self, site_id: str) -> None:
        self._delete(site_id=site_id)
