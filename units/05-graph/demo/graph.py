"""The parts of IssueBot's graph (Unit 5). Every demo script imports this file.

A GRAPH is the route the work follows: which steps exist, which step needs
which other step's output, and who decides what runs next. IssueBot's graph
for Issue #3 has five parts. The page's figures use the same names and
numbers, and each part has a labeled section below.

  Part 1 NODE    one bounded job: named inputs in, one named output out.
                 (scope, fix, audit, docs, join, gate, pr)
  Part 2 EDGE    a real dependency that carries data from one node to the
                 next. Code checks what the edge carries before the next
                 node runs.
  Part 3 STATE   what survives between nodes: the issue, the plan, each
                 node's result, attempts, and which results are frozen.
  Part 4 ROUTER  reads the state and picks the next node or nodes. It logs
                 what it read and what it chose.
  Part 5 GATE    an edge that needs proof or a person's yes before the work
                 moves on. The price of undoing the change sets what it needs.

Two more pieces every fan-out needs:

  JOIN RULE      how branches that ran in parallel come back together
                 (ALL, ANY, QUORUM or SETTLED).
  PAUSE-SAFE     a side effect that runs again after a pause must be safe to
                 run twice (open_pr_if_missing).

MODEL WORK happens in four nodes: scope, fix, audit and docs. They need
judgment over messy input. Everything else in this file is CODE WORK: the
edges, the state, the router, the join, the gate rules and the pull request
have one right answer each.
"""

# --- Imports ----------------------------------------------------------------
import ast                        # read Python source as a tree, to list test function names
import json                       # save and load the state as a JSON file
from dataclasses import dataclass # a short way to write a class that only holds data

from common import call_model, extract_json, extract_python, failing_lines, reply_text, run_tests


# =============================================================================
# Part 1: NODE. One bounded job: named inputs in, one named output out.
# Page: Fig. 5.3.
# =============================================================================

@dataclass(frozen=True)
class Node:
    """One node of the graph. frozen=True means a Node can't be changed after it is made."""
    name: str      # the node's name, used in the state, the router log and the output
    kind: str      # "model" (MODEL WORK: judgment) or "code" (CODE WORK: one right answer)
    job: str       # the one job the node does, in plain words
    reads: tuple   # the names of the values the node reads from the state
    writes: str    # the name of the one value the node writes into the state


# IssueBot's seven nodes for Issue #3. "issue", "files", "tests" and "code"
# are in the state from the start; every other value is written by a node.
NODES = {
    "scope": Node("scope", "model", "turn the issue into a plan", ("issue", "files", "tests"), "plan"),
    "fix":   Node("fix", "model", "change one file until the plan's test passes", ("plan", "code"), "fix_result"),
    "audit": Node("audit", "model", "read a file and report the same mistake; change nothing", ("plan", "code"), "audit_result"),
    "docs":  Node("docs", "model", "write one changelog line", ("plan",), "docs_result"),
    "join":  Node("join", "code", "combine the three branches with the ALL rule", ("fix_result", "audit_result", "docs_result"), "joined"),
    "gate":  Node("gate", "code", "decide what the change needs before it ships", ("plan", "joined"), "approval"),
    "pr":    Node("pr", "code", "write the pull request, once", ("joined", "approval"), "pr"),
}

# The labels the SCOPE node may use to say what a change touches. The GATE
# (Part 5) turns each label into what the change needs before it ships.
LABELS = ("docs", "tests", "pricing", "auth", "data")

# Standing instructions for the four model nodes. Each starts with "NODE: name",
# which also lets the offline tests' fake model tell the nodes apart.
SCOPE_SYSTEM = """NODE: scope
You plan the work for one issue in a small Python project. Answer with one JSON
object and nothing else. Keys:
  "summary":  one sentence that says what is wrong
  "fix":      {"file": the one file to change, "test_first": the name of the
              existing test that fails because of the bug}, or null
  "audits":   a list of files to read and report on without changing them, or []
  "docs":     true if the issue asks for a changelog line, else false
  "labels":   what the change touches, chosen only from: docs, tests, pricing, auth, data"""

