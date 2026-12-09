import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app import repository
from app.config import CUSTOMER_TRANSFERS, TRANSFER_STATUSES
from app.db import get_db
from app.routes.transfers import normalise_id
from app.schemas import ErrorOut, TransferOut

router = APIRouter(tags=["customers"])


@router.get(CUSTOMER_TRANSFERS, response_model=list[TransferOut],
            responses={400: {"model": ErrorOut}, 404: {"model": ErrorOut}})
def list_customer_transfers(
    customer_id: str,
    status_filter: str | None = Query(
        None, alias="status", description=f"One of {', '.join(TRANSFER_STATUSES)}"
    ),
    conn: sqlite3.Connection = Depends(get_db),
):
    customer_id = normalise_id(customer_id, "customer not found")
    if not repository.customer_exists(conn, customer_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "customer not found")

    if status_filter is not None:
        # Accept any case, e.g. ?status=pending
        status_filter = status_filter.strip().upper()
        if status_filter not in TRANSFER_STATUSES:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                f"status must be one of {', '.join(TRANSFER_STATUSES)}",
            )
    return repository.list_customer_transfers(conn, customer_id, status_filter)
