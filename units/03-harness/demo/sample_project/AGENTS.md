# Tiny Shop: map for agents

1. What this is: a small online shop in plain Python (no extra packages).
2. How to test: `python -m pytest -q` from this folder.
3. Where things live: `cart.py` (prices, coupons), `shipping.py`, `inventory.py`, tests in `test_*.py`.
4. Not obvious from the code: money is a float in dollars, rounded to cents with `round(x, 2)`.
5. Off limits: `migrations/` (schema changes need a human) and `config.local.ini` (local secrets).
