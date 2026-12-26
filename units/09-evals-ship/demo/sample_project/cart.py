"""A tiny shop cart library: the base project for Unit 9's eval cases.

This copy has NO known bugs. Each eval case in ../evals/ puts one bug
back in (its "bug" edit in case.json) to make the repo for that case, the
way a real eval case pins the repo at the commit before the fix.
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
    """Return the percent off for a coupon code, or 0 if the code is unknown."""
    # strip() drops spaces around a pasted code; upper() matches how keys are stored.
    return COUPONS.get(code.strip().upper(), 0)


def apply_discount(total, percent):
    """Return the total after taking `percent` percent off, rounded to cents."""
    # Keep percent between 0 and 100, so a total can never go up or below zero.
    percent = max(0, min(100, percent))
    # 10 percent off 50.00 is 50.00 - 5.00 = 45.00.
    return round(total - total * percent / 100, 2)


def add_tax(total):
    """Return the total with sales tax added, rounded to cents."""
    # Multiply by 1 + rate: 100.00 becomes 105.50.
    return round(total * (1 + TAX_RATE), 2)
