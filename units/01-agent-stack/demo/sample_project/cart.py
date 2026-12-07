"""A tiny shopping-cart module. It has one bug on purpose (see ISSUE.md)."""


def subtotal(prices):
    """Add up a list of item prices."""
    return round(sum(prices), 2)


def apply_discount(total, percent_off):
    """Return the total after a percent-off coupon.

    Example: a 10 percent coupon on $50.00 should give $45.00.
    """
    if percent_off < 0 or percent_off > 100:
        raise ValueError("percent_off must be between 0 and 100")
    discount = total * percent_off / 100
    return round(discount, 2)
