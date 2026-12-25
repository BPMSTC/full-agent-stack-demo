"""Builds the lines of a printed receipt from cart.py's math.

The checkout page calls receipt_lines() and prints each line it returns.
"""

# The math lives in cart.py; this file only puts it into words.
from cart import TAX_RATE, add_tax, apply_discount, coupon_percent, subtotal


def receipt_total(prices, code=""):
    """Return the amount to pay: subtotal, minus the coupon, plus tax."""
    # Same order as the checkout: discount first, then tax on what is left.
    after_coupon = apply_discount(subtotal(prices), coupon_percent(code))
    return add_tax(after_coupon)


def tax_label():
    """Return the words printed next to the tax, such as "Tax (5.5%)"."""
    # :g drops a trailing ".0", so 5.0 prints as 5 and 5.5 prints as 5.5.
    return f"Tax ({TAX_RATE * 100:g}%)"


def receipt_lines(prices, code=""):
    """Return the receipt as a list of text lines, one per printed row."""
    # The subtotal row, the tax label row and the total row, in that order.
    return [f"Subtotal: {subtotal(prices):.2f}",
            tax_label(),
            f"Total: {receipt_total(prices, code):.2f}"]
