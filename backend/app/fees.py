"""Fee calculation for transfers.

Fixes the original version, which had four bugs:
1. used 0.3 (30%) instead of 0.03 (3%);
2. `fee == 2` compared instead of assigning, so no minimum;
3. round(fee) dropped the cents;
4. float arithmetic is inexact for money.
"""

from decimal import ROUND_HALF_UP, Decimal

from app.config import CENT, FEE_RATE, MIN_FEE


def to_decimal(value: Decimal | int | str | float) -> Decimal:
    """Convert input to Decimal without picking up float noise."""
    if isinstance(value, bool):
        raise TypeError("amount must be a number, not a boolean")
    if isinstance(value, Decimal):
        return value
    # str() first, so 66.67 stays 66.67, not 66.669999...
    return Decimal(str(value))


def calculate_fee(amount: Decimal | int | str | float) -> Decimal:
    """Return the fee: 3% of amount, minimum 2.00, rounded half up."""
    fee = max(to_decimal(amount) * FEE_RATE, MIN_FEE)
    return fee.quantize(CENT, rounding=ROUND_HALF_UP)


def calculate_total(amount: Decimal | int | str | float) -> Decimal:
    """Return what the customer pays: amount plus fee."""
    value = to_decimal(amount).quantize(CENT, rounding=ROUND_HALF_UP)
    return value + calculate_fee(value)
