"""Offline checks for the Unit 5 demo. No API key, no network, no cost.

A fake client plays back scripted model replies, one list per node, so we
can check the edges, the router, the join, the gate, the pause drill and the
whole graph before class. Nothing here is random, so these tests pass or
fail the same way every time.

Run from the demo folder:  python -m pytest tests
"""

import json                              # build the fake model's JSON replies
import shutil                            # make throwaway copies of the sample project
import sys                               # add the demo folder to Python's import path
from pathlib import Path                 # file paths that work on any OS
from types import SimpleNamespace as NS  # a quick object with attributes

# This file lives in demo/tests/, so parents[1] is the demo folder.
DEMO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEMO_DIR))

# These imports must come after the sys.path change above; noqa tells linters that's on purpose.
import graph  # noqa: E402
import step1_node_edge as step1  # noqa: E402
import step2_shape_router as step2  # noqa: E402
import step4_issuebot_graph as step4  # noqa: E402
from common import SAMPLE_PROJECT, run_tests  # noqa: E402

ORIGINAL_CART = (SAMPLE_PROJECT / "cart.py").read_text()
# A first try that is still wrong: it takes the percent off as dollars (50 - 10 = 40).
WRONG_FIX = ORIGINAL_CART.replace("return round(discount, 2)", "return round(total - percent_off, 2)")
# The right fix: take the discount off the total.
RIGHT_FIX = ORIGINAL_CART.replace("return round(discount, 2)", "return round(total - discount, 2)")

PLAN = {"summary": "apply_discount returns the discount instead of the new total.",
        "fix": {"file": "cart.py", "test_first": "test_ten_percent_coupon"},
        "audits": ["shipping.py"], "docs": True, "labels": ["pricing", "docs"]}
AUDIT = {"file": "shipping.py", "same_mistake": True, "function": "member_shipping",
         "evidence": "return round(discount, 2)",
         "note": "member_shipping returns the discount, not the discounted cost."}
DOCS_LINE = "- Fixed: a percent-off coupon now takes the discount off the total (Issue #3)."


def text_reply(text, tokens=500):
    """A fake reply that holds one text block."""
    return NS(content=[NS(type="text", text=text)], stop_reason="end_turn",
              usage=NS(input_tokens=tokens, output_tokens=60))


def code_reply(code):
    """A fake reply that holds a file in a ```python block."""
    return text_reply(f"```python\n{code}```\nDone.", tokens=700)


class FakeClient:
    """Stands in for anthropic.Anthropic(). Each node gets its own list of replies.

    The node's name comes from the first line of its system prompt ("NODE: fix"),
    so the replies come out right even when nodes run at the same time.
    """

    def __init__(self, replies):
        self.replies = {node: list(items) for node, items in replies.items()}
        self.calls = []
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **request):
        node = request["system"].splitlines()[0].removeprefix("NODE: ")
        self.calls.append(node)
        return self.replies[node].pop(0)


class NoModel:
    """A client that fails the test if any node calls the model."""

    def __init__(self):
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **request):
        raise AssertionError("the model was called, but every model node was frozen")


def happy_client():
    """Scripted replies for one full run: the fix needs two tries (a cycle)."""
    return FakeClient({
        "scope": [text_reply(json.dumps(PLAN))],
        "fix": [code_reply(WRONG_FIX), code_reply(RIGHT_FIX)],
        "audit": [text_reply(json.dumps(AUDIT))],
        "docs": [text_reply(DOCS_LINE)],
    })


def copy_project(tmp_path):
    """Copy the sample project into pytest's temporary folder and return the copy."""
    target = tmp_path / "project"
    shutil.copytree(SAMPLE_PROJECT, target)
    return target


def quiet(*args):
    """A `say` that prints nothing, so test output stays short."""


# --- The sample project ---------------------------------------------------------

def test_sample_project_starts_with_one_failing_test():
    passed, output = run_tests(SAMPLE_PROJECT)
    assert not passed and "1 failed, 3 passed" in output and "test_ten_percent_coupon" in output


# --- Part 1 NODE and Part 2 EDGE ------------------------------------------------

def test_edge_test_finds_two_habits_and_five_waves():
    habits = [(a, b) for a, b, carries in graph.edge_test() if carries is None]
    assert habits == [("fix", "audit"), ("audit", "docs")]
    assert graph.waves() == [["scope"], ["fix", "audit", "docs"], ["join"], ["gate"], ["pr"]]


def test_check_plan_accepts_a_good_plan_and_rejects_the_broken_ones():
    state = graph.new_state(SAMPLE_PROJECT)
    assert graph.check_plan(PLAN, state) == []
    no_test, bad_file = step1.BROKEN_PLANS.values()
    assert graph.check_plan(no_test, state) == ["fix needs both file and test_first"]
    problems = graph.check_plan(bad_file, state)
    assert any("checkout.py" in p for p in problems) and any("money" in p for p in problems)
    assert graph.check_plan(None, state) == ["the reply held no JSON object"]


def test_check_audit_needs_evidence_that_is_really_in_the_file():
    assert graph.check_audit([AUDIT], SAMPLE_PROJECT) == []
    made_up = dict(AUDIT, evidence="return discount * 2")
    assert graph.check_audit([made_up], SAMPLE_PROJECT) != []


def test_check_docs_wants_one_changelog_line():
    assert graph.check_docs(DOCS_LINE) == []
    assert graph.check_docs("Fixed the coupon.") != []
    assert graph.check_docs("- one\n- two") != []


# --- Part 4 ROUTER ----------------------------------------------------------------

