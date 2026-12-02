"""Maps domain errors to HTTP status codes. Shared by the FastAPI app and the Lambdas."""

from typing import Optional

from domain.exceptions.authentication import EdgeAuthenticationError
from domain.exceptions.domain import ConflictException, DomainException, ForbiddenException, NotFoundException

# Same message for every auth failure so callers can't probe which tokens exist.
AUTHENTICATION_FAILED = "Invalid or missing access token"


def to_http_error(error: Exception) -> Optional[tuple[int, str]]:
    """(status code, detail) for a known error, or None if it should be a 500."""
    if isinstance(error, EdgeAuthenticationError):
        return 401, AUTHENTICATION_FAILED
    if isinstance(error, NotFoundException):
        return 404, str(error)
    if isinstance(error, ForbiddenException):
        return 403, str(error)
    if isinstance(error, ConflictException):
        return 409, str(error)
    if isinstance(error, DomainException):
        return 400, str(error)
    return None
