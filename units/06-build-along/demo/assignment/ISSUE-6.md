# Issue #6: A 150% coupon makes the total negative

**Reported by:** the shop's accountant

Someone typed a percent of 150 into the admin screen for a promotion, and
`apply_discount(40.00, 150)` returned `-20.0`. A total should never be
below zero. A negative percent is a typing mistake and should be refused.

## Acceptance criteria

1. `apply_discount(40.00, 150)` returns 0.0 (a percent above 100 counts as 100).
2. `apply_discount(40.00, -5)` raises `ValueError`.
3. `apply_discount(50.00, 10)` still returns 45.0.
4. All the existing tests still pass.
