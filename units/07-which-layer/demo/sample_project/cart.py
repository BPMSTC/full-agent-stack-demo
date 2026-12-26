"""A tiny shop cart library: the project IssueBot fixes in Units 6 and 7.

This is the "real repo" for the demo. It has one bug, reported in
ISSUE.md as Issue #5: coupon codes only work when they are typed in
capital letters with no spaces around them.

The demo never edits this file. Each run copies the whole sample_project
folder to a workspace first, and the agent edits the copy.
"""

# The coupons the shop accepts, and the percent each one takes off.
# Keys are stored in capital letters with no spaces.
COUPONS = {"SAVE10": 10, "SAVE25": 25}

# Sales tax rate (5.5%), used by add_tax().
TAX_RATE = 0.055


def subtotal(prices):
    """Add up a list of item prices and round to cents."""
    # sum() adds the numbers; round(..., 2) keeps two decimal places (cents).
    return round(sum(prices), 2)


def coupon_percent(code):
    """Return the percent off for a coupon code, or 0 if the code is unknown.

    BUG (Issue #5): the code is looked up exactly as typed, so "save10" and
    " SAVE10" are not found, even though they are the same coupon.
    """
    # dict.get(key, 0) returns the value for key, or 0 when the key is missing.
    return COUPONS.get(code, 0)


def apply_discount(total, percent):
    """Return the total after taking `percent` percent off, rounded to cents."""
    # 10 percent off 50.00 is 50.00 - 5.00 = 45.00.
    return round(total - total * percent / 100, 2)


def add_tax(total):
    """Return the total with sales tax added, rounded to cents."""
    # Multiply by 1 + rate: 100.00 becomes 105.50.
    return round(total * (1 + TAX_RATE), 2)
