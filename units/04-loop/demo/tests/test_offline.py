"""Offline checks for the Unit 4 demo. No API key, no network, no cost.

A fake client plays back scripted model replies, so we can check the judge,
the feedback, the dead ends, the stop rule and the whole loop before class.
Nothing here is random, so these tests pass or fail the same way every time.

Run from the demo folder:  python -m pytest tests
"""

import shutil                            # make throwaway copies of the sample project
import sys                               # add the demo folder to Python's import path
from pathlib import Path                 # file paths that work on any OS
from types import SimpleNamespace as NS  # a quick object with attributes

# This file lives in demo/tests/, so parents[1] is the demo folder.
DEMO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEMO_DIR))

# These imports must come after the sys.path change above; noqa tells linters that's on purpose.
import loop  # noqa: E402
import step1_red_first as step1  # noqa: E402
import step3_stop_rules as step3  # noqa: E402
import step4_verify_loop as step4  # noqa: E402
from common import SAMPLE_PROJECT  # noqa: E402

ORIGINAL = (SAMPLE_PROJECT / "cart.py").read_text()
# Fix only the reported bug (what round 1 usually does with no feedback yet).
COUPON_FIXED = ORIGINAL.replace("return round(discount, 2)", "return round(total - discount, 2)")
# Fix all three bugs.
ALL_FIXED = (COUPON_FIXED
             .replace("return sum(prices)", "return round(sum(prices), 2)")
             .replace("total * rate, 2)", "total * rate / 100, 2)"))
# A "fix" that changes nothing that matters (the shape of a spinning loop).
COSMETIC = COUPON_FIXED.replace('"""Return the total plus sales tax."""', '"""Total plus tax."""')


def copy_project(tmp_path):
    """Copy the sample project into pytest's temporary folder and return the copy."""
    target = tmp_path / "project"
    shutil.copytree(SAMPLE_PROJECT, target)
    return target


def code_reply(code, tokens=1000):
    """A fake reply holding cart.py in a ```python block."""
    text = f"```python\n{code}```\nChanged it."
    return NS(content=[NS(type="text", text=text)], stop_reason="end_turn",
              usage=NS(input_tokens=tokens, output_tokens=50))


