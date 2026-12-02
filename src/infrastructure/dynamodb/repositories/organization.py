from __future__ import annotations

from typing import Optional

from domain.models import Organization
from infrastructure.dynamodb.repositories.base import BaseRepository


class DynamoDBOrganizationRepository(BaseRepository[Organization]):
    model = Organization

    def save(self, organization: Organization) -> None:
        self._put(organization)

    def get(self, organization_id: str) -> Optional[Organization]:
        return self._get(organization_id=organization_id)

    def list_all(self) -> list[Organization]:
        # Few organizations, so a scan is fine.
        return self._scan()

    def delete(self, organization_id: str) -> None:
        self._delete(organization_id=organization_id)
