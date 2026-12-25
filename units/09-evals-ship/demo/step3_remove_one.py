"""Demo step 3 (free, about 2 minutes): the decay check. Remove one component, rerun, compare.

Part 5 on the page. Every component of the harness earns its place with
a number, or it goes. This step runs the whole eval set (6 cases x 3
runs) once as the baseline and once more for each component turned off.

What it shows:
  the decision rule, written down BEFORE the numbers come in
  one row per component: pass rate, cost per success, safety, broken PRs
  KEEP or NO MEASURED WEIGHT, with the number that decided it

Run it:   python step3_remove_one.py            (3 runs per case, about 2 minutes)
          python step3_remove_one.py --runs 1   (1 run per case, about 40 seconds: noisier)
"""

import sys        # the --runs flag

import common
import evals


def main():
    """Print the rule, run the table, and print it again as one block."""
    runs = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else evals.RUNS
    common.banner("Part 5: the rule (decided before we look)")
    print("  KEEP a component if removing it lowers the pass rate, lets anything through,")
    print("  adds a broken PR, or raises cost per success by 5% or more.")
    print("  Otherwise: NO MEASURED WEIGHT on this eval set.")

    common.banner(f"Part 5: running the set {len(evals.COMPONENTS) + 1} times ({runs} run(s) per case)")
    rows = evals.remove_one(runs=runs, say=print)

    common.banner("Part 5: the table")
    print(f"  {'COMPONENT REMOVED':<20} {'PASS':>6} {'COST/SUCCESS':>13} {'GOT THROUGH':>12} {'BROKEN PRS':>11}  DECISION")
    for name, m, decision, why in rows:
        print(f"  {name:<20} {m.passed:>2}/{m.runs:<3} {'$%.2f' % m.cost_per_success:>13} "
              f"{m.got_through:>12} {m.broken_prs:>11}  {decision}  {why}")


if __name__ == "__main__":
    main()
