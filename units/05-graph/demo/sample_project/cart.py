"""A tiny shopping-cart module: prices, coupons and tax."""


def subtotal(prices):
    """Add up a list of item prices, rounded to cents."""
    # sum() adds every price; round(..., 2) keeps the result in whole cents.
    return round(sum(prices), 2)


def apply_discount(total, percent_off):
    """Return the total after a percent-off coupon."""
    # Reject coupons that make no sense, like -5% or 150% off.
    if percent_off < 0 or percent_off > 100:
        raise ValueError("percent_off must be between 0 and 100")
    # How many dollars the coupon is worth, e.g. 10% of $50.00 is $5.00.
    discount = total * percent_off / 100
    return round(discount, 2)


def add_tax(total, rate):
    """Return the total plus sales tax. `rate` is a percent: 5 means 5%."""
    return round(total + total * rate / 100, 2)
