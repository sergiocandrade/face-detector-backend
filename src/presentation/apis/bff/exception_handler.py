from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from domain.exceptions.authentication import EdgeAuthenticationError
from domain.exceptions.domain import DomainException
from presentation.http_errors import to_http_error


async def intercept_exception(request: Request, error: Exception) -> JSONResponse:
    status_code, detail = to_http_error(error) or (500, "Internal Server Error")
    return JSONResponse(status_code=status_code, content={"detail": detail})


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainException, intercept_exception)
    app.add_exception_handler(EdgeAuthenticationError, intercept_exception)
