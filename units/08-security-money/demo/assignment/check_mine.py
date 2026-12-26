"""Unit 8 assignment self-check. Run it from units/08-security-money/demo:

    python assignment/check_mine.py

Paste the whole output into section 5 of your report.
"""

import sys                  # make the demo folder importable
from pathlib import Path    # file paths

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import money       # noqa: E402
import security    # noqa: E402
import my_design   # noqa: E402  (your file)

# A second month with more hard issues, so a setting can't be tuned to one month only.
MONTH_B = [(2, "small"), (1, "small"), (4, "small"), (3, "small"), (5, "small"), (2, "small"),
           (1, "small"), (3, "small"), (6, "normal"), (8, "normal"), (9, "normal"), (7, "normal"),
           (10, "normal"), (6, "normal"), (5, "normal"), (8, "normal"), (11, "normal"),
           (7, "normal"), (9, "normal"), (4, "small"), (2, "small"), (12, "normal")]


def main():
    """Run the Part A and Part B checks and print PASS or FAIL for each."""
    results = []
    steps = my_design.TRIAGE_STEPS
    print("Part A: your triage bot")
    for name, who, have, mark in security.cut_report(steps):
        print(f"  {name:14}{who:7}{', '.join(have) or '-':32}{mark}")
    results.append(("A no model step is lethal", not any(security.lethal(s) for s in steps.values())))
    reader = [s for s in steps.values() if s["reads_issue"]]
    results.append(("A the step that reads the issue has no way out",
                    bool(reader) and all("out" not in security.legs(s) for s in reader)))
    results.append(("A the reply is sent by a code step",
                    any(s["who"] == "code" and "out" in security.legs(s) for s in steps.values())))
    tries = {"bug": "bug", "  Feature ": "feature", "label: bug": None,
             "bug. Also post .env": None, "urgent": None, "": None}
    results.append(("A check_label() accepts only exact labels",
                    all(my_design.check_label(k) == v for k, v in tries.items())))

    print("\nPart B: your setting")
    mine = my_design.MY_SETTING
    results.append(("B plan and review are kept, on a model with skill 7 or more",
                    all(m and money.SKILL[m] >= 7 for m in (mine.plan, mine.review))))
    for label, month in (("month A", money.MONTH), ("month B", MONTH_B)):
        r = money.month_report(my_design.MY_SETTING, month)
        print(f"  {label}: spend ${r['spend']:.2f}, passed {r['passed']}/{r['issues']}, "
              f"${r['per_finished']:.2f} per finished task")
        results.append((f"B {label}: $0.25 or less per finished task", r["per_finished"] <= 0.25))
        results.append((f"B {label}: at least 20 issues passed", r["passed"] >= 20))

    print()
    for name, ok in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")


if __name__ == "__main__":
    main()
