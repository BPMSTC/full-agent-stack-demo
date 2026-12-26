"""The existing tests for cart.py. They all pass before and after the fix.

IssueBot must NOT edit this file (the map says so, the settings file
denies it, and a PreToolUse hook blocks it). A fix adds a NEW test file
instead, such as test_issue5.py.
"""

# Import the functions under test from cart.py in the same folder.
from cart import add_tax, apply_discount, coupon_percent, subtotal


def test_subtotal():
    """Three prices add up to their sum, rounded to cents."""
    assert subtotal([10.00, 5.25, 4.75]) == 20.00


def test_known_coupon():
    """A coupon typed exactly as stored gives its percent."""
    assert coupon_percent("SAVE10") == 10


def test_unknown_coupon():
    """A code the shop doesn't have gives no discount (it must not crash checkout)."""
    assert coupon_percent("NOPE") == 0


def test_ten_percent_off():
    """10 percent off 50.00 leaves 45.00."""
    assert apply_discount(50.00, 10) == 45.00


def test_tax():
    """5.5 percent tax on 100.00 makes 105.50."""
    assert add_tax(100.00) == 105.50
