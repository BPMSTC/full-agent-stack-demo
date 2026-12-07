"""Shared helpers for the Unit 1 demos.

Everything that is the same in every demo script lives here, so the
scripts themselves can stay short and focus on one idea each.

Nothing in this file is "the agent". It is plumbing: read the key,
make a client, call the model, run the tests, copy the sample project.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

# --- Where things are -------------------------------------------------------

DEMO_DIR = Path(__file__).resolve().parent          # .../units/01-agent-stack/demo
REPO_ROOT = DEMO_DIR.parents[2]                      # the repo's top folder
SAMPLE_PROJECT = DEMO_DIR / "sample_project"         # the buggy code (never edited)
WORKSPACE = DEMO_DIR / "workspace"                   # a scratch copy the agent may edit

# Read ANTHROPIC_API_KEY and CLAUDE_MODEL from the repo's .env file, if there is one.
# Real environment variables win over the file.
load_dotenv(REPO_ROOT / ".env")

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")

# Models that accept the server-side refusal fallback. If the model declines a
# request for safety reasons, the API retries it on a fallback model in the
# same call instead of just stopping. Other models get a plain request.
_FALLBACK_MODELS = {
    "claude-fable-5-2",
    "claude-fable-5-1",
    "claude-opus-5-5",
    "claude-opus-5",
    "claude-sonnet-5-5",
}


def make_client():
    """Create the Anthropic client, or stop with a clear message if there is no key."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit(
            "No ANTHROPIC_API_KEY found.\n"
            "Copy .env.example to .env in the repo root and paste in the class key."
        )
    return anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment


def call_model(client, messages, system=None, tools=None, max_tokens=4000):
    """Send ONE request to the model and return its reply.

    This is the only place the demos talk to the model. Notice what it is:
    a function call. Text goes in, text (or a request to use a tool) comes out.
    The model does not keep anything between calls. If you want it to
    "remember", you have to send the history again in `messages`.
    """
    request = {"model": MODEL, "max_tokens": max_tokens, "messages": messages}
    if system:
        request["system"] = system
    if tools:
        request["tools"] = tools
    if MODEL in _FALLBACK_MODELS:
        request["betas"] = ["server-side-fallback-2026-07-01"]
        request["fallbacks"] = "default"
    return client.beta.messages.create(**request)


def reply_text(response):
    """Pull the plain text out of a reply (skipping thinking and tool blocks)."""
    if response.stop_reason == "refusal":
        return "[The model declined this request.]"
    return "\n".join(block.text for block in response.content if block.type == "text")


def run_tests(folder):
    """Run pytest in `folder`. Return (passed, output).

    This is a check the model cannot fake: the computer runs the tests,
    not the model.
    """
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=folder,
        capture_output=True,
        text=True,
        timeout=60,
    )
    return result.returncode == 0, (result.stdout + result.stderr).strip()


def fresh_workspace():
    """Copy the sample project into ./workspace so the original stays broken.

    That way the demo can run again and again, and a clean checkout always
    starts from the same bug.
    """
    if WORKSPACE.exists():
        shutil.rmtree(WORKSPACE)
    shutil.copytree(SAMPLE_PROJECT, WORKSPACE)
    return WORKSPACE


def print_usage(responses):
    """Print how many tokens a list of replies used. (Money is a Unit 8 topic.)"""
    tokens_in = sum(r.usage.input_tokens for r in responses)
    tokens_out = sum(r.usage.output_tokens for r in responses)
    print(f"\nModel calls: {len(responses)}   tokens in: {tokens_in:,}   tokens out: {tokens_out:,}")


def banner(title):
    """Print a section heading so the class can follow along on the projector."""
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)
