"""Demo step 4 (free, no model): Parts 5 and 6, cost per finished task, and the levers.

A month of 22 issues (a toy model: made-up difficulties and model "skill",
real prices) runs under six harness settings. Each setting adds one lever
to the one before it.

What it shows:
  Part 5 COST PER FINISHED TASK   total spend / issues that passed, for each setting
  Part 6 THE MONEY LEVERS         what each lever changed
  one issue up close              where the money goes on the hardest issue

Run it:   python step4_cost_per_task.py
"""

import common
import money


def main():
    """Run the month under each setting, then look at one issue."""
    common.banner("Part 5 COST PER FINISHED TASK = total spend / issues that passed")
    print(f"{'setting':30}{'spend':>9}{'passed':>9}{'$/issue':>9}{'$/finished':>12}")
    previous = None
    reports = []
    for setting in money.LADDER:
        r = money.month_report(setting)
        reports.append(r)
        print(f"{r['setting']:30}{r['spend']:>9.2f}{r['passed']:>6}/{r['issues']:<2}"
              f"{r['per_issue']:>9.2f}{r['per_finished']:>12.2f}")

    common.banner("Part 6 THE MONEY LEVERS: what each one changed")
    for r in reports[1:]:
        if previous:
            change = r["per_finished"] - previous["per_finished"]
            print(f"{r['setting']:30} {'+' if change > 0 else '-'}${abs(change):.2f} per finished task")
        previous = r
    solo, harness = reports[0], reports[1]
    print(f"\nsolo is the cheapest per ISSUE (${solo['per_issue']:.2f}), but "
          f"{solo['issues'] - solo['passed']} of its {solo['issues']} PRs are broken.")
    print(f"An uncapped harness costs ${harness['per_finished']:.2f} per finished task: "
          "more than solo, until the levers go in.")

    common.banner("One issue up close: difficulty 13 (Opus needs 6 rounds)")
    for setting in money.LADDER[1:3]:
        dollars, ok = money.run_issue(13, "normal", setting)
        print(f"{setting.name:30} spent ${dollars:.2f}  {'passed' if ok else 'escalated to a person'}")
    print("\nNo model calls in this step. Cost: $0.00")


if __name__ == "__main__":
    main()
