"""Central settings and business constants for the transfers service."""

from decimal import Decimal

# Fee rule: 3% of the amount, never below USD 2.00
FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")

# Inclusive transfer amount limits in USD
MIN_AMOUNT = Decimal("10")
MAX_AMOUNT = Decimal("1000")

# Money is always rounded to whole cents
CENT = Decimal("0.01")
