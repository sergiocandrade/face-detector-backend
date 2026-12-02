from __future__ import annotations

from datetime import datetime
from typing import Optional

from domain.models import Node
from infrastructure.dynamodb import keys
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import BY_SITE


class DynamoDBNodeRepository(BaseRepository[Node]):
    model = Node

    def save(self, node: Node) -> None:
        self._put(node)

    def get(self, node_id: str) -> Optional[Node]:
        return self._get(node_id=node_id)

    def list_by_site(self, site_id: str) -> list[Node]:
        return self._by_index(BY_SITE, "site_id", site_id)

    def update_last_seen(self, node_id: str, seen_at: datetime) -> None:
        """Heartbeat: only touches last_seen_at, and only if the node exists."""
        self.table.update_item(
            Key={"node_id": node_id},
            UpdateExpression="SET last_seen_at = :t",
            ConditionExpression="attribute_exists(node_id)",
            ExpressionAttributeValues={":t": keys.utc_iso(seen_at)},
        )

    def delete(self, node_id: str) -> None:
        self._delete(node_id=node_id)
