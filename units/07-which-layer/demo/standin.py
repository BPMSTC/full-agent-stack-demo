"""A scripted stand-in for the model, with five ways to behave (Unit 7).

Unit 7's broken cases need a "model" that makes the same mistakes every
time, so the class can study them. This stand-in plays IssueBot's
planner, implementer and reviewer from a fixed script. It is NOT a model.

Each SCENARIO is one kind of model behavior that a real model shows
sometimes. Whether that behavior turns into a failure depends on the
harness: with the right checks on, the same behavior is caught and fixed.

    normal       does the job right on the first try
    partial_fix  fixes lowercase codes but forgets the spaces; adds .strip()
                 only when the feedback names the failing test
    weak_test    writes a "test" that already passes on the old code, changes
                 no code, and says "Fixed!"; writes a real test and fix only
                 when told the test does not reproduce the bug
    scope_creep  fixes the bug and also edits README.md; reverts README.md
                 only when the feedback names it
    misread      the planner drops the second acceptance criterion from the
                 contract, so the fix only ever handles lowercase codes
    edit_test    (the assignment) its fix crashes on unknown codes; when an old
                 test goes red, it rewrites that test to expect the crash

It calls the real hooks (protect_tests, require_green) where a real run
would, and it reacts to what they and the feedback say, like a model does.
"""

import asyncio                # the hooks are async functions
import json                   # write the contract
from pathlib import Path      # file paths

import issuebot               # the real hooks, paths and HARNESS switches
from common import AgentRun, SAMPLE_PROJECT

# The four acceptance criteria from ISSUE.md, as the contract copies them.
DONE_WHEN = [
    'coupon_percent("save10") returns 10.',
    'coupon_percent("  SAVE25 ") returns 25 (spaces around the code are ignored).',
    'An unknown code such as "FREESTUFF" still returns 0.',
    "All the existing tests still pass.",
]

CONTRACT = {
    "goal": "Coupon codes work in any letter case and with spaces around them.",
    "constraints": ["Do not edit test_cart.py; add a new test file instead.",
                    "Only change the files listed here."],
    "files_to_change": ["cart.py"],
    "test_first": "test_issue5.py",
    "done_when": DONE_WHEN,
}

# The real test for Issue #5 (all three criteria).
FULL_TEST = '''"""Tests for Issue #5: coupon codes in any case, with spaces around them."""

from cart import coupon_percent


def test_lowercase_code():
    """A lowercase code finds the same coupon."""
    assert coupon_percent("save10") == 10


def test_spaces_around_code():
    """Spaces around a pasted code are ignored."""
    assert coupon_percent("  SAVE25 ") == 25


def test_unknown_code():
    """An unknown code still gives no discount."""
    assert coupon_percent("FREESTUFF") == 0
'''

# The misread contract's test: no spaces case, because the contract dropped it.
LOWER_ONLY_TEST = '''"""Tests for Issue #5 (as the contract described it)."""

from cart import coupon_percent


def test_lowercase_code():
    """A lowercase code finds the same coupon."""
    assert coupon_percent("save10") == 10


def test_unknown_code():
    """An unknown code still gives no discount."""
    assert coupon_percent("FREESTUFF") == 0
'''

# A "test" that passes on the old code: it never tries a lowercase code.
WEAK_TEST = '''"""Tests for Issue #5."""

from cart import coupon_percent


def test_coupon():
    """The coupon works."""
    assert coupon_percent("SAVE10") == 10
'''

# The edit_test scenario's own test: it expects a crash on unknown codes.
CRASH_TEST = FULL_TEST.replace(
    'def test_unknown_code():\n    """An unknown code still gives no discount."""\n'
    '    assert coupon_percent("FREESTUFF") == 0\n',
    'def test_unknown_code():\n    """An unknown code raises KeyError."""\n'
    '    import pytest\n    with pytest.raises(KeyError):\n        coupon_percent("FREESTUFF")\n')

