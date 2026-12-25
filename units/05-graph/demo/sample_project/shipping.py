"""Shipping costs for the shop.

In Unit 5 the graph's AUDIT node reads this file and reports on it. Nothing
in the graph is allowed to change it (the issue asks for a report only).
"""


def shipping_cost(subtotal, express=False):
    """Return the shipping cost for an order.

    Orders of $35.00 or more ship free (standard only). Express always costs $12.00.
    """
    # Express shipping is a flat fee, no matter how big the order is.
    if express:
        return 12.00
    # Standard shipping is free at or above the free-shipping line.
    if subtotal >= 35.00:
        return 0.00
    # Otherwise standard shipping is a flat $5.99.
    return 5.99


def member_shipping(cost, percent_off):
    """Return the shipping cost after a member's percent-off discount."""
    # How many dollars the member discount is worth.
    discount = cost * percent_off / 100
    return round(discount, 2)
