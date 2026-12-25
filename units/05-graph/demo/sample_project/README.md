# Tiny Shop (Unit 5 version)

The practice project for the Unit 5 graph. **For the instructor and students,
not for the model:** the graph never sends this file to the model.

`ISSUE.md` asks for three kinds of work, which is why it needs a graph:

1. **Fix** `apply_discount` in `cart.py`: it returns the discount instead of
   the new total. `test_ten_percent_coupon` fails until it is fixed.
2. **Audit** `shipping.py`: `member_shipping` has the same mistake on purpose.
   The issue asks for a report only, so the graph must not change this file.
3. **Docs**: one new line under "Unreleased" in `CHANGELOG.md`.

The other three tests in `test_cart.py` pass from the start.
