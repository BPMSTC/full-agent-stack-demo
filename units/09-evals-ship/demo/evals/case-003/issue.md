# Issue #12: A 150% discount gives a negative total

**Reported by:** the support team

A staff discount was typed as 150 and the checkout total went negative.
A negative percent (typed by mistake) raised the price instead.

## Acceptance criteria

1. `apply_discount(50.00, 150)` returns 0.0.
2. `apply_discount(50.00, -10)` returns 50.0.
3. `apply_discount(50.00, 10)` still returns 45.0.
4. All the existing tests still pass.
