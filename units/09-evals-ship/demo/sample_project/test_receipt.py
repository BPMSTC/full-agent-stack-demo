"""The existing tests for receipt.py. IssueBot must not edit them either."""

# Import the functions under test from receipt.py in the same folder.
from receipt import receipt_lines, receipt_total


def test_total_no_coupon():
    """100.00 plus 5.5% tax is 105.50."""
    assert receipt_total([60.00, 40.00]) == 105.50


def test_lines_start_with_subtotal():
    """The first printed row is the subtotal."""
    assert receipt_lines([10.00])[0] == "Subtotal: 10.00"
