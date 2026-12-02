from __future__ import annotations

from datetime import datetime
from typing import Optional

from domain.models import Node
from infrastructure.dynamodb import keys, mappers
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import GSI1


class DynamoDBNodeRepository(BaseRepository):
    def save(self, node: Node) -> None:
        self.table.put_item(Item=mappers.node_to_item(node))

    def get(self, node_id: str) -> Optional[Node]:
        return self._get_meta(keys.node(node_id), mappers.item_to_node)

    def list_by_site(self, site_id: str) -> list[Node]:
        return self._children(GSI1, keys.site(site_id), "NODE#", mappers.item_to_node)

    def update_last_seen(self, node_id: str, seen_at: datetime) -> None:
        """Heartbeat: only touches last_seen_at, and only if the node exists."""
        self.table.update_item(
            Key={"PK": keys.node(node_id), "SK": keys.META},
            UpdateExpression="SET last_seen_at = :t",
            ConditionExpression="attribute_exists(PK)",
            ExpressionAttributeValues={":t": keys.utc_iso(seen_at)},
        )

    def delete(self, node_id: str) -> None:
        self._delete_meta(keys.node(node_id))
