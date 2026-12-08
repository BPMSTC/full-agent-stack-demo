"""Unit tests for cart.py. One of the four fails until the coupon bug is fixed.

In the Unit 5 graph these tests are the check inside the FIX node's cycle.
The model never sees this file: the SCOPE node gets only the test names, and
the FIX node gets only the failing lines that code pulls from pytest's report.
"""

import pytest  # gives us pytest.raises for checking that an error happens

from cart import add_tax, apply_discount, subtotal  # the functions under test


def test_ten_percent_coupon():
    # The example from the issue: 10% off $50.00 should leave $45.00.
    assert apply_discount(50.00, 10) == 45.00


def test_bad_percent_is_rejected():
    # 150% off is impossible, so the function must raise ValueError.
    with pytest.raises(ValueError):
        apply_discount(10.00, 150)


def test_subtotal_rounds_to_cents():
    # 0.10 + 0.20 is 0.30 in money, even though floats add up to 0.30000000000000004.
    assert subtotal([0.10, 0.20]) == 0.30


def test_tax_is_a_percent():
    # A 5% sales tax: $20.00 plus 5% is $21.00.
    assert add_tax(20.00, 5) == 21.00
