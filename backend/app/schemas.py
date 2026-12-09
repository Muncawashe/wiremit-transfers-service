"""Request and response models (camelCase on the wire)."""

from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic_core import PydanticCustomError

from app.config import CENT, MAX_AMOUNT, MIN_AMOUNT


class TransferCreate(BaseModel):
    # Unknown fields like "fee" are rejected, never trusted
    model_config = ConfigDict(extra="forbid")

    customer_id: UUID = Field(alias="customerId")
    recipient_id: UUID = Field(alias="recipientId")
    amount: Decimal = Field(allow_inf_nan=False, examples=["100.00"])

    @field_validator("amount", mode="before")
    @classmethod
    def reject_booleans(cls, value):
        # Python treats True as 1, so block it explicitly
        if isinstance(value, bool):
            raise PydanticCustomError("amount_type", "must be a number")
        return value

    @field_validator("amount")
    @classmethod
    def check_amount(cls, value: Decimal) -> Decimal:
        if not MIN_AMOUNT <= value <= MAX_AMOUNT:
            raise PydanticCustomError(
                "amount_range",
                f"must be between {MIN_AMOUNT} and {MAX_AMOUNT} USD",
            )
        if value != value.quantize(CENT):
            raise PydanticCustomError(
                "amount_precision", "must have at most 2 decimal places"
            )
        return value.quantize(CENT)


class TransferOut(BaseModel):
    """A transfer as returned by the API. Money is a string."""

    id: str = Field(examples=["963de5ed-e1ed-4c51-84cd-681102aec6c9"])
    customerId: str
    recipientId: str
    amount: str = Field(examples=["100.00"])
    fee: str = Field(examples=["3.00"])
    total: str = Field(examples=["103.00"])
    status: str = Field(examples=["PENDING"])
    createdAt: str = Field(examples=["2026-12-09T10:00:00Z"])


class ErrorOut(BaseModel):
    error: str
    details: list = []