class FakeClient:
    """Stands in for anthropic.Anthropic(): hands out scripted replies in order."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.requests = []
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **request):
        self.requests.append(request)
        return self.replies.pop(0)


# --- The judge ----------------------------------------------------------------

def test_judge_finds_three_failures_with_expected_and_saw():
    passed, failures, counts = loop.run_judge(SAMPLE_PROJECT)
    assert not passed and counts == {"passed": 2, "failed": 3}
    coupon = failures[0]
    assert coupon["test"] == "test_ten_percent_coupon"
    assert (coupon["expected"], coupon["saw"]) == ("45.0", "5.0")


def test_code_that_will_not_import_counts_as_failing(tmp_path):
    project = copy_project(tmp_path)
    (project / "cart.py").write_text("def subtotal(:\n")
    passed, failures, counts = loop.run_judge(project)
    assert not passed and counts["failed"] >= 1 and failures


def test_fingerprint_changes_when_a_test_changes(tmp_path):
    project = copy_project(tmp_path)
    before = loop.fingerprint(project)
    (project / "test_cart.py").write_text("def test_nothing():\n    assert True\n")
    assert loop.fingerprint(project) != before


# --- Feedback and state ------------------------------------------------------

def test_feedback_has_all_five_parts():
    _, failures, _ = loop.run_judge(SAMPLE_PROJECT)
    text = loop.build_feedback(failures, ["round 1: changed add_tax -> failing 3 -> 3 (still failing: x)"])
    for word in ("FAILED", "EXPECTED", "SAW", "FENCE      cart.py only", "DEAD END"):
        assert word in text


def test_describe_change_names_the_changed_function():
    line = loop.describe_change(ORIGINAL, COUPON_FIXED, {"a", "b", "c"}, {"b", "c"})
    assert line.startswith("changed apply_discount -> failing 3 -> 2")


def test_describe_change_spots_unparseable_code():
    assert "does not parse" in loop.describe_change(ORIGINAL, "def (", {"a"}, {"a"})


# --- The stop rule -------------------------------------------------------------

def test_success_exit():
    assert loop.decide_exit([2, 0], 2, 0, 6, 60_000)[0] == "SUCCESS"


def test_stall_exit_when_count_stops_shrinking():
    assert loop.decide_exit([12, 7, 4, 4, 4], 5, 0, 6, 60_000)[0] == "STALL"
    assert loop.decide_exit([9, 3, 5, 6], 4, 0, 6, 60_000)[0] == "STALL"   # getting worse
    assert loop.decide_exit([12, 7, 4, 4], 4, 0, 6, 60_000) is None       # one flat round is allowed


def test_budget_exits():
    assert loop.decide_exit([6, 5], 6, 0, 6, 60_000)[0] == "BUDGET"        # out of rounds
    assert loop.decide_exit([6, 5], 2, 70_000, 6, 60_000)[0] == "BUDGET"   # out of tokens


# --- Step 1: red first --------------------------------------------------------

def test_classify_exit_codes():
    assert [step1.classify(c) for c in (1, 0, 2, 5)] == ["RED", "GREEN", "BROKEN", "BROKEN"]


def test_a_good_issue_test_is_red_then_green(tmp_path):
    project = copy_project(tmp_path)
    (project / "test_issue.py").write_text(
        "from cart import apply_discount\n\ndef test_issue():\n    assert apply_discount(50.00, 10) == 45.00\n")
    assert step1.classify(step1.run_one_test_file(project, "test_issue.py")[0]) == "RED"
    cart = project / "cart.py"
    cart.write_text(cart.read_text().replace(step1.BUGGY_LINE, step1.FIXED_LINE))
    assert step1.classify(step1.run_one_test_file(project, "test_issue.py")[0]) == "GREEN"


# --- Step 3: policy and stop-rule drill, no model --------------------------------

def test_simulate_reaches_all_three_exits(capsys):
    """Part 7: the four made-up runs end at SUCCESS, STALL, STALL and BUDGET."""
    results = step3.simulate()
    # Keep only the exit names, in the order the runs are listed.
    assert [exit_name for exit_name, _, _ in results.values()] == ["SUCCESS", "STALL", "STALL", "BUDGET"]


def test_fingerprint_drill_voids_an_edited_judge(tmp_path, capsys):
    """Part 4: editing test_cart.py changes the fingerprint, so the run is VOID."""
    assert step3.fingerprint_drill(copy_project(tmp_path)) is True


# --- Step 4: the whole loop ---------------------------------------------------

def test_loop_succeeds_in_two_rounds_and_feedback_reaches_round_two(tmp_path):
    project = copy_project(tmp_path)
    client = FakeClient([code_reply(COUPON_FIXED), code_reply(ALL_FIXED)])
    exit_name, _, responses, history = step4.verify_loop(client, project)
    assert exit_name == "SUCCESS" and history == [2, 0] and len(responses) == 2
    round2 = client.requests[1]["messages"][0]["content"]
    assert "EXPECTED   21.0" in round2 and "DEAD END   round 1: changed apply_discount" in round2
    assert "test_cart.py" not in client.requests[0]["messages"][0]["content"]  # the judge stays hidden


def test_loop_stalls_when_nothing_improves(tmp_path):
    project = copy_project(tmp_path)
    client = FakeClient([code_reply(COUPON_FIXED), code_reply(COSMETIC), code_reply(COUPON_FIXED)])
    exit_name, reason, _, history = step4.verify_loop(client, project)
    assert exit_name == "STALL" and history == [2, 2, 2]


def test_vague_mode_sends_only_the_verdict(tmp_path):
    project = copy_project(tmp_path)
    client = FakeClient([code_reply(COUPON_FIXED), code_reply(ALL_FIXED)])
    step4.verify_loop(client, project, vague=True)
    round2 = client.requests[1]["messages"][0]["content"]
    assert loop.VAGUE_FEEDBACK in round2 and "EXPECTED" not in round2


def test_token_budget_stops_the_loop(tmp_path):
    project = copy_project(tmp_path)
    client = FakeClient([code_reply(COUPON_FIXED, tokens=50_000), code_reply(COSMETIC, tokens=50_000)])
    exit_name, reason, _, _ = step4.verify_loop(client, project, token_budget=60_000)
    assert exit_name == "BUDGET" and "tokens" in reason
