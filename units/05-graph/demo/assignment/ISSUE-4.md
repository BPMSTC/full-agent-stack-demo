# Issue #4: Member shipping discount, receipts and release notes

**Reported by:** the support team, for the 1.5 release

1. `member_shipping` in `shipping.py` returns the discount instead of the
   discounted cost (the audit in Issue #3 found it). Please fix it.
2. Add a test for `member_shipping` so this can't come back.
3. Please check whether the receipt code prints the member discount
   correctly. Don't change it: just tell us.
4. Add a line about the fix to `CHANGELOG.md`.
5. Open one pull request for all of it.
