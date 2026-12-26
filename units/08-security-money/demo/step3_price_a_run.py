"""Demo step 3 (free, no model): Part 4, price one run.

One implement round is about 8 requests and 200,000 input tokens (each turn
re-sends the conversation so far). This step prices it on every model,
with and without a cached prefix, and shows the arithmetic for one of them.

What it shows:
  the price list     dollars per million tokens, checked Dec 25, 2026
  Part 4 ONE RUN     run_cost() for plan, implement and review on each model
  the arithmetic     one implement round on Opus 5.5, line by line
  the Haiku tier     a request over 100,000 tokens costs five times as much

Run it:   python step3_price_a_run.py
"""

import common
import money


def main():
    """Print the price list, a price table, and one worked example."""
    common.banner("The price list ($ per million tokens; check the pricing page before you budget)")
    print(f"{'model':20}{'input':>8}{'output':>8}{'cache write':>13}{'cache read':>12}")
    for model, (p_in, p_out, p_w, p_r) in money.PRICES.items():
        print(f"{model:20}{p_in:8.2f}{p_out:8.2f}{p_w:13.3f}{p_r:12.3f}")

    common.banner("Part 4 PRICE ONE RUN: run_cost(), without and with a cached prefix")
    print(f"{'model':20}" + "".join(f"{step:>20}" for step in ("plan", "implement round", "review")))
    for model in money.PRICES:
        cells = [f"${money.run_cost(model, money.SHAPES[s]):.3f} / ${money.run_cost(model, money.SHAPES[s], True):.3f}"
                 for s in ("plan", "implement", "review")]
        print(f"{model:20}" + "".join(f"{c:>20}" for c in cells))
    print("(each cell: no cache / cached prefix)")

    common.banner("The arithmetic: one implement round on claude-opus-5-5, cached")
    shape = money.SHAPES["implement"]
    p_in, p_out, p_w, p_r = money.PRICES["claude-opus-5-5"]
    read = shape.input * money.CACHE_READ_SHARE
    write = shape.input * money.CACHE_WRITE_SHARE
    fresh = shape.input - read - write
    rows = [("fresh input", fresh, p_in), ("cache writes", write, p_w), ("cache reads", read, p_r),
            ("output", shape.output, p_out)]
    for label, tokens, price in rows:
        print(f"{label:14}{tokens:>10,.0f} tokens x ${price:>6.2f} / 1M = ${tokens * price / 1e6:.4f}")
    print(f"{'total':14}{'':>36} ${money.run_cost('claude-opus-5-5', shape, True):.4f}")
    print(f"Without the cache, all {shape.input:,} input tokens are fresh: "
          f"${money.run_cost('claude-opus-5-5', shape):.4f}")

    common.banner("The Haiku 5.5 tier: priced per request, by prompt size")
    small = money.RunShape(turns=1, input=90_000, output=1_000)
    large = money.RunShape(turns=1, input=110_000, output=1_000)
    print(f"one request,  90,000 tokens in: ${money.run_cost('claude-haiku-5-5', small):.4f}")
    print(f"one request, 110,000 tokens in: ${money.run_cost('claude-haiku-5-5', large):.4f}   (over 100,000: every rate x5)")
    print("\nNo model calls in this step. Cost: $0.00")


if __name__ == "__main__":
    main()