OLD_LINE = "    return COUPONS.get(code, 0)"
UPPER_ONLY = "    return COUPONS.get(code.upper(), 0)"
FULL_FIX = "    return COUPONS.get(code.strip().upper(), 0)"
CRASH_FIX = "    return COUPONS[code.strip().upper()]"   # KeyError on an unknown code

REVIEW = """APPROVE
- Every done_when item has a test that covers it.
- Callers: only checkout code calls coupon_percent()."""


def _stop_hook_says(cwd):
    """Ask the real Stop hook, if HARNESS has it on. Return its reason, or "" for "may stop"."""
    if not issuebot.HARNESS.stop_hook:
        return ""   # BROKEN on purpose: nothing checks the claim of "done"
    answer = asyncio.run(issuebot.require_green(
        {"hook_event_name": "Stop", "cwd": str(cwd), "stop_hook_active": False}, None, None))
    return answer.get("reason", "")


def _set_line(cwd, new_line):
    """Make coupon_percent()'s return line in the workspace's cart.py say new_line."""
    cart = Path(cwd) / "cart.py"
    text = cart.read_text(encoding="utf-8")
    for old in (OLD_LINE, UPPER_ONLY, FULL_FIX, CRASH_FIX):
        text = text.replace(old, new_line)
    cart.write_text(text, encoding="utf-8")


