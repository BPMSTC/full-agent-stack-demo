"""Step 3 (graph part 5, GATE, plus join rules and pauses): three drills with
no model, so it is free.

Run from the demo folder:   python step3_join_gate.py

What the class sees:
  JOIN RULES     the same three branch results under ALL, ANY, QUORUM and
                 SETTLED. The rule decides, not the branches.
  Part 5 GATE    four changes go through gate_tier(). The model's labels and
                 the files each change touches set the tier; the tier says
                 what the change needs before it ships.
  PAUSE-SAFE     a PR node that pauses after its side effect is resumed.
                 open_pr() makes two pull requests; open_pr_if_missing()
                 makes one.

Page: Fig. 5.7 (gate), Fig. 5.9 (join rules), Fig. 5.10 (pauses).
"""

import tempfile          # a throwaway folder for the pause drill
from pathlib import Path  # file paths that work on any OS

from common import banner
from graph import JOIN_RULES, NEEDS, gate_tier, join, pause_drill

# Three branches came back: one passed, one failed, one ran out of time.
BRANCHES = {"fix": "ok", "audit": "fail", "docs": "timeout"}

# Four changes: (what the model labeled it, the files it touched).
CHANGES = {
    "a changelog line only": (["docs"], ["CHANGELOG.md"]),
    "the coupon fix": (["pricing", "docs"], ["CHANGELOG.md", "cart.py"]),
    "a fix the model labeled docs": (["docs"], ["cart.py"]),
    "a data migration": (["data"], ["migrations/0004_prices.py"]),
}

if __name__ == "__main__":
    banner("JOIN RULES: the same three branches, four rules")
    print("  branches: " + ", ".join(f"{name} {status}" for name, status in BRANCHES.items()))
    for rule in JOIN_RULES:
        passed, reason = join(BRANCHES, rule, k=2)
        print(f"  {rule:<8} {'PASS' if passed else 'FAIL':<5} {reason}")

    banner("Part 5 GATE: the price of undo sets what a change needs")
    for name, (labels, paths) in CHANGES.items():
        tier, used = gate_tier(labels, paths)
        print(f"{name}")
        print(f"  model labels: {', '.join(labels)}   files: {', '.join(paths)}")
        print(f"  labels used:  {', '.join(used)}   -> {tier}: {NEEDS[tier]}")

    banner("PAUSE-SAFE: a PR node pauses after its side effect, then resumes")
    for safe in (False, True):
        # TemporaryDirectory() makes an empty folder and deletes it at the end of the block.
        with tempfile.TemporaryDirectory() as folder:
            made = pause_drill(Path(folder), safe=safe)
        name = "open_pr_if_missing()" if safe else "open_pr()"
        print(f"  {name:<22} then pause, then resume -> {len(made)} pull request(s): {', '.join(made)}")

    print("\nNo model was called. Step 4 uses join(..., 'ALL'), gate() and open_pr_if_missing().")
