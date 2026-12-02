from __future__ import annotations

from domain.models import Organization
from domain.repositories import OrganizationRepository
from domain.services.errors import NotFoundError


class OrganizationService:
    def __init__(self, organizations: OrganizationRepository):
        self.organizations = organizations

    def create(self, organization_id: str, name: str) -> Organization:
        organization = Organization(organization_id=organization_id, name=name)
        self.organizations.save(organization)
        return organization

    def get(self, organization_id: str) -> Organization:
        organization = self.organizations.get(organization_id)
        if organization is None:
            raise NotFoundError("Organization", organization_id)
        return organization

    def list_all(self) -> list[Organization]:
        return self.organizations.list_all()

    def delete(self, organization_id: str) -> None:
        self.organizations.delete(organization_id)
