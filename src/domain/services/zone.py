from __future__ import annotations

from typing import Optional

from domain.models import Zone
from domain.repositories import SiteRepository, ZoneRepository
from domain.services.errors import NotFoundError


class ZoneService:
    def __init__(self, zones: ZoneRepository, sites: SiteRepository):
        self.zones = zones
        self.sites = sites

    def create(self, zone_id: str, site_id: str, name: str,
               description: Optional[str] = None) -> Zone:
        """organization_id is copied from the site."""
        site = self.sites.get(site_id)
        if site is None:
            raise NotFoundError("Site", site_id)
        zone = Zone(zone_id=zone_id, site_id=site_id,
                    organization_id=site.organization_id,
                    name=name, description=description)
        self.zones.save(zone)
        return zone

    def get(self, zone_id: str) -> Zone:
        zone = self.zones.get(zone_id)
        if zone is None:
            raise NotFoundError("Zone", zone_id)
        return zone

    def list_by_site(self, site_id: str) -> list[Zone]:
        return self.zones.list_by_site(site_id)

    def delete(self, zone_id: str) -> None:
        self.zones.delete(zone_id)
