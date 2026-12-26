"""Hidden tests for case-004. IssueBot never sees this file: the grader adds it after the run."""

from receipt import receipt_lines, receipt_total


def test_receipt_mixed_case():
    """25% off 200.00 is 150.00; plus 5.5% tax is 158.25."""
    assert receipt_total([200.00], "Save25") == 158.25


def test_receipt_lines_total_row():
    """The printed total row uses the coupon too."""
    assert receipt_lines([100.00], "save10")[-1] == "Total: 94.95"
