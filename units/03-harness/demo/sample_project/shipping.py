"""Shipping costs for the shop. Not related to the coupon bug; it is here so the
project looks like a real one with more than one module."""


def shipping_cost(subtotal, express=False):
    """Return the shipping cost for an order.

    Orders of $35.00 or more ship free (standard only). Express always costs $12.00.
    """
    # Express shipping is a flat fee, no matter how big the order is.
    if express:
        return 12.00
    # Standard shipping is free once the order reaches the free-shipping line.
    if subtotal >= 35.00:
        return 0.00
    # Otherwise standard shipping is a flat $5.99.
    return 5.99
