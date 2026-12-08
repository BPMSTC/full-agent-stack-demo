"""Step 4 (all five graph parts): IssueBot's graph runs Issue #3 from start to finish.

Run from the demo folder:
    python step4_issuebot_graph.py            the full run; the gate asks you y or n
    python step4_issuebot_graph.py --resume   carry on from workspace/state.json
    python step4_issuebot_graph.py --yes      answer y at the gate (for a rehearsal)

What the class sees, in the order it happens:
  Part 4 ROUTER  after every node: what it read, what it chose, and why.
  Part 1 NODE    scope (model) writes the plan. Then fix, audit and docs
                 (model) run at the same time: a fan-out. fix runs again if
                 the tests still fail: a cycle.
  Part 2 EDGE    every model node's output is checked in code before the
                 next node may read it.
  Part 3 STATE   saved to workspace/state.json after every node. --resume
                 loads it, and the router skips every frozen node.
  JOIN           the three branches come back together under the ALL rule.
  Part 5 GATE    the labels and the changed files set the tier. The coupon
                 fix touches pricing, so a person must say yes.
  PR             open_pr_if_missing() writes workspace/PR-1.md, once.

Page: Fig. 5.2 (the whole graph) and Interactive 5.4 (sample transcripts).
"""

import sys                                         # read the command-line flags
import time                                        # measure how long the fan-out takes
from concurrent.futures import ThreadPoolExecutor  # run several model nodes at the same time

from common import SAMPLE_PROJECT, WORKSPACE, banner, fresh_workspace, make_client, print_usage, run_tests
from graph import (append_changelog, changed_files, check_audit, check_docs, check_plan, freeze, gate,
                   join, load_state, new_state, open_pr_if_missing, planned_branches, route, run_audit,
                   run_docs, run_fix, run_scope, save_state)

# The four MODEL WORK nodes, by name. join, gate and pr are CODE WORK and are handled below.
MODEL_NODES = {"scope": run_scope, "fix": run_fix, "audit": run_audit, "docs": run_docs}


def timed(fn, client, state, project):
    """Run one node and return (result, seconds). Used to show what the fan-out saves."""
    start = time.perf_counter()
    result = fn(client, state, project)
    return result, time.perf_counter() - start


def apply_result(name, result, state, project, say):
    """Part 2 EDGE: check one model node's output in code, then record it in the state.

    A node whose output passes its edge check is frozen (Part 3): it will
    never run again, even after a pause. A node that fails stays open, and
    the router decides what happens next.
    """
    out = result["output"]
    if name == "scope":
        problems = check_plan(out, state)
        if not problems:
            state["plan"] = out
            fix = out["fix"] or {}
            say(f"Part 1 NODE scope (model): fix {fix.get('file')} until {fix.get('test_first')} passes; "
                f"audit {', '.join(out['audits']) or 'nothing'}; docs {'yes' if out['docs'] else 'no'}; "
                f"labels {', '.join(out['labels'])}")
    elif name == "fix":
        problems = [] if out["passed"] else out["failing"]
        state["fix_feedback"] = problems              # the cycle's feedback for the next try
        say(f"Part 1 NODE fix (model), try {state['attempts']['fix']}: "
            + ("the tests pass" if out["passed"] else f"{len(problems)} test(s) still fail"))
    elif name == "audit":
        problems = check_audit(out, project)
        for report in out:
            if isinstance(report, dict):
                finding = (f"same mistake in {report.get('function')}: {report.get('evidence')}"
                           if report.get("same_mistake") else "no same mistake")
                say(f"Part 1 NODE audit (model): {report.get('file')}: {finding}")
    else:  # docs
        problems = check_docs(out)
        if not problems:
            append_changelog(project, out)            # CODE WORK: code writes the file, not the model
        say(f"Part 1 NODE docs (model): {out}")

    status = "fail" if problems else "ok"
    state["results"][name] = {"status": status, "output": out, "problems": problems}
    if status == "ok":
        freeze(state, name)
    if name == "fix":
        for line in problems:
            say(f"    {line}")
        say("Part 2 EDGE fix -> join: " + ("OK" if status == "ok" else "HELD - the tests fail; the router decides what is next"))
    else:
        target = "fix, audit, docs" if name == "scope" else "join"
        say(f"Part 2 EDGE {name} -> {target}: " + ("OK" if status == "ok" else "REJECTED - " + "; ".join(problems)))


