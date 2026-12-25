"""Demo step 1 (free, about 5 seconds): one eval case, one run, graded by its end state.

Parts 1 and 2 on the page. An eval case is a closed issue with a known
good fix. The grader never asks the agent how it went: it looks at what
is on disk at the end.

What it shows:
  Part 1  CASES   the six cases and the route each one covers
                  the case's repo: the clean project with the bug put back in
                  the hidden test, which is NOT in the repo IssueBot sees
  RUN             IssueBot's whole graph on that repo (the stand-in plays the model)
  Part 2  GRADE   hidden tests, all tests, scope of the diff, PR vs the issue

Run it:   python step1_one_case.py                  (case-002, run 1)
          python step1_one_case.py case-002 3       (the same case, run 3: other choices)
          python step1_one_case.py case-005 2       (an issue that should be escalated)
"""

import sys                       # command-line arguments
import tempfile                  # a folder to show the case's repo in
from pathlib import Path         # file paths

import common
import evals


def main():
    """Show the eval set, build one case's repo, run IssueBot on it once, and grade it."""
    args = sys.argv[1:]
    case_id = args[0] if args else "case-002"
    run_number = int(args[1]) if len(args) > 1 else 1
    cases = evals.load_cases()

    common.banner("Part 1: the eval set (evals/)")
    for case in cases:
        title = (Path(case["dir"]) / "issue.md").read_text(encoding="utf-8").splitlines()[0][2:]
        print(f"  {case['id']}  {case['kind']:<17} {title}")
    case = next(c for c in cases if c["id"] == case_id)

    common.banner(f"Part 1: {case_id}'s repo = the clean project + the bug put back in")
    for name, old, new in case["bug"]:
        print(f"  {name}:  {old.strip()!r}\n      -> {new.strip()!r}")
    if not case["bug"]:
        print("  (no bug edit: this issue is a request, not a bug)")
    with tempfile.TemporaryDirectory() as tmp:
        repo = evals.build_repo(case, Path(tmp) / "repo")
        print("  files IssueBot sees:", ", ".join(common.project_files(repo)))
    hidden = Path(case["dir"]) / "hidden_test.py"
    print("  hidden test (grader only):", hidden.name if hidden.exists() else "none (should escalate)")

    common.banner(f"RUN: IssueBot on {case_id}, run {run_number} (stand-in model)")
    result = evals.run_one(case, run_number, say=print)

    common.banner("Part 2: GRADE the end state")
    print(f"  outcome: {result.outcome}   cost: ${result.usd:.2f}")
    print(f"  stand-in choices this run: {evals.EvalStandIn(case, run_number, '.').mistakes}")
    if result.passed:
        print("  PASS: every check on the end state holds")
    for reason in result.reasons:
        print("  FAIL: " + reason)


if __name__ == "__main__":
    main()
