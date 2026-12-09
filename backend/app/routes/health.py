import logging
import sqlite3

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.config import HEALTH
from app.db import connect

logger = logging.getLogger(__name__)
router = APIRouter(tags=["health"])


@router.get(HEALTH)
def health(request: Request):
    """Report ok only if the database answers a query."""
    try:
        conn = connect(request.app.state.settings.database_path)
        try:
            conn.execute("SELECT 1").fetchone()
        finally:
            conn.close()
    except sqlite3.Error:
        logger.exception("Health check could not reach the database")
        return JSONResponse(
            status_code=503,
            content={"status": "error", "error": "database unavailable"},
        )
    return {"status": "ok"}
