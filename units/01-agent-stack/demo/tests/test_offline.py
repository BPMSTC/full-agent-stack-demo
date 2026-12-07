"""Offline checks for the Unit 1 demo. No API key, no network, no cost.

A fake client plays back scripted model replies, so we can check that the
harness and loop in step3_tiny_agent.py behave correctly before class.

Run from the demo folder:  python -m pytest tests
"""

import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

DEMO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEMO_DIR))

import step3_tiny_agent as agent  # noqa: E402
from common import SAMPLE_PROJECT, fresh_workspace, run_tests  # noqa: E402

FIXED_CART = (SAMPLE_PROJECT / "cart.py").read_text().replace(
    "return round(discount, 2)", "return round(total - discount, 2)"
)


def tool_use(id, name, **tool_input):
    return NS(type="tool_use", id=id, name=name, input=tool_input)


def reply(*blocks, stop_reason="tool_use"):
    return NS(content=list(blocks), stop_reason=stop_reason, usage=NS(input_tokens=100, output_tokens=20))


class FakeClient:
    """Stands in for anthropic.Anthropic(). Returns the scripted replies in order."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.requests = []
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **request):
        # Copy the message list: the loop keeps appending to the same list object.
        self.requests.append({**request, "messages": list(request["messages"])})
        return self.replies.pop(0)


@pytest.fixture
def workspace():
    return fresh_workspace()


def test_sample_project_starts_broken():
    passed, output = run_tests(SAMPLE_PROJECT)
    assert not passed
    assert "2 failed" in output


def test_agent_fixes_bug_with_scripted_replies(workspace):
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
    assert why == "model said done"
    assert len(responses) == 5
    assert run_tests(workspace)[0]  # the real check passes
    assert not run_tests(SAMPLE_PROJECT)[0]  # the original is untouched
    # Each later request carries the whole history (the model has no memory of its own).
    assert len(client.requests[-1]["messages"]) == 9


def test_harness_blocks_paths_outside_workspace(workspace):
    with pytest.raises(ValueError):
        agent.run_tool(workspace, "read_file", {"path": "../common.py"})


def test_harness_blocks_editing_tests(workspace):
    with pytest.raises(ValueError):
        agent.run_tool(workspace, "write_file", {"path": "test_cart.py", "content": "pass"})


def test_refused_tool_is_reported_back_not_crashed(workspace):
    client = FakeClient(
        [
            reply(tool_use("1", "write_file", path="test_cart.py", content="")),
            reply(NS(type="text", text="ok"), stop_reason="end_turn"),
        ]
    )
    agent.run_agent(client, workspace, "issue text")
    result = client.requests[1]["messages"][-1]["content"][0]
    assert result["is_error"] is True


def test_loop_stops_at_max_turns(workspace):
    client = FakeClient([reply(tool_use(str(i), "list_files")) for i in range(3)])
    responses, why = agent.run_agent(client, workspace, "issue text", max_turns=3)
    assert why == "hit max turns"
    assert len(responses) == 3
