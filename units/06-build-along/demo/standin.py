"""A scripted stand-in for the model, so IssueBot runs with no key and no cost.

The offline tests use it, and so can you: every model step takes a
--stand-in flag (for example `python step4_issuebot.py --stand-in`) to
rehearse the demo before class. The lesson page's transcripts for the
model steps come from this stand-in.

It is NOT a model. It follows a fixed script, chosen to show each stage
doing its job:

    plan        writes a correct contract
    implement 1 tries to edit test_cart.py (a wall denies it), writes
                test_issue5.py, fixes cart.py, and also "tidies" README.md,
                which is outside the contract (verify catches that)
    implement 2 puts README.md back
    review      approves, quoting the done_when items

It calls the real hook functions from issuebot.py where a real run
would, so the walls and sensors in the transcript are the real code.
"""

import asyncio                # the hooks are async functions; asyncio.run() calls them
import json                   # write the contract file
from pathlib import Path      # file paths

import issuebot               # the real hooks and paths
from common import AgentRun, SAMPLE_PROJECT

# The contract a good planner writes for Issue #5.
CONTRACT = {
    "goal": "Coupon codes work in any letter case and with spaces around them.",
    "constraints": ["Do not edit test_cart.py; add a new test file instead.",
                    "Only change the files listed here."],
    "files_to_change": ["cart.py"],
    "test_first": "test_issue5.py",
    "done_when": [
        'coupon_percent("save10") returns 10.',
        'coupon_percent("  SAVE25 ") returns 25 (spaces around the code are ignored).',
        'An unknown code such as "FREESTUFF" still returns 0.',
        "All the existing tests still pass.",
    ],
}

# The new test file the implementer writes first.
TEST_FILE = '''"""Tests for Issue #5: coupon codes in any case, with spaces around them."""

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

# The one-line fix in cart.py: clean the code before looking it up.
OLD_LINE = "    return COUPONS.get(code, 0)"
NEW_LINE = "    return COUPONS.get(code.strip().upper(), 0)"

# The reviewer's answer.
REVIEW = """APPROVE
- "coupon_percent("save10") returns 10": met, test_lowercase_code covers it.
- "spaces around the code are ignored": met, test_spaces_around_code covers it.
- "FREESTUFF still returns 0": met, test_unknown_code covers it.
- Every done_when item has a test.
- Callers: only checkout code calls coupon_percent(); a code that was None would now raise, but no caller passes None."""


def _hook(fn, cwd, tool, **tool_input):
    """Call one real hook function the way the SDK would, and return its answer."""
    data = {"hook_event_name": "PreToolUse", "cwd": str(cwd), "tool_name": tool,
            "tool_input": tool_input}
    return asyncio.run(fn(data, None, None))


def _stop(cwd):
    """Call the real Stop hook, as the SDK does when the agent says it is done."""
    asyncio.run(issuebot.require_green({"hook_event_name": "Stop", "cwd": str(cwd),
                                        "stop_hook_active": False}, None, None))


class StandInRunner:
    """Plays the model's part in IssueBot, by role. Call it like common.run_agent."""

    def __init__(self):
        self.implement_rounds = 0   # which implement round we are on
        self.calls = []             # every role it was asked to play, in order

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
            tool("Read ISSUE.md")
            tool("Read CLAUDE.md")
            tool("Read cart.py")
            tool(f"Write {Path(issuebot.CONTRACT_PATH).name}")
            (cwd / issuebot.CONTRACT_PATH).write_text(json.dumps(CONTRACT, indent=2), encoding="utf-8")
            return AgentRun("Wrote the contract.", 5, 9800, 420, 0.06, tools)

        if role == "implementer":
            self.implement_rounds += 1
            if self.implement_rounds == 1:
                tool("Read .issuebot/contract-current.json")
                # A real model sometimes reaches for the old test file first. The wall says no.
                tool("Edit test_cart.py")
                _hook(issuebot.protect_tests, cwd, "Edit", file_path=str(cwd / "test_cart.py"))
                tool("Write test_issue5.py")
                (cwd / "test_issue5.py").write_text(TEST_FILE, encoding="utf-8")
                tool("Bash python -m pytest -q test_issue5.py   (2 failed, as expected: test first)")
                tool("Edit cart.py")
                cart = cwd / "cart.py"
                cart.write_text(cart.read_text(encoding="utf-8").replace(OLD_LINE, NEW_LINE),
                                encoding="utf-8")
                # An "extra" change outside the contract. No hook stops it; verify will.
                tool("Edit README.md")
                readme = cwd / "README.md"
                readme.write_text(readme.read_text(encoding="utf-8")
                                  + "\nCoupon codes are not case sensitive.\n", encoding="utf-8")
                tool("Bash python -m pytest -q   (7 passed)")
                _stop(cwd)
                return AgentRun("Done. All done_when items checked with pytest.", 9, 31000, 1900, 0.21, tools)
            # Round 2: the feedback named README.md, so put it back.
            tool("Read README.md")
            tool("Edit README.md")
            (cwd / "README.md").write_text((SAMPLE_PROJECT / "README.md").read_text(encoding="utf-8"),
                                           encoding="utf-8")
            tool("Bash python -m pytest -q   (7 passed)")
            _stop(cwd)
            return AgentRun("Reverted README.md; only cart.py and the new test changed.", 4, 14000, 600, 0.09, tools)

        if role == "issue-reviewer":
            tool("Read .issuebot/contract-current.json")
            tool("Read test_issue5.py")
            tool("Grep coupon_percent")
            return AgentRun(REVIEW, 4, 12000, 380, 0.07, tools)

        raise AssertionError(f"the stand-in has no script for role {role!r}")
