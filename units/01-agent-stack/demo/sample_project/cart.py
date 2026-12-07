"""A tiny shopping-cart module. It has one bug on purpose (see ISSUE.md)."""


def subtotal(prices):
    """Add up a list of item prices."""
    # sum() adds every price in the list. round(..., 2) keeps it to cents,
    # because adding decimals can leave tiny leftovers like 19.999999999.
    return round(sum(prices), 2)


def apply_discount(total, percent_off):
    """Return the total after a percent-off coupon.

    Example: a 10 percent coupon on $50.00 should give $45.00.
    """
    # Reject coupons that make no sense, like -5% or 150% off.
    if percent_off < 0 or percent_off > 100:
        raise ValueError("percent_off must be between 0 and 100")
    # How many dollars the coupon is worth, e.g. 10% of $50.00 is $5.00.
    discount = total * percent_off / 100
    # Return the new total, rounded to cents.
    return round(discount, 2)
