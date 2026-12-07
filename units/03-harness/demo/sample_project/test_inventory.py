"""Unit tests for inventory.py. All of these pass; they make the suite bigger
for the tool-output comparison in Unit 3, step 2."""

import pytest  # parametrize runs one test function over many inputs

from inventory import in_stock  # the function under test


# Each tuple is (product code, quantity asked for, expected answer).
@pytest.mark.parametrize(
    "code, quantity, expected",
    [
        ("MUG-01", 1, True),     # plenty of mugs
        ("MUG-01", 14, True),    # exactly the number on the shelf
        ("MUG-01", 15, False),   # one more than the shelf holds
        ("TEE-M", 3, True),      # the last three shirts
        ("TEE-M", 4, False),     # more shirts than we have
        ("CAP-02", 1, False),    # sold out
        ("NOPE-99", 1, False),   # a code the shop has never heard of
    ],
)
def test_in_stock(code, quantity, expected):
    assert in_stock(code, quantity) is expected
