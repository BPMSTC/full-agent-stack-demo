"""Shared helpers for the Unit 5 demos (the graph).

Everything that is the same in every demo script lives here, so the
scripts themselves can stay short and focus on one idea each.

Nothing in this file is "the agent". It is plumbing: read the key,
make a client, call the model, run the tests, copy the sample project.
The graph's own parts (node, edge, state, router, gate) are in graph.py.

Notice that almost everything in this file is DETERMINISTIC code: the same
input gives the same output every time. Only call_model() talks to the
model, and the model is the one part that can answer differently each time.
"""

# --- Imports ----------------------------------------------------------------
import os              # read environment variables such as ANTHROPIC_API_KEY
import shutil          # copy and delete whole folders (for the workspace copy)
import subprocess      # start another program (pytest) and capture what it prints
import sys             # find the current Python interpreter, and exit with a message
from pathlib import Path  # build file paths that work on Windows, macOS and Linux

import anthropic                 # the official Anthropic Python SDK
from dotenv import load_dotenv   # reads KEY=value lines from a .env file into the environment

# --- Where things are -------------------------------------------------------

# __file__ is this file's own path. resolve() turns it into a full, absolute path,
# and .parent is the folder that holds it: .../units/05-graph/demo
DEMO_DIR = Path(__file__).resolve().parent

# parents[2] walks up three folders (demo -> 05-graph -> units -> repo root).
REPO_ROOT = DEMO_DIR.parents[2]

# The buggy project the agent works on. The demos never edit this folder.
SAMPLE_PROJECT = DEMO_DIR / "sample_project"

# A scratch copy of the sample project that the agent IS allowed to edit.
# It is listed in .gitignore, so it never ends up in a commit.
WORKSPACE = DEMO_DIR / "workspace"

# Read ANTHROPIC_API_KEY and CLAUDE_MODEL from the repo's .env file, if there is one.
# load_dotenv() does not overwrite a variable that is already set, so a real
# environment variable always wins over the file.
load_dotenv(REPO_ROOT / ".env")

# Which Claude model to call. os.environ.get() returns the second argument
# when CLAUDE_MODEL is not set, so the demos still run with no .env entry.
MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")

# Models that accept the server-side refusal fallback. If the model declines a
# request for safety reasons, the API retries it on a fallback model in the
# same call instead of just stopping. Other models get a plain request.
# A set is used because we only ever ask "is this model in here?".
_FALLBACK_MODELS = {
    "claude-fable-5-2",
    "claude-fable-5-1",
    "claude-opus-5-5",
    "claude-opus-5",
    "claude-sonnet-5-5",
}


def make_client():
    """Create the Anthropic client, or stop with a clear message if there is no key."""
    # Check for the key ourselves first, so a student sees a plain-English message
    # instead of a long stack trace from deep inside the SDK.
    if not os.environ.get("ANTHROPIC_API_KEY"):
        # sys.exit() with a string prints the string and ends the program.
        sys.exit(
            "No ANTHROPIC_API_KEY found.\n"
            "Copy .env.example to .env in the repo root and paste in the class key."
        )
    # With no arguments, the client reads ANTHROPIC_API_KEY from the environment.
    # We never type the key into code, so it can never be committed by accident.
    return anthropic.Anthropic()


def call_model(client, messages, system=None, tools=None, max_tokens=4000):
    """Send ONE request to the model and return its reply.

    This is the only place the demos talk to the model. Notice what it is:
    a function call. Text goes in, text (or a request to use a tool) comes out.
    The model does not keep anything between calls. If you want it to
    "remember", you have to send the history again in `messages`.

    Arguments:
        client:     the Anthropic client from make_client()
        messages:   the conversation so far, as a list of {"role", "content"} dicts
        system:     optional standing instructions (the system prompt), as a string
        tools:      optional list of tool definitions the model may ask for
        max_tokens: the most tokens the model may write in this one reply
    """
    # Build the request as a dictionary, so optional parts can be added only when used.
    request = {"model": MODEL, "max_tokens": max_tokens, "messages": messages}

    # The system prompt is optional. Sending None would be an error, so only add it if given.
    if system:
        request["system"] = system

    # Same for tools: the Unit 5 scripts send none (the graph is in code, not tool calls).
    if tools:
        request["tools"] = tools

    # Turn on the refusal fallback for models that support it (see _FALLBACK_MODELS above).
    # "betas" switches on a newer API feature by name; "default" lets the API pick the fallback.
    if MODEL in _FALLBACK_MODELS:
        request["betas"] = ["server-side-fallback-2026-07-01"]
        request["fallbacks"] = "default"

    # client.beta.messages.create() is the same as client.messages.create(),
    # but it accepts the beta features above. **request unpacks the dictionary
    # into keyword arguments: model=..., max_tokens=..., messages=..., and so on.
    return client.beta.messages.create(**request)


