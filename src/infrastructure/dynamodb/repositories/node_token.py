from __future__ import annotations

import logging
from typing import Optional

from domain.models import NodeTokenModel
from infrastructure.dynamodb.repositories.base import BaseRepository
from infrastructure.dynamodb.table import BY_NODE

logger = logging.getLogger(__name__)


class DynamoDBNodeTokenRepository(BaseRepository[NodeTokenModel]):
    model = NodeTokenModel

    def save(self, token: NodeTokenModel) -> None:
        self._put(token)

    def get(self, token_hash: str) -> Optional[NodeTokenModel]:
        """A malformed token item is treated as no token, so the caller gets a 401."""
        try:
            return self._get(token_hash=token_hash)
        except ValueError:
            logger.warning("Malformed node token item %s", token_hash, exc_info=True)
            return None

    def list_by_node(self, node_id: str) -> list[NodeTokenModel]:
        # Malformed items can't authenticate (see get), so leaving them out is safe.
        return self._by_index(BY_NODE, "node_id", node_id, skip_invalid=True)

    def delete(self, token_hash: str) -> None:
        self._delete(token_hash=token_hash)