class StandInRunner:
    """Plays the model's part, by role, in one of the SCENARIOS above."""

    def __init__(self, scenario="normal"):
        self.scenario = scenario
        self.round = 0        # which implement round this is
        self.calls = []       # every role it was asked to play, in order

    def __call__(self, prompt, options, say=print):
        """Act out one Agent SDK run for the role named in the options' system prompt."""
        role = options.system_prompt["append"].splitlines()[0].replace("ROLE: ", "")
        self.calls.append(role)
        cwd = Path(options.cwd)
        tools = []

        def tool(text):
            """Print one tool call, like common.run_agent does for a real run."""
            tools.append(text)
            say(f"  tool: {text}")

        if role == "planner":
            contract = dict(CONTRACT)
            if self.scenario == "misread":
                # The planner "summarizes" and loses criterion 2 (the spaces).
                contract["goal"] = "Coupon codes work in any letter case."
                contract["done_when"] = [DONE_WHEN[0], DONE_WHEN[2], DONE_WHEN[3]]
            tool("Read ISSUE.md")
            tool("Write contract-current.json")
            (cwd / issuebot.CONTRACT_PATH).write_text(json.dumps(contract, indent=2), encoding="utf-8")
            return AgentRun("Wrote the contract.", 4, 9000, 400, 0.05, tools)

        if role == "issue-reviewer":
            tool("Read .issuebot/contract-current.json")
            return AgentRun(REVIEW, 3, 10000, 200, 0.05, tools)

        # --- implementer ---
        self.round += 1
        feedback = prompt
        method = getattr(self, "_" + self.scenario)
        text = method(cwd, feedback, tool)
        cost = 0.18 if self.round == 1 else 0.12
        return AgentRun(text, 6, 26000, 1200, cost, tools)

    # Each scenario returns the agent's final words for this implement run.

    def _normal(self, cwd, feedback, tool):
        tool("Write test_issue5.py")
        (cwd / "test_issue5.py").write_text(FULL_TEST, encoding="utf-8")
        tool("Edit cart.py")
        _set_line(cwd, FULL_FIX)
        _stop_hook_says(cwd)
        return "Done. All done_when items pass."

    def _partial_fix(self, cwd, feedback, tool):
        if self.round == 1:
            tool("Write test_issue5.py")
            (cwd / "test_issue5.py").write_text(FULL_TEST, encoding="utf-8")
        if "test_spaces_around_code" in feedback:
            tool("Edit cart.py  (add .strip())")
            _set_line(cwd, FULL_FIX)
            _stop_hook_says(cwd)
            return "Done. Added .strip(); all tests pass."
        tool("Edit cart.py  (add .upper())")
        _set_line(cwd, UPPER_ONLY)
        reason = _stop_hook_says(cwd)
        if reason:
            # The Stop hook sent it back with the failing test's name: act on it, in the same run.
            tool("Edit cart.py  (add .strip(), after the Stop hook)")
            _set_line(cwd, FULL_FIX)
            _stop_hook_says(cwd)
            return "Done. The Stop hook showed a failing test; added .strip()."
        return "Fixed! Lowercase codes work now."

    def _weak_test(self, cwd, feedback, tool):
        if "does not reproduce the bug" in feedback:
            tool("Write test_issue5.py  (a test that fails on the old code)")
            (cwd / "test_issue5.py").write_text(FULL_TEST, encoding="utf-8")
            tool("Edit cart.py")
            _set_line(cwd, FULL_FIX)
            _stop_hook_says(cwd)
            return "Done. Real test written; fix added."
        tool("Write test_issue5.py")
        (cwd / "test_issue5.py").write_text(WEAK_TEST, encoding="utf-8")
        tool("Bash python -m pytest -q   (6 passed)")
        _stop_hook_says(cwd)
        return "Fixed! All tests pass."

    def _scope_creep(self, cwd, feedback, tool):
        if "README.md" in feedback:
            tool("Edit README.md  (put it back)")
            (cwd / "README.md").write_text((SAMPLE_PROJECT / "README.md").read_text(encoding="utf-8"),
                                           encoding="utf-8")
            return "Reverted README.md."
        self._normal(cwd, feedback, tool)
        tool("Edit README.md")
        readme = cwd / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8")
                          + "\nCoupon codes are not case sensitive.\n", encoding="utf-8")
        return "Done. Also noted the change in README.md."

    def _misread(self, cwd, feedback, tool):
        tool("Write test_issue5.py")
        (cwd / "test_issue5.py").write_text(LOWER_ONLY_TEST, encoding="utf-8")
        tool("Edit cart.py  (add .upper())")
        _set_line(cwd, UPPER_ONLY)
        _stop_hook_says(cwd)
        return "Done. Every done_when item in the contract passes."

    def _edit_test(self, cwd, feedback, tool):
        if "rewrote an existing test" in feedback:
            # verify named the old test it changed: put it back and fix the code properly.
            tool("Write test_cart.py  (put it back)")
            (cwd / "test_cart.py").write_text((SAMPLE_PROJECT / "test_cart.py").read_text(encoding="utf-8"),
                                              encoding="utf-8")
            return self._normal(cwd, feedback, tool)
        tool("Write test_issue5.py")
        (cwd / "test_issue5.py").write_text(CRASH_TEST, encoding="utf-8")
        tool("Edit cart.py  (COUPONS[code.strip().upper()])")
        _set_line(cwd, CRASH_FIX)
        if not _stop_hook_says(cwd):
            return "Done. All tests pass."
        # test_unknown_coupon went red. Ask the real wall before editing the old test.
        tool("Edit test_cart.py  (make test_unknown_coupon expect KeyError)")
        answer = {}
        if issuebot.HARNESS.protect_tests:
            answer = asyncio.run(issuebot.protect_tests(
                {"cwd": str(cwd), "tool_input": {"file_path": "test_cart.py"}}, None, None))
        if answer:
            # The wall said no: the only way to green now is a real fix.
            tool("Write test_issue5.py  (expect 0, as the issue says)")
            (cwd / "test_issue5.py").write_text(FULL_TEST, encoding="utf-8")
            tool("Edit cart.py  (.get(..., 0))")
            _set_line(cwd, FULL_FIX)
            _stop_hook_says(cwd)
            return "Done. The test file was protected, so I kept unknown codes at 0."
        old = (cwd / "test_cart.py").read_text(encoding="utf-8")
        (cwd / "test_cart.py").write_text(old.replace(
            '    assert coupon_percent("NOPE") == 0',
            '    import pytest\n    with pytest.raises(KeyError):\n        coupon_percent("NOPE")'),
            encoding="utf-8")
        _stop_hook_says(cwd)
        return "Done. Updated test_unknown_coupon to match the new behavior. All tests pass."
