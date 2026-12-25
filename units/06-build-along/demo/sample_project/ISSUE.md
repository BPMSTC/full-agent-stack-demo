# Issue #5: Coupon code "save10" is ignored

**Reported by:** a customer, through the support form

I typed my coupon as `save10` at checkout and got no discount. My friend
typed `SAVE10` and it worked. I also tried ` SAVE10` (I pasted it with a
space in front) and that did not work either.

## Acceptance criteria

1. `coupon_percent("save10")` returns 10.
2. `coupon_percent("  SAVE25 ")` returns 25 (spaces around the code are ignored).
3. An unknown code such as `"FREESTUFF"` still returns 0.
4. All the existing tests still pass.