def test_router_choices_on_the_made_up_states():
    chosen = {name: graph.route(state)[0] for name, state in step2.made_up_states().items()}
    assert chosen == {"start": ["scope"], "plan written": ["fix", "audit", "docs"],
                      "fix failed once": ["fix"], "fix failed 3 times": ["stop"],
                      "branches joined": ["gate"]}


def test_router_logs_what_it_read_and_chose():
    state = graph.new_state(SAMPLE_PROJECT)
    graph.route(state)
    assert state["route_log"] == [{"read": "plan: none", "chose": ["scope"], "why": "there is no plan yet"}]


# --- Join rules, Part 5 GATE, pauses -----------------------------------------------

def test_join_rules():
    branches = {"fix": "ok", "audit": "fail", "docs": "timeout"}
    results = {rule: graph.join(branches, rule, k=2)[0] for rule in graph.JOIN_RULES}
    assert results == {"ALL": False, "ANY": True, "QUORUM": False, "SETTLED": True}


def test_gate_tier_uses_the_files_as_well_as_the_model_labels():
    assert graph.gate_tier(["docs"], ["CHANGELOG.md"])[0] == "ONE-CLICK UNDO"
    # The model said "docs", but the change touched cart.py: code raises the tier.
    assert graph.gate_tier(["docs"], ["cart.py"]) == ("CLEANUP UNDO", ["docs", "pricing"])
    assert graph.gate_tier(["data"], ["migrations/0004.py"])[0] == "NO UNDO"


def test_one_click_gate_does_not_ask_and_cleanup_gate_does(tmp_path):
    project = copy_project(tmp_path)
    (project / "cart.py").write_text(RIGHT_FIX)
    state = graph.new_state(project)
    state["plan"] = dict(PLAN, labels=["docs"])

    def must_not_ask(prompt):
        raise AssertionError("a one-click change should not need a person")

    assert graph.gate(state, project, ["CHANGELOG.md"], must_not_ask) == "approved"
    assert graph.gate(state, project, ["cart.py"], lambda prompt: "n") == "held"
    assert state["gate_log"][-1]["tier"] == "CLEANUP UNDO"


def test_pause_drill_makes_two_prs_unless_the_node_is_safe(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    assert graph.pause_drill(tmp_path / "a", safe=False) == ["PR-1.md", "PR-2.md"]
    assert graph.pause_drill(tmp_path / "b", safe=True) == ["PR-1.md"]


# --- The whole graph (step 4) ----------------------------------------------------------

def test_full_run_fans_out_cycles_once_and_opens_one_pr(tmp_path):
    project = copy_project(tmp_path)
    client = happy_client()
    asked = []
    state, responses, ending, why = step4.run_graph(
        client, project, ask=lambda prompt: asked.append(prompt) or "y", say=quiet)

    assert ending == "done"
    assert sorted(client.calls) == ["audit", "docs", "fix", "fix", "scope"]   # 5 model calls
    assert len(responses) == 5
    assert state["attempts"]["fix"] == 2                       # the cycle ran once
    assert run_tests(project)[0]                               # the tests pass
    assert (project / "shipping.py").read_text() == (SAMPLE_PROJECT / "shipping.py").read_text()  # audit changed nothing
    assert DOCS_LINE in (project / "CHANGELOG.md").read_text()
    assert len(asked) == 1 and "CLEANUP UNDO" in asked[0]      # pricing needs one person's yes
    assert sorted(p.name for p in project.glob("PR-*.md")) == ["PR-1.md"]
    assert "member_shipping" in (project / "PR-1.md").read_text()


def test_a_no_at_the_gate_stops_and_resume_calls_no_model(tmp_path):
    project = copy_project(tmp_path)
    state, _, ending, why = step4.run_graph(happy_client(), project, ask=lambda p: "n", say=quiet)
    assert ending == "stop" and state["approval"] == "held"
    assert not list(project.glob("PR-*.md"))

    # Resume: every model node is frozen, so the model must not be called at all.
    state, responses, ending, _ = step4.run_graph(NoModel(), project, ask=lambda p: "y", resume=True, say=quiet)
    assert ending == "done" and responses == []
    assert sorted(p.name for p in project.glob("PR-*.md")) == ["PR-1.md"]

    # Resume again after it is done: still one pull request.
    step4.run_graph(NoModel(), project, ask=lambda p: "y", resume=True, say=quiet)
    assert sorted(p.name for p in project.glob("PR-*.md")) == ["PR-1.md"]


def test_a_plan_that_fails_its_edge_twice_stops_before_any_branch(tmp_path):
    project = copy_project(tmp_path)
    bad = text_reply(json.dumps(step1.BROKEN_PLANS["no test_first"]))
    client = FakeClient({"scope": [bad, bad]})
    state, responses, ending, why = step4.run_graph(client, project, say=quiet)
    assert ending == "stop" and client.calls == ["scope", "scope"]
    assert "fix" not in state["attempts"]


def test_fix_that_never_passes_stops_after_three_tries(tmp_path):
    project = copy_project(tmp_path)
    client = FakeClient({
        "scope": [text_reply(json.dumps(PLAN))],
        "fix": [code_reply(WRONG_FIX)] * 3,
        "audit": [text_reply(json.dumps(AUDIT))],
        "docs": [text_reply(DOCS_LINE)],
    })
    state, _, ending, why = step4.run_graph(client, project, say=quiet)
    # A fourth fix call would pop from an empty list and crash: the router stops first.
    assert ending == "stop" and "fix failed 3 times" in why and client.calls.count("fix") == 3
