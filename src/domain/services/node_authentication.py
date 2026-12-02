from __future__ import annotations

import hashlib
import secrets
from datetime import datetime
from typing import Optional

from domain.exceptions.authentication import EdgeAuthenticationError
from domain.models import Node, NodeTokenModel, Status, utc_now
from domain.repositories import NodeRepository, NodeTokenRepository
from domain.services.errors import NotFoundError


def hash_token(token: str) -> str:
    # Tokens are long random strings, so a plain SHA-256 is enough (no salt or
    # slow hash needed) and lets us look the token up by its hash.
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class NodeAuthenticationService:
    """Issues node access tokens and checks them on edge requests."""

    def __init__(self, tokens: NodeTokenRepository, nodes: NodeRepository):
        self.tokens = tokens
        self.nodes = nodes

    def issue_token(self, node_id: str, expires_at: Optional[datetime] = None) -> str:
        """Create a token for a node. The plain token is returned once and never stored."""
        if self.nodes.get(node_id) is None:
            raise NotFoundError("Node", node_id)
        token = secrets.token_urlsafe(32)
        self.tokens.save(NodeTokenModel(token_hash=hash_token(token), node_id=node_id,
                                   expires_at=expires_at))
        return token

    def authenticate(self, token: Optional[str]) -> Node:
        """Return the node that owns this token, or raise EdgeAuthenticationError."""
        if not token:
            raise EdgeAuthenticationError("missing_token", "Missing access token")

        stored = self.tokens.get(hash_token(token))

        if stored is None or stored.status != Status.ACTIVE:
            raise EdgeAuthenticationError("invalid_token", "Invalid access token")
        if stored.expires_at is not None and stored.expires_at <= utc_now():
            raise EdgeAuthenticationError("expired_token", "Access token expired")

        node = self.nodes.get(stored.node_id)
        if node is None or node.status != Status.ACTIVE:
            raise EdgeAuthenticationError("node_inactive", "Node is not active")
        return node

    def revoke(self, token: str) -> None:
        self.tokens.delete(hash_token(token))

    def revoke_all(self, node_id: str) -> None:
        for stored in self.tokens.list_by_node(node_id):
            self.tokens.delete(stored.token_hash)
