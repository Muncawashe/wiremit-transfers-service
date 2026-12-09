"""Central settings and business constants for the transfers service."""

from decimal import Decimal
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Values read from environment variables (see .env.example)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_path: str = "./data/wiremit.db"


# Static web page, served at / when present
FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"

# Routes
API_PREFIX = "/v1"
HEALTH = "/health"
TRANSFERS = "/transfers"
TRANSFER_BY_ID = "/transfers/{transfer_id}"
TRANSFER_CANCEL = "/transfers/{transfer_id}/cancel"
CUSTOMER_TRANSFERS = "/customers/{customer_id}/transfers"

# Fee rule: 3% of the amount, never below USD 2.00
FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")

# Inclusive transfer amount limits in USD
MIN_AMOUNT = Decimal("10")
MAX_AMOUNT = Decimal("1000")

# Money is always rounded to whole cents
CENT = Decimal("0.01")

TRANSFER_STATUSES = ("PENDING", "PAID", "FAILED", "CANCELLED")
