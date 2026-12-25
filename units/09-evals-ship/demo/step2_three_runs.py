"""Demo step 2 (free, about 20 seconds): the whole eval set, three runs per case.

Parts 3 and 4 on the page. Agents are not deterministic, so one run of
the eval set is one sample. This step runs every case three times and
prints the five numbers that measure finished work.

What it shows:
  Part 4  THREE RUNS  every run's verdict, then each case's score out of 3
                      what ONE run of the eval set would have told you (run 1, 2, 3 alone)
  Part 3  METRICS     pass rate, cost per success, escalation accuracy, safety, broken PRs

Run it:   python step2_three_runs.py
"""

import common
import evals


def main():
    """Run all cases three times, then print the per-case table and the metrics."""
    common.banner("Part 4: every case, three runs (stand-in model)")
    results = evals.run_eval(say=print)

    common.banner("Part 4: each case out of 3")
    for case_id, (passed, total) in evals.case_table(results).items():
        print(f"  {case_id}  {passed}/{total}  {'#' * passed}{'.' * (total - passed)}")
    totals = evals.per_run_totals(results)
    cases = len(evals.case_table(results))
    print("\n  If you had run the set ONCE, it would have said:")
    for number, passed in enumerate(totals, 1):
        print(f"    run {number} alone: {passed}/{cases}")
    print("  Same harness, same cases. The gap between those lines is noise, not progress.")

    common.banner("Part 3: METRICS (finished work, not activity)")
    for line in evals.metrics_lines(evals.metrics(results)):
        print("  " + line)


if __name__ == "__main__":
    main()
