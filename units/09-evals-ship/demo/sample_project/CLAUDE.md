# CLAUDE.md (the map IssueBot reads first)

Shop cart library: Python 3.10+, no web framework, no database.

Run the tests: `python -m pytest -q`. One test file: `python -m pytest -q test_issue11.py`.

Layout:
- cart.py: prices, coupons, discount and tax math. Most issues are fixed here.
- receipt.py: turns cart.py's numbers into printed receipt lines.
- test_cart.py, test_receipt.py: the existing tests. Do not edit them. Add a new test file instead.
- ISSUE.md: the issue. Only the planner reads it; after planning, the contract is your task.
- .issuebot/: IssueBot's own files (contract, state, traces). Not part of the shop.

Definition of done for any issue:
1. A new test file reproduces the bug and fails before the fix.
2. The same test passes after the fix.
3. `python -m pytest -q` passes (all old and new tests).
4. Only files listed in the contract changed.

If the issue does not say clearly what done means (two readings that
disagree, or no way to test it), do not guess: a person decides.
