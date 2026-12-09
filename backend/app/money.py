"""Convert between Decimal dollars and integer cents."""

from decimal import ROUND_HALF_UP, Decimal

from app.config import CENT


def to_cents(value: Decimal) -> int:
    """Decimal dollars to integer cents, for storage."""
    return int(value.quantize(CENT, rounding=ROUND_HALF_UP) * 100)


def from_cents(cents: int) -> str:
    """Integer cents to a 2-decimal string, e.g. 200 -> '2.00'."""
    return str(Decimal(cents).scaleb(-2))