FIX_SYSTEM = """NODE: fix
You fix one bug in one Python file. Reply with the complete new file in one
```python block. Change only what the bug needs."""

AUDIT_SYSTEM = """NODE: audit
You read code and report on it. You never change files. Answer with one JSON
object and nothing else. Keys:
  "file":         the file you read
  "same_mistake": true or false
  "function":     the function with the mistake, or ""
  "evidence":     one line copied exactly from the file that shows it, or ""
  "note":         one sentence for the person who reads the pull request"""

DOCS_SYSTEM = """NODE: docs
You write one line for a changelog. Reply with the line only. It starts with
"- " and is at most 100 characters."""


def scope_request(state):
    """Build the exact message the SCOPE node sends. Step 1 prints it."""
    # The model sees the issue, the file names and the test NAMES. It never sees the tests' code.
    files = "\n".join(f"- {name}" for name in state["files"])
    tests = "\n".join(f"- {name}" for name in state["tests"])
    return [{"role": "user", "content":
             f"ISSUE.md:\n{state['issue']}\n\nFiles in the project:\n{files}\n\nTests in test_cart.py:\n{tests}"}]


def run_scope(client, state, project):
    """MODEL WORK: read the issue and write a plan (a JSON object). One model call."""
    response = call_model(client, scope_request(state), system=SCOPE_SYSTEM, max_tokens=800)
    plan = extract_json(reply_text(response))
    # The result says what came back; the EDGE check (Part 2) decides if it may move on.
    return {"output": plan, "response": response}


def run_fix(client, state, project):
    """MODEL WORK: one try at the fix. The ROUTER sends the node back here if the tests fail.

    The node writes the model's file to the one file the plan names (code
    decides where it goes), then runs the tests itself. The model's own word
    that it is fixed is not part of the result.
    """
    fix = state["plan"]["fix"]
    target = project / fix["file"]
    # Feedback from the last try: the FAILED lines code copied from pytest, or a note on the first try.
    feedback = "\n".join(state["fix_feedback"]) or "This is the first try."
    message = (f"The plan: {state['plan']['summary']}\nFile: {fix['file']}\n"
               f"This test must pass: {fix['test_first']}\n\n"
               f"Current {fix['file']}:\n```python\n{target.read_text()}```\n\n"
               f"Feedback from the last try:\n{feedback}")
    response = call_model(client, [{"role": "user", "content": message}], system=FIX_SYSTEM)
    code = extract_python(reply_text(response))
    if code is None:
        # No code block came back, so nothing is written and the try counts as a failure.
        return {"output": {"passed": False, "failing": ["no ```python block in the reply"]}, "response": response}
    target.write_text(code)                       # CODE WORK: write the one file the plan names
    passed, output = run_tests(project)           # CODE WORK: the tests decide, not the model
    return {"output": {"passed": passed, "failing": failing_lines(output)}, "response": response}


def run_audit(client, state, project):
    """MODEL WORK: read each file the plan lists and report. Nothing is written to disk."""
    reports, responses = [], []
    for name in state["plan"]["audits"]:
        message = (f"The question: does this file make the same mistake as this bug?\n"
                   f"The bug: {state['plan']['summary']}\n\n{name}:\n```python\n{(project / name).read_text()}```")
        response = call_model(client, [{"role": "user", "content": message}], system=AUDIT_SYSTEM, max_tokens=600)
        responses.append(response)
        reports.append(extract_json(reply_text(response)))
    # One model call per file, so "response" is a list here; the runner counts every one.
    return {"output": reports, "response": responses}


def run_docs(client, state, project):
    """MODEL WORK: write one changelog line. CODE WORK (in join's edge check): append it."""
    response = call_model(client, [{"role": "user", "content": f"The change: {state['plan']['summary']}"}],
                          system=DOCS_SYSTEM, max_tokens=200)
    return {"output": reply_text(response).strip(), "response": response}


# =============================================================================
# Part 2: EDGE. A real dependency that carries data from one node to the next.
# Page: Fig. 5.4.
# =============================================================================

