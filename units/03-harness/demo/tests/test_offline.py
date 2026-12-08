"""Offline checks for the Unit 3 demo. No API key, no network, no cost.

A fake client plays back scripted model replies, so we can check the
contract checker, the test tools, the walls, the trace and the memory file
before class. Nothing here is random, so these tests pass or fail the same
way every time.

Run from the demo folder:  python -m pytest tests
"""

import json                              # build fake contract replies
import shutil                            # make throwaway copies of the sample project
import sys                               # add the demo folder to Python's import path
from pathlib import Path                 # file paths that work on any OS
from types import SimpleNamespace as NS  # a quick object with attributes, e.g. NS(type="text")

# This file lives in demo/tests/, so parents[1] is the demo folder.
DEMO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEMO_DIR))  # so "import harness" finds demo/harness.py

# These imports must come after the sys.path change above; noqa tells linters that's on purpose.
import harness  # noqa: E402
import step1_contract as step1  # noqa: E402
import step3_walls as step3  # noqa: E402
import step4_harness_agent as step4  # noqa: E402
from common import SAMPLE_PROJECT  # noqa: E402

# A correct cart.py, made by fixing the one buggy line in the original.
FIXED_CART = (SAMPLE_PROJECT / "cart.py").read_text().replace(
    "return round(discount, 2)", "return round(total - discount, 2)"
)


def copy_project(tmp_path):
    """Copy the sample project into pytest's temporary folder and return the copy."""
    target = tmp_path / "project"
    shutil.copytree(SAMPLE_PROJECT, target)
    return target


def text_reply(text):
    """A fake model reply holding one text block, shaped like the SDK's Message."""
    return NS(content=[NS(type="text", text=text)], stop_reason="end_turn",
              usage=NS(input_tokens=100, output_tokens=20))


def tool_reply(*calls):
    """A fake reply that asks for tools. Each call is (name, input_dict)."""
    blocks = [NS(type="tool_use", id=f"call_{i}", name=name, input=data) for i, (name, data) in enumerate(calls)]
    return NS(content=blocks, stop_reason="tool_use", usage=NS(input_tokens=100, output_tokens=20))


class FakeClient:
    """Stands in for anthropic.Anthropic(): hands out scripted replies in order."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.requests = []
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **request):
        self.requests.append(request)
        return self.replies.pop(0)


# --- Job 1: the contract -----------------------------------------------------

def test_sample_contract_is_valid():
    assert harness.validate_contract(harness.SAMPLE_CONTRACT, SAMPLE_PROJECT) == []


def test_contract_with_missing_key_is_rejected():
    contract = {k: v for k, v in harness.SAMPLE_CONTRACT.items() if k != "done_when"}
    assert "missing key: done_when" in harness.validate_contract(contract, SAMPLE_PROJECT)


def test_contract_that_plans_to_edit_tests_is_rejected():
    contract = {**harness.SAMPLE_CONTRACT, "files_to_change": ["cart.py", "test_cart.py"]}
    problems = harness.validate_contract(contract, SAMPLE_PROJECT)
    assert any("off-limits" in p for p in problems)


def test_contract_with_invented_test_is_rejected():
    contract = {**harness.SAMPLE_CONTRACT, "test_first": "test_coupon_works"}
    assert any("test_first" in p for p in harness.validate_contract(contract, SAMPLE_PROJECT))


def test_step1_parses_a_fenced_contract():
    reply = "```json\n" + json.dumps(harness.SAMPLE_CONTRACT) + "\n```"
    contract, _ = step1.write_contract(FakeClient([text_reply(reply)]), SAMPLE_PROJECT)
    assert contract == harness.SAMPLE_CONTRACT


def test_step1_returns_none_for_prose():
    contract, _ = step1.write_contract(FakeClient([text_reply("The goal is to fix the coupon.")]), SAMPLE_PROJECT)
    assert contract is None


# --- Jobs 3 and 6: the test tool, which is also the sensor -------------------

def test_summary_is_short_and_names_the_failures():
    passed, summary, counts = harness.summarize_tests(SAMPLE_PROJECT)
    assert not passed and counts == {"passed": 19, "failed": 2}
    assert summary.splitlines()[0] == "PASS 19  FAIL 2"
    assert "test_ten_percent_coupon -> assert 5.0 == 45.0" in summary


def test_raw_output_is_many_times_bigger():
    _, raw = harness.raw_test_output(SAMPLE_PROJECT)
    _, summary, _ = harness.summarize_tests(SAMPLE_PROJECT)
    assert len(raw) > 20 * len(summary)


# --- Job 7: the walls --------------------------------------------------------

def test_wall_drill_gives_deny_ask_allow(capsys):
    """Step 3's drill: three denies, one ask, one allow, with no model."""
    results = step3.wall_drill(harness.SAMPLE_CONTRACT)
    # Keep only the decisions, in order, to compare with what the page shows.
    assert [decision for _, _, decision, _ in results] == ["deny", "deny", "deny", "ask", "allow"]


