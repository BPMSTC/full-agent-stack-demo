"""Shipping costs for the shop. Used by the Unit 4 assignment (see
assignment/ISSUE-2.md). The step 3 loop never touches this file."""


def shipping_cost(subtotal, express=False):
    """Return the shipping cost for an order.

    Orders of $35.00 or more ship free (standard only). Express always costs $12.00.
    """
    # Express shipping is a flat fee, no matter how big the order is.
    if express:
        return 12.00
    # Standard shipping is free above the free-shipping line.
    if subtotal > 35.00:
        return 0.00
    # Otherwise standard shipping is a flat $5.99.
    return 5.99
