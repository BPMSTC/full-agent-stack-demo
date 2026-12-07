"""Unit tests for cart.py. Two of these fail until the bug in ISSUE.md is fixed."""

import pytest

from cart import apply_discount, subtotal


def test_subtotal_adds_prices():
    assert subtotal([10.00, 5.25, 4.75]) == 20.00


def test_ten_percent_coupon():
    assert apply_discount(50.00, 10) == 45.00


def test_zero_percent_coupon_changes_nothing():
    assert apply_discount(19.99, 0) == 19.99


def test_bad_percent_is_rejected():
    with pytest.raises(ValueError):
        apply_discount(10.00, 150)