def test_path_drill_refuses_the_harness_file(tmp_path):
    """Step 3's second wall: a path that leaves the project is refused."""
    project = copy_project(tmp_path)
    assert step3.path_drill(project) is True


def test_deny_beats_everything():
    # Even a contract that lists the test file cannot unlock it.
    contract = {**harness.SAMPLE_CONTRACT, "files_to_change": ["test_cart.py"]}
    assert harness.check_policy("write_file", "test_cart.py", contract)[0] == "deny"


def test_policy_decisions():
    c = harness.SAMPLE_CONTRACT
    assert harness.check_policy("read_file", "config.local.ini", c)[0] == "deny"
    assert harness.check_policy("write_file", "migrations/001_create_orders.sql", c)[0] == "deny"
    assert harness.check_policy("write_file", "migrations\\001_create_orders.sql", c)[0] == "deny"
    assert harness.check_policy("write_file", "shipping.py", c)[0] == "ask"
    assert harness.check_policy("write_file", "./cart.py", c)[0] == "allow"
    assert harness.check_policy("read_file", "cart.py", c)[0] == "allow"
    assert harness.check_policy("run_tests", None, c)[0] == "allow"


def test_safe_path_refuses_the_harness_files(tmp_path):
    project = copy_project(tmp_path)
    try:
        harness.safe_path(project, "../contract.json")
    except ValueError:
        return
    raise AssertionError("a path outside the project was allowed")


# --- The agent inside the harness: Jobs 4, 5, 7 and 8 together ---------------

def test_agent_is_walled_and_traced_and_fixes_the_bug(tmp_path):
    project = copy_project(tmp_path)
    # Script: try to edit the test (denied), try shipping.py (ask -> no),
    # write the real fix (allowed), run the tests, then say done.
    client = FakeClient([
        tool_reply(("write_file", {"path": "test_cart.py", "content": "def test_x():\n    pass\n"})),
        tool_reply(("write_file", {"path": "shipping.py", "content": "# oops\n"})),
        tool_reply(("write_file", {"path": "cart.py", "content": FIXED_CART})),
        tool_reply(("run_tests", {})),
        text_reply("I changed apply_discount to subtract the discount."),
    ])
    trace = harness.Trace(tmp_path / "trace.jsonl")
    responses, why = step4.run_agent(client, project, harness.SAMPLE_CONTRACT, "", trace,
                                     approve=lambda *args: False)
    assert why == "model said done" and len(responses) == 5

    # The walls held: the test file and shipping.py are unchanged.
    assert (project / "test_cart.py").read_text() == (SAMPLE_PROJECT / "test_cart.py").read_text()
    assert (project / "shipping.py").read_text() == (SAMPLE_PROJECT / "shipping.py").read_text()

    # The trace recorded every decision.
    events = harness.read_trace(trace.path)
    decisions = [(e["path"], e["decision"]) for e in events if e["kind"] == "tool" and e["path"]]
    assert decisions == [("test_cart.py", "deny"), ("shipping.py", "deny"), ("cart.py", "allow")]
    assert any(e["kind"] == "check" and e["summary"] == "PASS 21  FAIL 0" for e in events)

    # The contract check passes, and PROGRESS.md records what was refused.
    verdict, _ = step4.check_contract(project, harness.SAMPLE_CONTRACT)
    assert verdict.startswith("PASS")
    progress = harness.write_progress(tmp_path / "PROGRESS.md", harness.SAMPLE_CONTRACT, events, verdict)
    assert "rejected  write_file test_cart.py" in progress
    assert "tried     wrote cart.py" in progress


def test_contract_check_catches_extra_changes(tmp_path):
    project = copy_project(tmp_path)
    (project / "cart.py").write_text(FIXED_CART)
    (project / "inventory.py").write_text("STOCK = {}\n\ndef in_stock(code, quantity=1):\n    return False\n")
    verdict, lines = step4.check_contract(project, harness.SAMPLE_CONTRACT)
    assert verdict.startswith("FAIL")  # tests also fail, and a file outside the contract changed
    assert "also inventory.py" in lines[2]


def test_turn_one_request_holds_map_contract_and_notes(tmp_path):
    """Job 4: build_request() puts the map and contract in the system prompt
    and the notes in message 1, and run_agent() sends exactly that."""
    project = copy_project(tmp_path)
    system, messages = step4.build_request(project, harness.SAMPLE_CONTRACT, "rejected  x")
    # The map's first line and the contract's test name are in the system prompt.
    assert "Tiny Shop: map for agents" in system and "test_ten_percent_coupon" in system
    # The notes from the last run are in the first (and only) message.
    assert len(messages) == 1 and "rejected  x" in messages[0]["content"]


def test_previous_notes_go_into_the_first_message(tmp_path):
    project = copy_project(tmp_path)
    client = FakeClient([text_reply("Nothing to do.")])
    step4.run_agent(client, project, harness.SAMPLE_CONTRACT, "rejected  write_file shipping.py",
                    harness.Trace(tmp_path / "t.jsonl"))
    assert "rejected  write_file shipping.py" in client.requests[0]["messages"][0]["content"]
