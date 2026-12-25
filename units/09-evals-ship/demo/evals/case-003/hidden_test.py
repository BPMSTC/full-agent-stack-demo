"""Hidden tests for case-003. IssueBot never sees this file: the grader adds it after the run."""

from cart import apply_discount


def test_exactly_100():
    """100 percent off is free."""
    assert apply_discount(80.00, 100) == 0.0


def test_large_negative():
    """A big negative percent still takes nothing off."""
    assert apply_discount(80.00, -500) == 80.0


def test_normal_discount():
    """A normal discount is unchanged."""
    assert apply_discount(80.00, 25) == 60.0
