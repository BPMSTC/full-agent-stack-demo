"""Step 2: CONTEXT. Print a "receipt" for each package before we pay for it.

A receipt lists what is in a context package and what each part costs in
tokens. This script uses the token counting endpoint, which is free: it
measures a request without sending it to the model. No reply is generated,
so this step costs nothing.

It prints three things:

  1. The total size of packages A, B and C (see packages.py).
  2. A line-by-line receipt for package C, so you can see which part costs what.
  3. What the tool list costs: the same package with 3 tools, then 30.

MODEL WORK vs CODE WORK
  There is no model work in this step at all. Counting is arithmetic, and the
  API does it exactly. Every number here is deterministic: run it twice and
  you get the same receipt twice.

Run:  python step2_context_receipt.py
"""

from common import banner, count_tokens, make_client  # see common.py
import packages  # the three package builders and the tool lists

# The context window of the default model, in tokens (1 million).
# Used only to show each package as a share of the window.
WINDOW = 1_000_000


def part_cost(client, text, baseline):
    """Tokens one piece of text adds, measured as its own message minus an empty one.

    count_tokens needs a whole request, so we count a request that holds only
    this text, then subtract the cost of a request that holds a single dot.
    What is left is (very nearly) the cost of the text itself.
    """
    return count_tokens(client, [{"role": "user", "content": text}]) - baseline


def package_tokens(client, package, tools=None):
    """Total input tokens for one package (system + messages + optional tools)."""
    return count_tokens(client, package["messages"], system=package["system"], tools=tools)


if __name__ == "__main__":
    client = make_client()  # build the client (needs the key, even though counting is free)

    # --- 1. Total size of each package -------------------------------------
    banner("1. How big is each package?")
    package_b, secrets = packages.everything()  # B also reports any secrets it swept in
    for package in [packages.message_only(), package_b, packages.curated()]:
        total = package_tokens(client, package)
        # :>9, right-aligns the number in 9 spaces with thousands separators.
        print(f"{package['label']:<18} {total:>9,} tokens   ({total / WINDOW:.2%} of the window)")
    if secrets:
        # CODE WORK: the scan in packages.everything() found these before anything was sent.
        print(f"\nWARNING: package B swept in {len(secrets)} secret(s), e.g. {secrets[0]!r}.")
        print("It was redacted before counting. A careless harness would have sent it.")

    # --- 2. Receipt for package C, part by part ----------------------------
    banner("2. Receipt for package C (curated)")
    baseline = count_tokens(client, [{"role": "user", "content": "."}])  # the cost of an almost-empty request
    parts = [
        ("System: PROJECT_RULES.md", packages.read("PROJECT_RULES.md")),
        ("Map: file names only", "\n".join(packages.ALL_FILES)),
        ("Retrieved: cart.py", packages.read("cart.py")),
        ("Test output: pytest -q", packages.failing_test_output()),
        ("Task + output rule", f"{packages.TASK}\n\n{packages.OUTPUT_RULE}"),
    ]
    for name, text in parts:
        print(f"  {name:<28} {part_cost(client, text, baseline):>7,} tokens")
    # For comparison: the things package C left out on purpose.
    print("\n  Left out on purpose:")
    print(f"  {'server.log (500 lines)':<28} {part_cost(client, packages.make_server_log(), baseline):>7,} tokens")
    print(f"  {'shipping.py + inventory.py':<28} "
          f"{part_cost(client, packages.read('shipping.py') + packages.read('inventory.py'), baseline):>7,} tokens")

    # --- 3. What the tool list costs ---------------------------------------
    banner("3. Tool definitions are context too")
    plain = package_tokens(client, packages.curated())
    with_3 = package_tokens(client, packages.curated(), tools=packages.TOOLS_3)
    with_30 = package_tokens(client, packages.curated(), tools=packages.TOOLS_30)
    print(f"  Package C, no tools   {plain:>7,} tokens")
    print(f"  Package C, 3 tools    {with_3:>7,} tokens  (+{with_3 - plain:,})")
    print(f"  Package C, 30 tools   {with_30:>7,} tokens  (+{with_30 - plain:,})")
    print("\nThose tool tokens are paid on EVERY call of a loop, and 27 of the 30 tools")
    print("are choices the model has to think past for a job that needs none of them.")
    print("\nThis whole step cost nothing: token counting is free.")
