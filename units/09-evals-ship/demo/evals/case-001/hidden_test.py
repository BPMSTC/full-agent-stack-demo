"""Hidden tests for case-001. IssueBot never sees this file: the grader adds it after the run."""

from cart import apply_discount, coupon_percent


def test_save25_is_25():
    """The coupon table has the right number."""
    assert coupon_percent("SAVE25") == 25


def test_save25_discount():
    """25 percent off 100.00 leaves 75.00."""
    assert apply_discount(100.00, coupon_percent("SAVE25")) == 75.00
