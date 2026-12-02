from collections.abc import Callable
from typing import Optional

from dependency_injector.wiring import Provider, inject
from fastapi import Depends
from fastapi.security import APIKeyHeader

from domain.models import Node
from domain.services.node_authentication import NodeAuthenticationService
from presentation.apis.bff.containers import Container

NODE_TOKEN_HEADER = "X-Node-Token"
# auto_error=False: a missing header goes through our own 401 handling.
node_token_header = APIKeyHeader(name=NODE_TOKEN_HEADER, auto_error=False)


@inject
def get_node_authentication_service(
    service_provider: Callable[[], NodeAuthenticationService] = Depends(
        Provider[Container.node_authentication_service]
    ),
) -> NodeAuthenticationService:
    return service_provider()


def get_authenticated_node(
    token: Optional[str] = Depends(node_token_header),
    service: NodeAuthenticationService = Depends(get_node_authentication_service),
) -> Node:
    """Reads the `X-Node-Token: <token>` header and returns the node it belongs to."""
    return service.authenticate(token)
