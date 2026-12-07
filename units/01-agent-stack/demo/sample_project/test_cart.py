"""Unit tests for cart.py. Two of these fail until the bug in ISSUE.md is fixed."""

import pytest  # gives us pytest.raises for checking that an error happens

from cart import apply_discount, subtotal  # the two functions under test


def test_subtotal_adds_prices():
    # Three prices that add up to exactly $20.00.
    assert subtotal([10.00, 5.25, 4.75]) == 20.00


def test_ten_percent_coupon():
    # The example from the bug report: 10% off $50.00 should leave $45.00.
    assert apply_discount(50.00, 10) == 45.00


def test_zero_percent_coupon_changes_nothing():
    # A 0% coupon should leave the total exactly as it was.
    assert apply_discount(19.99, 0) == 19.99


def test_bad_percent_is_rejected():
    # 150% off is impossible, so the function must raise ValueError.
    with pytest.raises(ValueError):
        apply_discount(10.00, 150)