@dataclass(frozen=True)
class Edge:
    """One edge: `source` writes a value that `target` reads."""
    source: str    # the node that writes the value
    target: str    # the node that reads it
    carries: str   # the name of the value that travels along the edge


def dependencies(nodes=NODES):
    """CODE WORK: list every real edge. A -> B is real when B reads what A writes.

    This is the early-start test in code: if B reads nothing that A writes,
    B could start before A finishes, so there is no edge.
    """
    edges = []
    for a in nodes.values():
        for b in nodes.values():
            # A real edge exists when the value A writes is one of the values B reads.
            if a.writes in b.reads:
                edges.append(Edge(a.name, b.name, a.writes))
    return edges


# The order someone first thought of the steps, one after another. Two of
# these six arrows are habits: nothing breaks if the second node starts first.
HABIT_CHAIN = ["scope", "fix", "audit", "docs", "join", "gate", "pr"]


def edge_test(chain=HABIT_CHAIN, nodes=NODES):
    """CODE WORK: for each arrow A -> B in a chain, ask "what does B read from A?".

    Returns (a, b, carries) for every arrow. carries is None when B reads
    nothing from A: the arrow is a habit, and B could run at the same time as A.
    """
    results = []
    for a, b in zip(chain, chain[1:]):
        # zip(chain, chain[1:]) pairs each node with the one after it: (scope, fix), (fix, audit) ...
        carries = nodes[a].writes if nodes[a].writes in nodes[b].reads else None
        results.append((a, b, carries))
    return results


def waves(nodes=NODES):
    """CODE WORK: group the nodes into waves. Nodes in one wave can run in parallel.

    A node goes into the first wave after every node it depends on. This is a
    topological sort: the same graph always gives the same waves.
    """
    edges = dependencies(nodes)
    placed, result = set(), []
    while len(placed) < len(nodes):
        # A node is ready when every node that feeds it has been placed in an earlier wave.
        ready = [n for n in nodes if n not in placed
                 and all(e.source in placed for e in edges if e.target == n)]
        if not ready:
            raise ValueError("the graph has a cycle of hard dependencies")
        result.append(ready)
        placed.update(ready)
    return result


def check_plan(plan, state):
    """CODE WORK: the edge scope -> fix, audit, docs. Return a list of problems ([] = OK).

    The plan is a typed object, so code can check it before a single token is
    spent on the next nodes. A plan with no test_first, or a file that does not
    exist, stops here.
    """
    if not isinstance(plan, dict):
        return ["the reply held no JSON object"]
    problems = []
    for key in ("summary", "fix", "audits", "docs", "labels"):
        if key not in plan:
            problems.append(f"missing key: {key}")
    if problems:
        return problems
    fix = plan["fix"]
    if fix is not None:
        # The fix must name one existing code file, and a test that exists and is not a test file itself.
        if not isinstance(fix, dict) or "file" not in fix or "test_first" not in fix:
            problems.append("fix needs both file and test_first")
        else:
            if fix["file"] not in state["files"] or fix["file"].startswith("test_"):
                problems.append(f"fix.file is not a code file in the project: {fix['file']}")
            if fix["test_first"] not in state["tests"]:
                problems.append(f"fix.test_first is not a test in test_cart.py: {fix['test_first']}")
    for name in plan["audits"]:
        if name not in state["files"]:
            problems.append(f"audit file not in the project: {name}")
    for label in plan["labels"]:
        if label not in LABELS:
            problems.append(f"unknown label: {label}")
    return problems


def check_audit(reports, project):
    """CODE WORK: the edge audit -> join. Each report's evidence must really be in the file."""
    problems = []
    for report in reports:
        if not isinstance(report, dict) or "same_mistake" not in report:
            problems.append("a report held no JSON object with same_mistake")
            continue
        if report["same_mistake"]:
            # A claim of the same mistake needs a line copied from the file. Code checks the copy.
            path = project / str(report.get("file", ""))
            source = path.read_text() if path.is_file() else ""
            evidence = str(report.get("evidence", "")).strip()
            if not evidence or evidence not in source:
                problems.append(f"the evidence line is not in {report.get('file')}: {evidence!r}")
    return problems


