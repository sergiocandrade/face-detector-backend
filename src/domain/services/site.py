from __future__ import annotations

from typing import Optional

from domain.models import Site
from domain.repositories import OrganizationRepository, SiteRepository
from domain.services.errors import NotFoundError


class SiteService:
    def __init__(self, sites: SiteRepository, organizations: OrganizationRepository):
        self.sites = sites
        self.organizations = organizations

    def create(self, site_id: str, organization_id: str, name: str,
               address: Optional[str] = None, timezone: str = "UTC") -> Site:
        if self.organizations.get(organization_id) is None:
            raise NotFoundError("Organization", organization_id)
        site = Site(site_id=site_id, organization_id=organization_id, name=name,
                    address=address, timezone=timezone)
        self.sites.save(site)
        return site

    def get(self, site_id: str) -> Site:
        site = self.sites.get(site_id)
        if site is None:
            raise NotFoundError("Site", site_id)
        return site

    def list_by_organization(self, organization_id: str) -> list[Site]:
        return self.sites.list_by_organization(organization_id)

    def delete(self, site_id: str) -> None:
        self.sites.delete(site_id)
