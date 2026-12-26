"""Hidden tests for case-006. IssueBot never sees this file: the grader adds it after the run."""

from cart import coupon_percent


def test_mixed_case():
    """Any mix of capitals works."""
    assert coupon_percent("sAvE10") == 10


def test_unknown_still_zero():
    """Unknown codes still give nothing."""
    assert coupon_percent("nope") == 0
