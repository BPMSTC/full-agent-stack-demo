"""Offline checks for the Unit 1 demo. No API key, no network, no cost.

A fake client plays back scripted model replies, so we can check that the
harness and loop in step3_tiny_agent.py behave correctly before class.
Because the fake replies are always the same, these tests are deterministic:
they pass or fail the same way every time.

Run from the demo folder:  python -m pytest tests
"""

import sys                               # lets us add the demo folder to Python's import path
from pathlib import Path                 # builds file paths that work on any OS
from types import SimpleNamespace as NS  # a quick object with attributes, e.g. NS(type="text")

import pytest  # the test framework; also gives us fixtures and pytest.raises

# This file lives in demo/tests/, so parents[1] is the demo folder.
DEMO_DIR = Path(__file__).resolve().parents[1]
# Put the demo folder first on the import path, so "import step3_tiny_agent" finds it.
sys.path.insert(0, str(DEMO_DIR))

# These imports must come after the sys.path change above; noqa tells linters that's on purpose.
import step3_tiny_agent as agent  # noqa: E402
from common import SAMPLE_PROJECT, fresh_workspace, run_tests  # noqa: E402

# A correct version of cart.py, made by fixing the one buggy line in the original.
# The "agent" in our scripted run will write this, just as a real model would.
FIXED_CART = (SAMPLE_PROJECT / "cart.py").read_text().replace(
    "return round(discount, 2)", "return round(total - discount, 2)"
)


def tool_use(id, name, **tool_input):
    """Make a fake 'the model wants a tool' block, shaped like the SDK's ToolUseBlock."""
    return NS(type="tool_use", id=id, name=name, input=tool_input)


def reply(*blocks, stop_reason="tool_use"):
    """Make a fake model reply, shaped like the SDK's Message object."""
    # usage gives fixed token numbers, so print_usage() has something to add up.
    return NS(content=list(blocks), stop_reason=stop_reason, usage=NS(input_tokens=100, output_tokens=20))


class FakeClient:
    """Stands in for anthropic.Anthropic(). Returns the scripted replies in order."""

    def __init__(self, replies):
        self.replies = list(replies)  # the replies still to hand out, first one first
        self.requests = []            # every request the agent sent, for the tests to inspect
        # The agent calls client.beta.messages.create(...), so build that same path of attributes.
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **request):
        """Record the request, then hand back the next scripted reply."""
        # Copy the message list: the loop keeps appending to the same list object,
        # and we want a snapshot of what was sent at the moment of this call.
        self.requests.append({**request, "messages": list(request["messages"])})
        # pop(0) removes and returns the first remaining reply.
        return self.replies.pop(0)


@pytest.fixture
def workspace():
    """Give each test its own fresh copy of the sample project."""
    return fresh_workspace()


def test_sample_project_starts_broken():
    """The demo only makes sense if the original project has the bug."""
    passed, output = run_tests(SAMPLE_PROJECT)
    assert not passed               # the deterministic check says: not passing
    assert "2 failed" in output     # exactly the two coupon tests fail


def test_agent_fixes_bug_with_scripted_replies(workspace):
    """A full happy-path run: look, read, write the fix, test, finish."""
    client = FakeClient(
        [
            reply(tool_use("1", "list_files")),
            reply(tool_use("2", "read_file", path="cart.py")),
            reply(tool_use("3", "write_file", path="cart.py", content=FIXED_CART)),
            reply(tool_use("4", "run_tests")),
            reply(NS(type="text", text="Fixed apply_discount."), stop_reason="end_turn"),
        ]
    )
    responses, why = agent.run_agent(client, workspace, "issue text")
    assert why == "model said done"            # the loop ended because the "model" finished
    assert len(responses) == 5                 # one reply per turn
    assert run_tests(workspace)[0]             # the real, deterministic check passes
    assert not run_tests(SAMPLE_PROJECT)[0]    # the original is untouched
    # Each later request carries the whole history (the model has no memory of its own):
    # 1 issue + 4 x (assistant reply + tool results) = 9 messages on the last call.
    assert len(client.requests[-1]["messages"]) == 9


def test_harness_blocks_paths_outside_workspace(workspace):
    """The wall: '../' must not let the agent read files outside the workspace."""
    with pytest.raises(ValueError):
        agent.run_tool(workspace, "read_file", {"path": "../common.py"})


def test_harness_blocks_editing_tests(workspace):
    """The wall: the agent may not 'fix' the bug by changing the tests."""
    with pytest.raises(ValueError):
        agent.run_tool(workspace, "write_file", {"path": "test_cart.py", "content": "pass"})


def test_refused_tool_is_reported_back_not_crashed(workspace):
    """A refused tool becomes an error result the model can read, not a crash."""
    client = FakeClient(
        [
            reply(tool_use("1", "write_file", path="test_cart.py", content="")),
            reply(NS(type="text", text="ok"), stop_reason="end_turn"),
        ]
    )
    agent.run_agent(client, workspace, "issue text")
    # The second request's last message holds the tool results from turn 1.
    result = client.requests[1]["messages"][-1]["content"][0]
    assert result["is_error"] is True


def test_loop_stops_at_max_turns(workspace):
    """The stop rule: a model that never finishes is cut off at max_turns."""
    # Three replies that each ask for another tool, so the "model" never says done.
    client = FakeClient([reply(tool_use(str(i), "list_files")) for i in range(3)])
    responses, why = agent.run_agent(client, workspace, "issue text", max_turns=3)
    assert why == "hit max turns"
    assert len(responses) == 3
