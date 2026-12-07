"""Stock levels for the shop. Not related to the coupon bug; it is here so the
project looks like a real one with more than one module."""

# How many of each item are on the shelf, keyed by product code.
STOCK = {"MUG-01": 14, "TEE-M": 3, "CAP-02": 0}


def in_stock(code, quantity=1):
    """Return True if at least `quantity` of the item is on the shelf."""
    # .get(code, 0) treats an unknown product code as "none on the shelf".
    return STOCK.get(code, 0) >= quantity
