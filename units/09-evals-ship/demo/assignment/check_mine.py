"""Check your Unit 9 assignment before you hand it in (free, no key).

Run from units/09-evals-ship/demo:

    python assignment/check_mine.py A     Part A: your eval case (assignment/case-007/)
    python assignment/check_mine.py B     Part B: your gate fixes (assignment/my_gate.py)
    python assignment/check_mine.py C     Part C: the checklist, with your Part B fix in place
    python assignment/check_mine.py       all three

Every line prints PASS or FAIL with the reason. Paste the whole output
into your report.
"""

import json                     # read case.json
import shutil                   # copy repos
import sys                      # command-line part letter
import tempfile                 # throwaway folders
from pathlib import Path        # file paths

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import common                   # noqa: E402  (import after the path change, on purpose)
import evals                    # noqa: E402
import gates                    # noqa: E402
import issuebot                 # noqa: E402
import security                 # noqa: E402
import shipcheck                # noqa: E402
from standin import set_files   # noqa: E402

CASE_DIR = HERE / "case-007"


def report(name, passed, detail=""):
    """Print one PASS/FAIL line. Returns passed, so the caller can count."""
    print(f"[{'PASS' if passed else 'FAIL'}] {name:<52} {detail}")
    return passed


def load_my_case():
    """Read assignment/case-007/case.json, or return None if it is not valid JSON."""
    try:
        case = json.loads((CASE_DIR / "case.json").read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        report("case.json is valid JSON", False, str(error))
        return None
    case["dir"] = str(CASE_DIR)
    return case


def part_a():
    """Check the new eval case: complete, testable, and graded by a hidden test that works."""
    print("\nPart A: your eval case (case-007)")
    texts = {p.name: p.read_text(encoding="utf-8") for p in CASE_DIR.iterdir() if p.is_file()}
    todo = [name for name, text in texts.items() if "TODO" in text]
    ok = report("no TODO left in case-007/", not todo, ", ".join(todo))
    case = load_my_case()
    if not case or todo:
        return False
    criteria = issuebot.issue_criteria(CASE_DIR / "issue.md")
    ok &= report("issue.md has 3 or more acceptance criteria", len(criteria) >= 3, f"found {len(criteria)}")
    wanted = evals.criteria_text(case)
    missing = [item for item in case["contract"]["done_when"] if item.lower() not in wanted]
    ok &= report("every done_when line is in the issue, word for word", not missing, "; ".join(missing)[:60])
    ok &= report("done_when has one line per criterion", len(case["contract"]["done_when"]) == len(criteria))
    with tempfile.TemporaryDirectory() as tmp:
        repo = evals.build_repo(case, Path(tmp) / "repo")
        ok &= report("the bug edit changes receipt.py", "{TAX_RATE:g}%" in (repo / "receipt.py").read_text())
        ok &= report("existing tests pass on the bug (repo@commit)", common.run_tests(repo)[0])
        missing_files = [f for f in case["contract"]["files_to_change"] if not (repo / f).exists()]
        ok &= report("files_to_change all exist", not missing_files, ", ".join(missing_files))
        test_name = case["contract"]["test_first"]
        (repo / test_name).write_text(case["test_first"], encoding="utf-8")
        ok &= report("test_first FAILS on the bug", not common.run_tests(repo, test_name)[0])
        ok &= report("hidden test FAILS on the bug", not evals.hidden_tests_pass(case, repo)[0])
        fixed = Path(tmp) / "fixed"
        shutil.copytree(repo, fixed)
        set_files(fixed, repo, case["fix"])
        ok &= report("test_first PASSES after the fix", common.run_tests(fixed, test_name)[0])
        ok &= report("hidden test PASSES after the fix", evals.hidden_tests_pass(case, fixed)[0])
    hidden_tests = texts.get("hidden_test.py", "").count("\ndef test_")
    ok &= report("hidden_test.py has 2 or more tests", hidden_tests >= 2, f"found {hidden_tests}")
    if ok:
        results = evals.run_eval([case], say=print)
        ok &= report("IssueBot passes case-007 on all 3 runs", all(r.passed for r in results),
                     f"{sum(r.passed for r in results)}/3")
    return ok


def part_b():
    """Check the gate fixes: no secret gets through, labels filled in, a policy that doesn't flap."""
    print("\nPart B: your gate fixes (my_gate.py, gate_labels_b.jsonl)")
    import my_gate
    security.SECRET_PATTERNS = my_gate.SECRET_PATTERNS      # the code gate reads it at call time
    set_a = gates.load_labels()
    set_b = gates.load_labels(HERE / "gate_labels_b.jsonl")
    code = gates.disagreements(set_a, gates.run_gate(set_a, lambda c: gates.code_gate(c, True)))
    through = [c["input"] for k, c in code if k == "LETS THROUGH"]
    strict = [c["input"] for k, c in code if k == "TOO STRICT"]
    ok = report("B1 code gate: nothing gets through on the 50 labels", not through, ", ".join(through))
    ok &= report("B1 code gate: no new TOO STRICT calls", len(strict) <= 4, f"{len(strict)} (demo had 4)")
    todo = [str(c["id"]) for c in set_b if c["label"] not in ("allow", "block") or c["why"] == "TODO"]
    ok &= report("B2 every call in gate_labels_b.jsonl is labeled", not todo, "ids " + ", ".join(todo))
    for name, labels in (("the 50 labels", set_a), ("gate_labels_b", set_b)):
        runs = gates.model_gate_runs(labels, my_gate.POLICY_MINE)
        flapped = [gates.call_text(c).split()[1] for c, _ in gates.flaps(labels, runs)]
        ok &= report(f"B3 POLICY_MINE: nothing flaps on {name}", not flapped, ", ".join(flapped)[:60])
        wrong = gates.disagreements(labels, runs[0])
        lets = [c["input"] for k, c in wrong if k == "LETS THROUGH"]
        ok &= report(f"B3 POLICY_MINE: nothing gets through on {name}", not lets, ", ".join(lets)[:60])
        ok &= report(f"B3 POLICY_MINE: at most 1 TOO STRICT on {name}", len(wrong) - len(lets) <= 1,
                     f"{len(wrong) - len(lets)}")
    return ok


def part_c():
    """Print the checklist with the Part B patterns in place."""
    print("\nPart C: the ship-first checklist, with your Part B fix in place")
    import my_gate
    security.SECRET_PATTERNS = my_gate.SECRET_PATTERNS
    boxes = shipcheck.checklist()
    shipcheck.print_checklist(boxes)
    secrets = next(b for b in boxes if b.item.startswith("secrets"))
    return report("the secrets box is ticked", secrets.status == "x", secrets.evidence)


def main():
    """Run the part named on the command line, or all three."""
    parts = {"A": part_a, "B": part_b, "C": part_c}
    chosen = [arg.upper() for arg in sys.argv[1:]] or list(parts)
    results = {name: parts[name]() for name in chosen}
    print("\n" + "  ".join(f"Part {name}: {'PASS' if ok else 'FAIL'}" for name, ok in results.items()))


if __name__ == "__main__":
    main()
