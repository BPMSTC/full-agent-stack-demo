"""Demo step 3 (free, no model): Part 4 FIX and Part 5 REPLAY.

A fix turns one check back on. A replay runs the same case again with the
fix in place and compares the symptoms before and after.

What it shows:
  Part 4 FIX     the one check that each fix adds (FIXES)
  Part 5 REPLAY  case A: fixing only the outer-first symptom clears all three
                 case F: one fix at a time, outer layer first, until nothing is left

Run it:   python step3_fix_replay.py
"""

import common
import layers


def show(name, fixes):
    """Replay case `name` with `fixes`, and print the before/after comparison."""
    result = layers.replay(name, fixes)
    print(f"\nCase {name} with fixes {fixes or '(none)'}")
    for fix in fixes:
        print(f"  Part 4 FIX   {fix}: {layers.FIXES[fix]['check']}")
    print(f"  before: {[s.name for s in result['before']]}  outcome={result['outcome_before']}  "
          f"${result['usd_before']:.2f}")
    print(f"  after:  {[s.name for s in result['after']]}  outcome={result['outcome_after']}  "
          f"${result['usd_after']:.2f}")
    print(f"  Part 5 REPLAY  gone={result['gone']}  still there={result['still']}  new={result['new']}")
    return result


def main():
    """Fix case A with one change, then fix case F one layer at a time."""
    common.banner("Part 5 REPLAY, case A: fix only the first symptom from triage")
    _, _, found = layers.run_case("A", say=lambda *a: None)
    first = layers.triage(found)[0].name
    print(f"Triage says fix first: {first}")
    show("A", [first])

    common.banner("Part 5 REPLAY, case F: one fix at a time, outer layer first")
    fixes = []
    while True:
        _, _, found = layers.run_case("F", fixes, say=lambda *a: None)
        if not found:
            print(f"\nCase F with {fixes}: no symptoms left. Each fix is now a test (tests/test_offline.py).")
            break
        fixes.append(layers.triage(found)[0].name)
        show("F", list(fixes))
    print("\nNo model calls in this step. Cost: $0.00")


if __name__ == "__main__":
    main()
