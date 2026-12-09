"""FastAPI application factory, routers and error handlers."""

import logging
import sqlite3

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import API_PREFIX, FRONTEND_DIR, Settings
from app.routes import customers, health, transfers

logger = logging.getLogger(__name__)

ROUTERS = [health.router, transfers.router, customers.router]


def error_body(message: str, details: list | None = None) -> dict:
    """Single error shape used by every endpoint."""
    return {"error": message, "details": details or []}


def describe_validation_errors(exc: RequestValidationError) -> tuple[str, list]:
    """Turn Pydantic errors into a readable message and simple details."""
    details = []
    for err in exc.errors():
        if err["type"] == "json_invalid":
            details.append({"field": "body", "message": "request body is not valid JSON"})
            continue
        # Drop the leading "body"/"query"/"path" part of the location
        field = ".".join(str(part) for part in err["loc"][1:]) or str(err["loc"][0])
        details.append({"field": field, "message": err["msg"]})
    if len(details) == 1:
        message = f"{details[0]['field']}: {details[0]['message']}"
    else:
        message = f"Invalid request: {len(details)} problems found"
    return message, details


def register_error_handlers(app: FastAPI) -> None:
    # Brief requires 400, not FastAPI's default 422
    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        message, details = describe_validation_errors(exc)
        return JSONResponse(status_code=400, content=error_body(message, details))

    @app.exception_handler(StarletteHTTPException)
    async def http_handler(request: Request, exc: StarletteHTTPException):
        return JSONResponse(status_code=exc.status_code, content=error_body(str(exc.detail)))

    @app.exception_handler(sqlite3.OperationalError)
    async def database_handler(request: Request, exc: sqlite3.OperationalError):
        logger.exception("Database error on %s", request.url.path)
        return JSONResponse(status_code=503, content=error_body("database unavailable"))

    # Never leak stack traces or SQL to clients
    @app.exception_handler(Exception)
    async def unexpected_handler(request: Request, exc: Exception):
        logger.exception("Unexpected error on %s", request.url.path)
        return JSONResponse(status_code=500, content=error_body("internal server error"))


def create_app(settings: Settings | None = None) -> FastAPI:
    app = FastAPI(title="Wiremit Transfers API", version="1.0.0")
    app.state.settings = settings or Settings()

    for router in ROUTERS:
        app.include_router(router, prefix=API_PREFIX)
        # Unversioned aliases match the paths in the brief
        app.include_router(router, include_in_schema=False)

    register_error_handlers(app)

    # Mounted last so API routes always win
    if FRONTEND_DIR.is_dir():
        app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
    return app


app = create_app()
