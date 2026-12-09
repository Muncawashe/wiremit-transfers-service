import sqlite3
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from app import repository
from app.config import TRANSFER_BY_ID, TRANSFER_CANCEL, TRANSFERS
from app.db import get_db
from app.fees import calculate_fee
from app.money import to_cents
from app.schemas import ErrorOut, TransferCreate, TransferOut

router = APIRouter(tags=["transfers"])

ERRORS = {400: {"model": ErrorOut}, 404: {"model": ErrorOut}}


def normalise_id(value: str, not_found_message: str) -> str:
    """Return the canonical UUID string; malformed ids are simply not found."""
    try:
        return str(UUID(value))
    except ValueError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, not_found_message) from None


@router.post(TRANSFERS, status_code=status.HTTP_201_CREATED,
             response_model=TransferOut, responses=ERRORS)
def create_transfer(body: TransferCreate, conn: sqlite3.Connection = Depends(get_db)):
    customer_id = str(body.customer_id)
    recipient_id = str(body.recipient_id)

    if not repository.customer_exists(conn, customer_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "customer not found")

    owner_id = repository.get_recipient_owner(conn, recipient_id)
    if owner_id is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "recipient not found")
    if owner_id != customer_id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            "recipient does not belong to this customer")

    # Fee and total are always computed server-side
    fee = calculate_fee(body.amount)
    return repository.insert_transfer(
        conn,
        customer_id,
        recipient_id,
        amount_cents=to_cents(body.amount),
        fee_cents=to_cents(fee),
        total_cents=to_cents(body.amount + fee),
    )


@router.get(TRANSFER_BY_ID, response_model=TransferOut, responses=ERRORS)
def get_transfer(transfer_id: str, conn: sqlite3.Connection = Depends(get_db)):
    transfer = repository.get_transfer(conn, normalise_id(transfer_id, "transfer not found"))
    if transfer is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "transfer not found")
    return transfer


@router.patch(TRANSFER_CANCEL, response_model=TransferOut,
              responses={404: {"model": ErrorOut}, 409: {"model": ErrorOut}})
def cancel_transfer(transfer_id: str, conn: sqlite3.Connection = Depends(get_db)):
    transfer_id = normalise_id(transfer_id, "transfer not found")
    cancelled = repository.cancel_pending_transfer(conn, transfer_id)
    if cancelled is not None:
        return cancelled
    # Nothing updated: either missing or not PENDING
    existing = repository.get_transfer(conn, transfer_id)
    if existing is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "transfer not found")
    raise HTTPException(
        status.HTTP_409_CONFLICT,
        f"only PENDING transfers can be cancelled; this one is {existing['status']}",
    )
