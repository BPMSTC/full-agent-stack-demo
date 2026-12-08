# Tiny Shop (Unit 4 version)

The practice project for the Unit 4 loop. **For the instructor and students,
not for the model:** the loop never sends this file to the model.

`cart.py` has three bugs on purpose. `ISSUE.md` reports only the first one.

1. `apply_discount` returns the discount instead of the new total (the reported bug).
2. `subtotal` does not round to cents, so `0.10 + 0.20` gives `0.30000000000000004`.
3. `add_tax` treats the rate as a fraction, but callers pass a percent (5 means 5%).

The comments in `cart.py` do not mention the bugs, so the model can only find
bugs 2 and 3 through the loop's feedback. `test_cart.py` is the judge: the
model never sees it and can never write it.