def check_docs(line):
    """CODE WORK: the edge docs -> join. One line, starting with "- ", 120 characters at most."""
    if not isinstance(line, str) or "\n" in line or not line.startswith("- ") or len(line) > 120:
        return [f"not one changelog line: {line[:60]!r}"]
    return []


# =============================================================================
# Part 3: STATE. What survives between nodes. Page: Fig. 5.5.
# =============================================================================

def test_names(project):
    """CODE WORK: list the test functions in test_cart.py, without running them."""
    tree = ast.parse((project / "test_cart.py").read_text())
    # Every top-level "def test_..." is one test.
    return [node.name for node in tree.body if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")]


def new_state(project):
    """Build the starting state. Everything a node reads comes from here."""
    return {
        "issue": (project / "ISSUE.md").read_text(),
        # The project's files, by name. State and pull-request files are left out.
        "files": sorted(p.name for p in project.iterdir() if p.is_file() and p.suffix in (".py", ".md")
                        and p.name not in ("state.json",) and not p.name.startswith("PR-")),
        "tests": test_names(project),
        "plan": None,
        "results": {},            # node name -> {"status": "ok" or "fail", "output": ..., "problems": [...]}
        "attempts": {},           # node name -> how many times it has run
        "frozen": [],             # nodes whose output passed its edge check; never run again
        "fix_feedback": [],       # the FAILED lines from the last fix try (the cycle's feedback)
        "route_log": [],          # Part 4: what the router read and what it chose, every time
        "gate_log": [],           # Part 5: what evidence the gate accepted, and who said yes
        "approval": None,         # "approved", "held", or None before the gate runs
        "pr": None,               # the pull request file, once it exists
    }


def save_state(state, project):
    """Write the state to state.json: a checkpoint the graph can resume from."""
    (project / "state.json").write_text(json.dumps(state, indent=2))


def load_state(project):
    """Read the checkpoint back. Used by step 4's --resume."""
    return json.loads((project / "state.json").read_text())


def freeze(state, node):
    """Mark a node's output as read-only. Once it passed its check, it never runs again."""
    if node not in state["frozen"]:
        state["frozen"].append(node)


# =============================================================================
# Part 4: ROUTER. Reads the state and picks the next node or nodes.
# Page: Fig. 5.6.
# =============================================================================

# How many times each model node may run before the router hands the issue to a person.
MAX_ATTEMPTS = {"scope": 2, "fix": 3, "audit": 2, "docs": 2}


def planned_branches(plan):
    """The branches this plan asks for, in a fixed order."""
    branches = []
    if plan.get("fix"):
        branches.append("fix")
    if plan.get("audits"):
        branches.append("audit")
    if plan.get("docs"):
        branches.append("docs")
    return branches


def route(state):
    """CODE WORK: return (chosen, read, why). chosen is a list of node names,
    or ["stop"] or ["done"]. The same state always gives the same choice.

    The router writes what it read and what it chose into the state's
    route_log, so a routing bug shows up in the log instead of hiding.
    """
    frozen, attempts = state["frozen"], state["attempts"]

    def decide(chosen, read, why):
        # Log every decision, then return it.
        state["route_log"].append({"read": read, "chose": chosen, "why": why})
        return chosen, read, why

    if "scope" not in frozen:
        if attempts.get("scope", 0) >= MAX_ATTEMPTS["scope"]:
            return decide(["stop"], "scope failed its edge check twice", "hand the issue to a person")
        return decide(["scope"], "plan: none", "there is no plan yet")

    branches = planned_branches(state["plan"])
    pending = [b for b in branches if b not in frozen]
    read = f"plan asks for {', '.join(branches)}; frozen: {', '.join(frozen)}"
    for b in pending:
        # A branch that used all its tries stops the graph: more tries would cost money and change nothing.
        if attempts.get(b, 0) >= MAX_ATTEMPTS[b]:
            return decide(["stop"], read, f"{b} failed {attempts[b]} times: hand it to a person")
    if pending == ["fix"] and attempts.get("fix", 0) > 0:
        return decide(["fix"], read + f"; fix try {attempts['fix']} failed", "the tests still fail: run fix again with the FAILED lines: a cycle")
    if pending:
        return decide(pending, read, "none of these reads another's output, so they run in parallel: a fan-out")
    if state["results"].get("join", {}).get("status") == "fail":
        return decide(["stop"], read, "the join rule failed: hand it to a person")
    if "join" not in frozen:
        return decide(["join"], read, "every branch is back: combine them")
    if state["approval"] is None:
        return decide(["gate"], f"joined: ok; labels: {', '.join(state['plan']['labels'])}", "the change needs its gate before it ships")
    if state["approval"] == "held":
        return decide(["stop"], "approval: held", "a person said no at the gate: stop and keep the state")
    if "pr" not in frozen:
        return decide(["pr"], "approval: approved", "the gate passed: write the pull request")
    return decide(["done"], f"pr: {state['pr']}", "every node is frozen")


# =============================================================================
# Part 5: GATE. An edge that needs proof or a person's yes. The price of
# undoing the change sets what it needs. Page: Fig. 5.7.
# =============================================================================

# Three tiers, from cheapest to most expensive to undo.
TIERS = ["ONE-CLICK UNDO", "CLEANUP UNDO", "NO UNDO"]

# What each tier needs before the change ships. Written in code before the run starts.
NEEDS = {
    "ONE-CLICK UNDO": "green checks; it ships by itself",
    "CLEANUP UNDO": "green checks and one person's yes",
    "NO UNDO": "a person signs; no score can pass it",
}

# The model labels the change. Code decides what each label unlocks.
GATE_RULES = {
    "docs": "ONE-CLICK UNDO",
    "tests": "ONE-CLICK UNDO",
    "pricing": "CLEANUP UNDO",
    "auth": "CLEANUP UNDO",
    "data": "NO UNDO",
}

# Code also labels the change from the files it touched, so a missing label
# from the model can't lower the tier. (pattern, label) pairs, checked in order.
PATH_LABELS = [
    ("test_", "tests"),
    ("CHANGELOG", "docs"),
    ("cart.py", "pricing"),
    ("shipping.py", "pricing"),
    ("auth", "auth"),
    ("migrations", "data"),
]


def path_labels(paths):
    """CODE WORK: the labels that the changed files themselves call for."""
    labels = set()
    for path in paths:
        for pattern, label in PATH_LABELS:
            if pattern in path:
                labels.add(label)
                break  # the first matching pattern wins for this file
    return sorted(labels)


def gate_tier(model_labels, paths):
    """CODE WORK: return (tier, labels). The highest tier of any label wins."""
    labels = sorted(set(model_labels) | set(path_labels(paths)))
    # TIERS.index() turns a tier into a number (0, 1, 2), so max() picks the most expensive one.
    tier = max((GATE_RULES[label] for label in labels), key=TIERS.index, default="ONE-CLICK UNDO")
    return tier, labels


def gate(state, project, paths, ask):
    """CODE WORK: decide. `ask` is how the gate gets a person's answer (input() in class).

    Returns "approved" or "held", and logs the evidence it accepted.
    """
    tier, labels = gate_tier(state["plan"]["labels"], paths)
    passed, output = run_tests(project)                        # proof: the tests, run by code
    tests_line = output.splitlines()[-1] if output else "(no output)"
    entry = {"labels": labels, "files": paths, "tier": tier, "needs": NEEDS[tier], "tests": tests_line}
    if not passed:
        decision, who = "held", "code: the tests are not green"
    elif tier == "ONE-CLICK UNDO":
        decision, who = "approved", "code: green checks are enough for this tier"
    else:
        # CLEANUP UNDO and NO UNDO both need a person. No model score can stand in for the yes.
        answer = ask(f"{tier} needs {NEEDS[tier]}. Approve? [y/N] ")
        decision, who = ("approved", "a person said yes") if answer.strip().lower() == "y" else ("held", "a person said no")
    entry.update({"decision": decision, "who": who})
    state["gate_log"].append(entry)
    return decision


# =============================================================================
# JOIN RULES. How branches that ran in parallel come back together.
# Page: Fig. 5.9 and Interactive 5.2.
# =============================================================================

JOIN_RULES = ("ALL", "ANY", "QUORUM", "SETTLED")


def join(statuses, rule="ALL", k=2):
    """CODE WORK: statuses maps branch -> "ok", "fail" or "timeout". Return (passed, reason).

    ALL      every branch must succeed          (tests AND lint AND types)
    ANY      the first good result wins          (try 3 fixes, keep a green one)
    QUORUM   k of the branches must succeed      (3 reviewers, 2 must approve)
    SETTLED  keep every result, good or bad      (research: note the gaps)
    """
    ok = [name for name, status in statuses.items() if status == "ok"]
    gaps = [f"{name} {status}" for name, status in statuses.items() if status != "ok"]
    if rule == "ALL":
        return len(ok) == len(statuses), f"{len(ok)} of {len(statuses)} ok; ALL needs every one"
    if rule == "ANY":
        return len(ok) >= 1, f"{len(ok)} of {len(statuses)} ok; ANY needs one"
    if rule == "QUORUM":
        return len(ok) >= k, f"{len(ok)} of {len(statuses)} ok; QUORUM needs {k}"
    if rule == "SETTLED":
        return True, "kept every result; gaps: " + (", ".join(gaps) or "none")
    raise ValueError(f"unknown join rule: {rule}")


# =============================================================================
# PAUSE-SAFE SIDE EFFECTS. After a pause, the paused node starts again from
# the top, so a side effect before the pause runs twice. Page: Fig. 5.10.
# =============================================================================

def open_pr(project, title, body):
    """Write a new pull-request file every time it is called (a side effect).

    The demo writes PR-1.md, PR-2.md ... into the workspace instead of
    opening a real pull request on GitHub.
    """
    number = len(list(project.glob("PR-*.md"))) + 1
    path = project / f"PR-{number}.md"
    path.write_text(f"# {title}\n\n{body}\n")
    return path.name


def open_pr_if_missing(project, title, body):
    """Write the pull request only if one with this title is not there yet.

    Safe to run twice: the second call finds the first file and returns it.
    """
    for path in sorted(project.glob("PR-*.md")):
        # The first line of each PR file is "# title".
        if path.read_text().splitlines()[0] == f"# {title}":
            return path.name
    return open_pr(project, title, body)


def pause_drill(project, safe):
    """Run a PR node that pauses for approval AFTER its side effect, then resume it.

    On resume, the paused node starts again from the top, so its side effect
    runs a second time. Returns the PR files that exist at the end.
    """
    def pr_node():
        # The side effect comes first ...
        if safe:
            open_pr_if_missing(project, "Fix coupon total", "drill")
        else:
            open_pr(project, "Fix coupon total", "drill")
        # ... then the pause: interrupt("approve?"). A crash or a person's wait happens here.
        return "paused"

    pr_node()   # the first run: side effect, then the pause
    pr_node()   # the resume: the node starts again from the top
    return sorted(p.name for p in project.glob("PR-*.md"))


# =============================================================================
# Helpers the runner and the gate use.
# =============================================================================

def changed_files(original, project):
    """CODE WORK: the files whose text differs from the original project (or are new).

    The graph's own records (state.json, PR files) are not part of the change.
    """
    changed = []
    for path in sorted(project.iterdir()):
        if not path.is_file() or path.name == "state.json" or path.name.startswith("PR-") or path.suffix not in (".py", ".md"):
            continue
        before = original / path.name
        if not before.exists() or before.read_text() != path.read_text():
            changed.append(path.name)
    return changed


def append_changelog(project, line):
    """CODE WORK: put the docs node's line under "## Unreleased" in CHANGELOG.md."""
    path = project / "CHANGELOG.md"
    text = path.read_text()
    # Insert the line right after the "## Unreleased" heading and its blank line.
    path.write_text(text.replace("## Unreleased\n", f"## Unreleased\n\n{line}\n", 1))