def run_code_node(name, state, project, ask, say):
    """Run join, gate or pr. All three are CODE WORK: one right answer each."""
    if name == "join":
        statuses = {b: state["results"][b]["status"] for b in planned_branches(state["plan"])}
        passed, reason = join(statuses, "ALL")
        state["results"]["join"] = {"status": "ok" if passed else "fail", "output": reason, "problems": []}
        if passed:
            freeze(state, "join")
        say(f"JOIN (ALL): {'PASS' if passed else 'FAIL'} - {reason}")
    elif name == "gate":
        paths = changed_files(SAMPLE_PROJECT, project)
        say(f"Part 5 GATE: files changed: {', '.join(paths)}")
        state["approval"] = gate(state, project, paths, ask)
        entry = state["gate_log"][-1]
        say(f"Part 5 GATE: labels {', '.join(entry['labels'])} -> {entry['tier']}: {entry['needs']}")
        say(f"Part 5 GATE: evidence: tests '{entry['tests']}'; decision: {entry['decision'].upper()} ({entry['who']})")
    else:  # pr
        plan, results = state["plan"], state["results"]
        # One line per audit report. The PR carries the finding; nothing in shipping.py was changed.
        audit_lines = []
        for report in results.get("audit", {}).get("output", []):
            if report.get("same_mistake"):
                finding = f"same mistake in {report.get('function')}: `{report.get('evidence')}`"
            else:
                finding = "no same mistake"
            audit_lines.append(f"- {report.get('file')}: {finding}. {report.get('note', '')}")
        audits = "\n".join(audit_lines) or "- none"
        # The gate's last entry is the evidence it accepted and who said yes.
        gate_entry = state["gate_log"][-1]
        body = (f"Closes Issue #3.\n\n## What changed\n\n- {plan['fix']['file']}: {plan['summary']}\n"
                f"- CHANGELOG.md: {results.get('docs', {}).get('output', '(no line)').removeprefix('- ')}\n\n"
                f"## Audit (read only: nothing was changed)\n\n{audits}\n\n"
                f"## Gate\n\n- {gate_entry['tier']}: {gate_entry['needs']}\n"
                f"- Evidence: tests '{gate_entry['tests']}'. Decided by: {gate_entry['who']}.")
        state["pr"] = open_pr_if_missing(project, "Fix coupon total (Issue #3)", body)
        freeze(state, "pr")
        say(f"PR: {state['pr']} (open_pr_if_missing: safe to run twice)")


def run_graph(client, project, ask=input, resume=False, say=print):
    """Run the graph until the router says done or stop.

    Returns (state, responses, ending, why). `ask` is how the gate asks a
    person (input() in class, a stand-in in the offline tests). `say` is how
    the runner prints, so the tests can collect the lines.
    """
    responses = []
    if resume:
        state = load_state(project)
        if state["approval"] == "held":
            state["approval"] = None       # ask the person again; every frozen result is kept
        say(f"Part 3 STATE: loaded state.json; frozen: {', '.join(state['frozen']) or 'nothing'}")
    else:
        state = new_state(project)
        say("Part 3 STATE: new; the issue, the file names and the test names are in it")

    while True:
        chosen, read, why = route(state)
        say(f"\nPart 4 ROUTER read:  {read}")
        say(f"Part 4 ROUTER chose: {', '.join(chosen)}")
        say(f"Part 4 ROUTER why:   {why}")
        if chosen[0] in ("stop", "done"):
            save_state(state, project)
            return state, responses, chosen[0], why

        if chosen[0] in MODEL_NODES:
            for name in chosen:
                state["attempts"][name] = state["attempts"].get(name, 0) + 1
            if len(chosen) > 1:
                # Fan-out: one thread per node, so the model calls run at the same time.
                # Each node reads the state but writes only its own result, which we apply afterward.
                with ThreadPoolExecutor(max_workers=len(chosen)) as pool:
                    futures = {name: pool.submit(timed, MODEL_NODES[name], client, state, project) for name in chosen}
                    start = time.perf_counter()
                    finished = {name: f.result() for name, f in futures.items()}
                    wall = time.perf_counter() - start
                one_by_one = sum(seconds for _, seconds in finished.values())
                say(f"(fan-out: {', '.join(chosen)} ran at the same time: {wall:.1f}s; one after another: about {one_by_one:.1f}s)")
            else:
                finished = {chosen[0]: timed(MODEL_NODES[chosen[0]], client, state, project)}
            for name in chosen:        # apply in a fixed order, so the output reads the same every run
                result = finished[name][0]
                reply = result["response"]
                responses.extend(reply if isinstance(reply, list) else [reply])
                apply_result(name, result, state, project, say)
        else:
            run_code_node(chosen[0], state, project, ask, say)

        save_state(state, project)
        say(f"Part 3 STATE: saved state.json; frozen: {', '.join(state['frozen'])}")


if __name__ == "__main__":
    resume = "--resume" in sys.argv
    if "--yes" in sys.argv:
        ask = lambda prompt: (print(prompt + "y"), "y")[1]   # noqa: E731  answer y and show it
    else:
        ask = input
    if resume and not (WORKSPACE / "state.json").exists():
        sys.exit("Nothing to resume: run python step4_issuebot_graph.py first.")
    client = make_client()
    project = WORKSPACE if resume else fresh_workspace()

    banner("IssueBot's graph for Issue #3" + (" (resumed)" if resume else ""))
    state, responses, ending, why = run_graph(client, project, ask=ask, resume=resume)

    banner("VERDICT, from code")
    passed, output = run_tests(project)
    tests_line = output.splitlines()[-1] if output else "(no output)"
    if ending == "done":
        print(f"VERDICT: PR READY - {state['pr']} (tests: {tests_line})")
    else:
        print(f"VERDICT: STOPPED - {why} (tests: {tests_line})")
        print("The state is saved. Run with --resume to carry on; frozen nodes will not run again.")
    print("See the change:  git diff --no-index sample_project/cart.py workspace/cart.py")
    print_usage(responses)
