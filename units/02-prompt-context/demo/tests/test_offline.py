"""Offline checks for the Unit 2 demo. No API key, no network, no cost.

A fake client plays back scripted model replies and fakes token counts, so
we can check the prompt check, the package builders and the apply-and-test
steps before class. Because nothing here is random, these tests pass or fail
the same way every time.

Run from the demo folder:  python -m pytest tests
"""

import json                              # builds JSON replies for the triage tests
import sys                               # lets us add the demo folder to Python's import path
from pathlib import Path                 # builds file paths that work on any OS
from types import SimpleNamespace as NS  # a quick object with attributes, e.g. NS(type="text")

# This file lives in demo/tests/, so parents[1] is the demo folder.
DEMO_DIR = Path(__file__).resolve().parents[1]
# Put the demo folder first on the import path, so "import step1_prompt" finds it.
sys.path.insert(0, str(DEMO_DIR))

# These imports must come after the sys.path change above; noqa tells linters that's on purpose.
import packages  # noqa: E402
import step1_prompt  # noqa: E402
import step2_context_receipt as step2  # noqa: E402
import step3_three_packages as step3  # noqa: E402
import step4_cache as step4  # noqa: E402
from common import SAMPLE_PROJECT, extract_python, run_tests  # noqa: E402

# A correct cart.py, made by fixing the one buggy line in the original.
FIXED_CART = (SAMPLE_PROJECT / "cart.py").read_text().replace(
    "return round(discount, 2)", "return round(total - discount, 2)"
)


def text_reply(text, input_tokens=100):
    """Make a fake model reply holding one text block, shaped like the SDK's Message."""
    return NS(
        content=[NS(type="text", text=text)],
        stop_reason="end_turn",
        usage=NS(input_tokens=input_tokens, output_tokens=20),
    )


class FakeClient:
    """Stands in for anthropic.Anthropic(): scripted replies and fake token counts."""

    def __init__(self, replies=()):
        self.replies = list(replies)  # replies still to hand out, first one first
        self.requests = []            # every request sent, for the tests to inspect
        # The demo calls client.beta.messages.create(...) and client.messages.count_tokens(...).
        self.beta = NS(messages=NS(create=self._create))
        self.messages = NS(count_tokens=self._count)

    def _create(self, **request):
        """Record the request, then hand back the next scripted reply."""
        self.requests.append(request)
        return self.replies.pop(0)

    def _count(self, **request):
        """Fake token count: about one token per 4 characters of everything sent."""
        # str() of the whole request is a crude but deterministic size measure.
        return NS(input_tokens=len(str(request)) // 4)


# --- Step 1: the prompt check ----------------------------------------------

def test_good_triage_note_passes():
    note = json.dumps({"component": "cart", "severity": "high", "summary": "Coupon charges the discount."})
    assert step1_prompt.check_triage(note) == []


def test_prose_reply_fails():
    # A friendly paragraph is useless to a program that files tickets.
    problems = step1_prompt.check_triage("This looks like a bug in the coupon code. It's pretty serious!")
    assert problems == ["not JSON, so a program cannot read it"]


def test_invented_component_fails():
    note = json.dumps({"component": "payments", "severity": "high", "summary": "Wrong total."})
    assert any("component" in p for p in step1_prompt.check_triage(note))


def test_code_fences_are_tolerated():
    note = '```json\n{"component": "cart", "severity": "high", "summary": "Wrong total."}\n```'
    assert step1_prompt.check_triage(note) == []


def test_triage_sends_prompt_as_system():
    client = FakeClient([text_reply("{}")])
    step1_prompt.triage(client, step1_prompt.CLEAR_PROMPT, "the issue text")
    request = client.requests[0]
    assert request["system"] == step1_prompt.CLEAR_PROMPT        # the prompt is the standing instruction
    assert request["messages"][0]["content"] == "the issue text"  # the bug report is the message


# --- The packages -----------------------------------------------------------

def test_sample_project_starts_broken():
    passed, output = run_tests(SAMPLE_PROJECT)
    assert not passed and "2 failed" in output


def test_message_only_has_no_code():
    content = packages.message_only()["messages"][0]["content"]
    assert "def apply_discount" not in content  # the model has never seen the code


def test_everything_sweeps_in_a_secret_and_redacts_it():
    package, secrets = packages.everything()
    content = package["messages"][0]["content"]
    assert secrets                                    # the scan found the fake password
    assert "not-a-real-password" not in content       # and it was removed before sending
    assert "[REDACTED]" in content
    assert "server.log" in content                    # the noise is in there too


def test_curated_package_is_chosen_and_ordered():
    package = packages.curated()
    content = package["messages"][0]["content"]
    assert "Never edit a file whose name starts with `test_`" in package["system"]  # rules first
    assert "def apply_discount" in content            # the file that matters
    assert "2 failed" in content                      # the real test output
    assert "server.log" not in content and "config.local.ini" not in content  # left out on purpose
    assert not packages.find_secrets(content)         # nothing secret


def test_server_log_is_the_same_every_run():
    assert packages.make_server_log() == packages.make_server_log()


# --- Step 2: the receipt ----------------------------------------------------

def test_package_sizes_are_in_the_expected_order():
    client = FakeClient()
    package_b, _ = packages.everything()
    a = step2.package_tokens(client, packages.message_only())
    b = step2.package_tokens(client, package_b)
    c = step2.package_tokens(client, packages.curated())
    assert a < c < b  # tiny, then curated, then "everything" by far


def test_thirty_tools_cost_more_than_three():
    client = FakeClient()
    c = packages.curated()
    assert step2.package_tokens(client, c, packages.TOOLS_30) > step2.package_tokens(client, c, packages.TOOLS_3)


# --- Step 3: apply the reply and check it -----------------------------------

def test_extract_python_finds_the_block():
    assert extract_python("Here:\n```python\nx = 1\n```\nDone.") == "x = 1\n"
    assert extract_python("no code here") is None


def test_correct_fix_is_judged_fixed():
    client = FakeClient([text_reply(f"```python\n{FIXED_CART}```\nNow it subtracts the discount.")])
    _, verdict = step3.try_package(client, packages.curated())
    assert verdict.startswith("FIXED")


def test_invented_cart_is_judged_not_fixed():
    # What package A tends to produce: a plausible cart.py that doesn't match the tests.
    invented = "def apply_coupon(order, code):\n    return order * 0.9\n"
    client = FakeClient([text_reply(f"```python\n{invented}```\nAdded coupon support.")])
    _, verdict = step3.try_package(client, packages.message_only())
    assert verdict.startswith("NOT FIXED")


def test_reply_without_code_is_not_guessed_at():
    client = FakeClient([text_reply("You should subtract the discount from the total.")])
    _, verdict = step3.try_package(client, packages.curated())
    assert verdict.startswith("NO CODE")


# --- Step 4: caching --------------------------------------------------------

def test_cache_marker_is_on_the_last_stable_block_only():
    blocks = step4.stable_blocks()
    assert "cache_control" in blocks[-1]
    assert all("cache_control" not in b for b in blocks[:-1])
    assert blocks == step4.stable_blocks()  # identical every time, or the cache would miss


def test_cache_read_is_cheaper_than_normal_input():
    normal = NS(input_tokens=2000, output_tokens=0, cache_creation_input_tokens=0, cache_read_input_tokens=0)
    cached = NS(input_tokens=0, output_tokens=0, cache_creation_input_tokens=0, cache_read_input_tokens=2000)
    assert step4.cost(cached) < step4.cost(normal) / 10
