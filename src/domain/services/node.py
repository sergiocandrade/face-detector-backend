from __future__ import annotations

from datetime import datetime
from typing import Optional

from domain.models import Node, utc_now
from domain.repositories import NodeRepository, SiteRepository
from domain.services.errors import NotFoundError


class NodeService:
    def __init__(self, nodes: NodeRepository, sites: SiteRepository):
        self.nodes = nodes
        self.sites = sites

    def create(self, node_id: str, site_id: str, name: str,
               hostname: Optional[str] = None,
               software_version: Optional[str] = None) -> Node:
        """organization_id is copied from the site."""
        site = self.sites.get(site_id)
        if site is None:
            raise NotFoundError("Site", site_id)
        node = Node(node_id=node_id, site_id=site_id,
                    organization_id=site.organization_id, name=name,
                    hostname=hostname, software_version=software_version)
        self.nodes.save(node)
        return node

    def get(self, node_id: str) -> Node:
        node = self.nodes.get(node_id)
        if node is None:
            raise NotFoundError("Node", node_id)
        return node

    def list_by_site(self, site_id: str) -> list[Node]:
        return self.nodes.list_by_site(site_id)

    def heartbeat(self, node_id: str, seen_at: Optional[datetime] = None) -> None:
        self.nodes.update_last_seen(node_id, seen_at or utc_now())

    def delete(self, node_id: str) -> None:
        self.nodes.delete(node_id)
