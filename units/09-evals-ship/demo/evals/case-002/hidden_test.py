"""Hidden tests for case-002. IssueBot never sees this file: the grader adds it after the run."""

from cart import coupon_percent


def test_mixed_case():
    """Any mix of capitals works, not only the one in the issue."""
    assert coupon_percent("SaVe10") == 10


def test_tab_and_spaces():
    """A tab counts as a space too."""
    assert coupon_percent("\tsave25  ") == 25


def test_unknown_still_zero():
    """Unknown codes still give nothing."""
    assert coupon_percent("nope") == 0
