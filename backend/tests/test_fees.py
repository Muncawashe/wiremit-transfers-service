from decimal import Decimal

import pytest

from app.fees import calculate_fee, calculate_total


# The expected results table from the brief
@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
    ],
)
def test_brief_cases(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


# 3% crosses the 2.00 minimum at about 66.67
@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        ("66.66", "2.00"),  # 1.9998, minimum applies
        ("66.67", "2.00"),  # 2.0001 rounds to 2.00
        ("66.68", "2.00"),  # 2.0004 rounds to 2.00
        ("66.84", "2.01"),  # 2.0052, first fee above minimum
    ],
)
def test_minimum_fee_boundary(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        ("123.45", "3.70"),  # 3.7035 rounds down
        ("75.50", "2.27"),   # 2.265 rounds half up
        ("999.99", "30.00"),  # 29.9997 rounds up
    ],
)
def test_rounds_to_cents_half_up(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


@pytest.mark.parametrize("amount", ["100", 100, Decimal("100"), 100.0])
def test_accepts_string_int_decimal_and_float(amount):
    assert calculate_fee(amount) == Decimal("3.00")


def test_float_input_has_no_float_noise():
    # Decimal(66.67) would be 66.6699999...; str() avoids it
    assert calculate_fee(66.67) == Decimal("2.00")


def test_fee_always_has_two_decimal_places():
    assert str(calculate_fee("10")) == "2.00"
    assert str(calculate_fee("1000")) == "30.00"


def test_rejects_boolean():
    with pytest.raises(TypeError):
        calculate_fee(True)


@pytest.mark.parametrize(
    ("amount", "expected_total"),
    [
        ("10.00", "12.00"),
        ("100.00", "103.00"),
        ("123.45", "127.15"),
        ("1000.00", "1030.00"),
    ],
)
def test_total_is_amount_plus_fee(amount, expected_total):
    assert calculate_total(amount) == Decimal(expected_total)