def reply_text(response):
    """Pull the plain text out of a reply (skipping thinking and tool blocks)."""
    # A reply can be a refusal: the model (and any fallback) declined the request.
    # Check this first, because a refused reply may have no text to show.
    if response.stop_reason == "refusal":
        return "[The model declined this request.]"
    # response.content is a list of blocks. Each block has a .type such as
    # "text", "thinking" or "tool_use". We keep only the text blocks and join them.
    return "\n".join(block.text for block in response.content if block.type == "text")


def extract_python(text):
    """Pull the code out of a reply that should hold one ```python block.

    CODE WORK: finding the block is plain string handling with one right
    answer, so code does it. Returns None if there is no block, which the
    caller treats as a failed attempt (we never guess what the model meant).
    """
    # Find the opening fence. Accept ```python or a bare ``` fence.
    start = text.find("```python")
    skip = len("```python")
    if start == -1:
        start = text.find("```")
        skip = 3
    if start == -1:
        return None  # no code block at all
    # Find the closing fence after the opening one.
    end = text.find("```", start + skip)
    if end == -1:
        return None  # the block never closed, so the code is probably cut off
    # Strip the blank lines around the code and end with one newline, like a normal file.
    return text[start + skip:end].strip() + "\n"


def extract_json(text):
    """Pull one JSON object out of a reply. Return a dict, or None.

    CODE WORK: the model is asked to answer with a JSON object, sometimes
    inside a ```json fence. Finding and parsing it has one right answer, so
    code does it. None means "no valid object", and the caller treats that as
    a failed node (we never guess what the model meant).
    """
    # json is the standard-library JSON parser; imported here because only this function needs it.
    import json
    # Find the first "{" and the last "}"; the object is everything between them.
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        return None  # no object at all
    try:
        # json.loads() turns the JSON text into Python dicts, lists, strings and numbers.
        value = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None  # the braces were there, but the text between them was not valid JSON
    # Only a JSON object (a Python dict) counts; a bare list or number does not.
    return value if isinstance(value, dict) else None


def run_tests(folder):
    """Run pytest in `folder`. Return (passed, output).

    This is DETERMINISTIC code, not the model. It starts pytest as a separate
    program and reads its exit code. Run it twice on the same files and you
    get the same answer twice. That is why the agent trusts this check and
    not the model's opinion of its own work.
    """
    # subprocess.run() starts a program, waits for it to finish, and returns the result.
    result = subprocess.run(
        # sys.executable is the Python that is running this script (inside the venv),
        # so pytest runs with the same installed packages.
        # -q              = quiet: one short summary line at the end
        # --no-header     = skip the version banner, so the output is easier to read
        # -p no:cacheprovider = don't write a .pytest_cache folder into the project
        [sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=folder,            # run inside the project folder, so pytest finds its tests
        capture_output=True,   # collect what pytest prints instead of showing it right away
        text=True,             # give us that output as a string, not raw bytes
        timeout=60,            # stop after 60 seconds, in case a bug causes an endless loop
        # Pretend the terminal is very wide, so pytest never cuts a FAILED line short.
        env={**os.environ, "COLUMNS": "400"},
    )
    # Every program returns an exit code when it ends. pytest returns 0 only when
    # every test passed, so "returncode == 0" is a True/False answer we can trust.
    passed = result.returncode == 0
    # pytest writes results to stdout and some errors to stderr; keep both.
    output = (result.stdout + result.stderr).strip()
    return passed, output


def failing_lines(output):
    """Return the "FAILED ..." lines from pytest's report, one per failing test.

    CODE WORK: this is the feedback the FIX node reads on its next try. It is
    copied from the test run, so it is a fact, not an opinion.
    """
    # pytest prints one "FAILED file::test - message" line per failing test in its summary.
    return [line for line in output.splitlines() if line.startswith("FAILED")]


def fresh_workspace():
    """Copy the sample project into ./workspace so the original stays broken.

    That way the demo can run again and again, and a clean checkout always
    starts from the same bug.
    """
    # Delete any copy left over from an earlier run, so every run starts clean.
    if WORKSPACE.exists():
        shutil.rmtree(WORKSPACE)
    # Copy the whole sample project folder, files and all, to the workspace path.
    shutil.copytree(SAMPLE_PROJECT, WORKSPACE)
    return WORKSPACE


def print_usage(responses):
    """Print how many tokens a list of replies used. (Money is a Unit 8 topic.)"""
    # Every reply carries a usage record with exact token counts from the API.
    # Adding them up is plain arithmetic, so code does it, not the model.
    tokens_in = sum(r.usage.input_tokens for r in responses)
    tokens_out = sum(r.usage.output_tokens for r in responses)
    # :, in an f-string adds thousands separators, e.g. 12,345.
    print(f"\nModel calls: {len(responses)}   tokens in: {tokens_in:,}   tokens out: {tokens_out:,}")


def banner(title):
    """Print a section heading so the class can follow along on the projector."""
    # "=" * 70 repeats the character 70 times to draw a line.
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)
