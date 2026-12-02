from __future__ import annotations

from typing import Optional

from domain.models import Organization
from infrastructure.dynamodb import keys, mappers
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import GSI1


class DynamoDBOrganizationRepository(BaseRepository):
    def save(self, organization: Organization) -> None:
        self.table.put_item(Item=mappers.organization_to_item(organization))

    def get(self, organization_id: str) -> Optional[Organization]:
        return self._get_meta(keys.org(organization_id), mappers.item_to_organization)

    def list_all(self) -> list[Organization]:
        return self._children(GSI1, keys.ALL_ORGS, "ORG#", mappers.item_to_organization)

    def delete(self, organization_id: str) -> None:
        self._delete_meta(keys.org(organization_id))
