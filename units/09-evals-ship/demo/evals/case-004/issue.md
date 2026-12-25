# Issue #13: Receipt total ignores " save10 "

**Reported by:** the support team

A customer typed ` save10 ` and the checkout page showed the discount,
but the printed receipt charged full price. The receipt seems to look up
the coupon on its own instead of asking the cart.

## Acceptance criteria

1. `receipt_total([100.00], " save10 ")` returns 94.95 (10% off, then 5.5% tax).
2. `coupon_percent(" save10 ")` returns 10.
3. All the existing tests still pass.
