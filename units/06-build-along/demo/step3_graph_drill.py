"""Demo step 3 (free, no model): Stage 4, the graph's routers, stop rules and PR.

The graph's routing is plain code, so we can feed it made-up states and
watch where it sends the work. No model, no cost, same answer every time.

What it shows:
  Stage 4 ROUTER     after_verify() on five made-up states (all three exits)
  Stage 4 STALL      stalled() on four failure-count histories
  Stage 4 ROUTER     after_review() on APPROVE, BLOCKING, and BLOCKING twice
  Stage 4 OPEN_PR    open_pr() run twice: the second run opens nothing
  Stage 3 TRACES     the trace lines those steps wrote

Run it:   python step3_graph_drill.py
"""

import json   # read the trace file back

import common
import issuebot
from standin import CONTRACT


def made_up(**changes):
    """A fresh state with a few keys changed: the input of one router question."""
    return {**issuebot.new_state(), **changes}


def main():
    """Ask the routers about made-up states, then open the PR twice."""
    ws = common.fresh_workspace()

    common.banner(f"Stage 4 ROUTER after_verify()   MAX_FIX = {issuebot.MAX_FIX}")
    cases = {
        "round 1 passed": made_up(attempts=1, fail_counts=[0]),
        "round 1 failed (2 failures)": made_up(attempts=1, fail_counts=[2]),
        "round 2 better (2 -> 1)": made_up(attempts=2, fail_counts=[2, 1]),
        "round 4 failed, budget used": made_up(attempts=4, fail_counts=[4, 3, 2, 1]),
        "stuck: 2, 2, 2": made_up(attempts=3, fail_counts=[2, 2, 2]),
    }
    for name, state in cases.items():
        step, why = issuebot.after_verify(state)
        print(f"{name:30} fail_counts={str(state['fail_counts']):13} -> {step:9} ({why})")

    common.banner("Stage 4 STALL stalled(): no fewer failures two rounds in a row?")
    for counts in ([3, 2, 1], [2, 2], [2, 2, 2], [1, 3, 3]):
        print(f"{str(counts):10} -> {issuebot.stalled(counts)}")

    common.banner(f"Stage 4 ROUTER after_review()   MAX_REVIEW = {issuebot.MAX_REVIEW}")
    for name, state in {
        "APPROVE": made_up(review="APPROVE\n- all items met", review_rounds=1),
        "BLOCKING, first review": made_up(review="BLOCKING\n- item 2 has no test", review_rounds=1),
        "BLOCKING, second review": made_up(review="BLOCKING\n- still no test", review_rounds=2),
        "unclear answer": made_up(review="Looks fine to me overall.", review_rounds=1),
    }.items():
        step, why = issuebot.after_review(state)
        print(f"{name:26} verdict={issuebot.review_verdict(state['review']):8} -> {step:9} ({why})")

    common.banner("Stage 4 OPEN_PR: run it twice, as a crash + resume would")
    # Set the workspace up as if the fix were done, so the PR has real facts in it.
    (ws / "test_issue5.py").write_text("def test_x():\n    assert True\n", encoding="utf-8")
    state = made_up(attempts=2, fail_counts=[1, 0], files=["cart.py", "test_issue5.py"],
                    review="APPROVE\n- all items met")
    for attempt in (1, 2):
        wrote = issuebot.open_pr(state, ws, CONTRACT)
        issuebot.trace(ws, "open_pr", passed=True, wrote=wrote)
        print(f"open_pr() call {attempt}: {'wrote' if wrote else 'PR already open, did nothing'}")
    prs = sorted(p.name for p in (ws / ".issuebot").glob("PR-*.md"))
    print(f"PR files in .issuebot/: {prs}   (one, not two)")

    common.banner("Stage 3 TRACES: .issuebot/traces.jsonl, one JSON line per step")
    for line in (ws / issuebot.TRACE_PATH).read_text(encoding="utf-8").splitlines():
        print(json.dumps(json.loads(line)))
    print("\nNo model calls in this step. Cost: $0.00")


if __name__ == "__main__":
    main()
