from collections.abc import Iterator
from contextlib import contextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exception_handlers import http_exception_handler
from starlette.responses import Response

from domain.exceptions.authentication import EdgeAuthenticationError
from domain.exceptions.domain import ConflictException, DomainException, ForbiddenException, NotFoundException


async def intercept_exception(request: Request, error: Exception) -> Response:
    try:
        with handle_exceptions():
            raise error
    except HTTPException as translated:
        return await http_exception_handler(request, translated)


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainException, intercept_exception)
    app.add_exception_handler(EdgeAuthenticationError, intercept_exception)


@contextmanager
def handle_exceptions() -> Iterator[None]:
    try:
        yield
    except EdgeAuthenticationError:
        # Same message for every reason so callers can't probe which tokens exist.
        raise HTTPException(status_code=401, detail="Invalid or missing access token") from None
    except NotFoundException as error:
        raise HTTPException(status_code=404, detail=str(error)) from None
    except ForbiddenException as error:
        raise HTTPException(status_code=403, detail=str(error)) from None
    except ConflictException as error:
        raise HTTPException(status_code=409, detail=str(error)) from None
    except DomainException as error:
        raise HTTPException(status_code=400, detail=str(error)) from None
