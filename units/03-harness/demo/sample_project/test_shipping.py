"""Unit tests for shipping.py. All of these pass; they are here so the test
suite is big enough that raw pytest output gets long (Unit 3, step 2)."""

import pytest  # parametrize runs one test function over many inputs

from shipping import shipping_cost  # the function under test


# Each tuple is (order subtotal, expected standard shipping cost).
# parametrize turns this one function into one test per tuple.
@pytest.mark.parametrize(
    "subtotal, expected",
    [(0.00, 5.99), (10.00, 5.99), (34.99, 5.99), (35.00, 0.00), (35.01, 0.00), (120.00, 0.00)],
)
def test_standard_shipping(subtotal, expected):
    # Under $35.00 pays the flat fee; $35.00 and up ships free.
    assert shipping_cost(subtotal) == expected


# Express is a flat $12.00 whatever the order size, so check small and large orders.
@pytest.mark.parametrize("subtotal", [0.00, 20.00, 35.00, 500.00])
def test_express_is_flat(subtotal):
    assert shipping_cost(subtotal, express=True) == 12.00
