"""Shared helpers for the Unit 9 demos (evals and the ship-first checklist).

Everything that is the same in every demo script lives here, so the
scripts themselves can stay short and focus on one stage each.

Nothing in this file is "the agent". It is plumbing: find the folders,
copy the sample project, run the tests, compare files, and start one
Claude Agent SDK run. IssueBot's own parts (the five stages) are in
issuebot.py.

Since Unit 6: Units 2 to 5 called the model with the plain Anthropic SDK
and wrote the agent loop by hand. From this unit on, the demos use the
CLAUDE AGENT SDK. It runs the same loop for us (call the model, run the
tool it asks for, send the result back, repeat) with Claude Code's
built-in tools: Read, Edit, Write, Glob, Grep and Bash. We still write the
harness around it: which tools it may use, the hooks that check its work,
the stop rules, and the final verdict.

Almost everything in this file is DETERMINISTIC code: the same input gives
the same output every time. Only run_agent() talks to the model.
"""

# --- Imports ----------------------------------------------------------------
import asyncio         # the Agent SDK is asynchronous; asyncio runs its coroutines
import filecmp         # compare two files byte for byte (for the real diff)
import os              # read environment variables such as ANTHROPIC_API_KEY
import shutil          # copy and delete whole folders (for the workspace copy)
import subprocess      # start another program (pytest, pyflakes) and capture its output
import sys             # find the current Python interpreter, and exit with a message
import tempfile        # find the system's temporary folder (for the workspace)
from dataclasses import dataclass  # a short way to write a class that only holds data
from pathlib import Path           # build file paths that work on Windows, macOS and Linux

from dotenv import load_dotenv     # reads KEY=value lines from a .env file into the environment

# --- Where things are -------------------------------------------------------

# This file's folder: .../units/09-evals-ship/demo
DEMO_DIR = Path(__file__).resolve().parent

# parents[2] walks up three folders (demo -> 09-evals-ship -> units -> repo root).
REPO_ROOT = DEMO_DIR.parents[2]

# The buggy project IssueBot works on. The demos never edit this folder.
SAMPLE_PROJECT = DEMO_DIR / "sample_project"

# The scratch copy IssueBot IS allowed to edit.
# WHY OUTSIDE THE REPO: Claude Code loads every CLAUDE.md file from the
# folder it works in AND from each folder above it. If the workspace sat
# inside this repo, the agent would also read the course's own CLAUDE.md,
# which is about writing lessons, not about the shop. In the system's temp
# folder, the only CLAUDE.md it finds is the shop's map.
# ISSUEBOT_WORKSPACE lets you pick another folder if you want to.
WORKSPACE = Path(os.environ.get("ISSUEBOT_WORKSPACE",
                                Path(tempfile.gettempdir()) / "unit9-issuebot"))

# Read ANTHROPIC_API_KEY and CLAUDE_MODEL from the repo's .env file, if there is one.
# load_dotenv() never overwrites a variable that is already set.
load_dotenv(REPO_ROOT / ".env")

# Which Claude model the agent uses. The course default is claude-opus-5-5.
MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")


# --- The workspace ----------------------------------------------------------

def fresh_workspace():
    """Copy the sample project into the workspace, so the original stays broken.

    Every run starts from the same bug, so the demo can run again and again.
    """
    # Delete any copy left over from an earlier run.
    if WORKSPACE.exists():
        shutil.rmtree(WORKSPACE)
    # Also delete the issue an earlier run moved next to the workspace.
    hidden = Path(str(WORKSPACE) + "-issue")
    if hidden.exists():
        shutil.rmtree(hidden)
    # Copy the whole sample project, including the hidden .claude folder.
    shutil.copytree(SAMPLE_PROJECT, WORKSPACE)
    # Make IssueBot's own folder for its contract, state, traces and PR.
    (WORKSPACE / ".issuebot").mkdir()
    return WORKSPACE


def project_files(folder):
    """Return the shop's files in `folder` as sorted relative paths (strings).

    Skips IssueBot's own folder, Claude Code's settings folder, Python's
    cache folders and ISSUE.md, because those are not part of the shop's code.
    """
    skip = {".issuebot", ".claude", "__pycache__", ".pytest_cache",
            "ISSUE.md"}   # the issue is input, not shop code (and it moves out after planning)
    found = []
    # rglob("*") walks every file and folder under `folder`.
    for path in Path(folder).rglob("*"):
        # relative_to() turns /tmp/unit9-issuebot/cart.py into cart.py.
        rel = path.relative_to(folder)
        # Skip folders, and anything inside a skipped folder.
        if path.is_dir() or skip & set(rel.parts):
            continue
        # as_posix() writes the path with "/" on every system, so output matches the page.
        found.append(rel.as_posix())
    return sorted(found)


def changed_files(original, workspace):
    """Return the files that differ between the original project and the workspace.

    CODE WORK: this is "the real diff". It compares the files on disk, so it
    sees every change, no matter which tool made it: Edit, Write, or a
    `sed -i` hidden inside a Bash command that no Edit hook ever saw.
    """
    before = set(project_files(original))
    after = set(project_files(workspace))
    # New or deleted files have changed by definition.
    changed = before ^ after
    # Files in both: changed if their bytes differ. shallow=False reads the contents.
    for rel in before & after:
        if not filecmp.cmp(Path(original) / rel, Path(workspace) / rel, shallow=False):
            changed.add(rel)
    return sorted(changed)


# --- Deterministic checks ---------------------------------------------------

def run_tests(folder, *test_files):
    """Run pytest in `folder` (all tests, or only `test_files`). Return (passed, output).

    CODE WORK: pytest's exit code is a fact. 0 means every test passed.
    """
    result = subprocess.run(
        # -q = short output; --no-header = skip the version banner;
        # -p no:cacheprovider = don't write a .pytest_cache folder into the project.
        [sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider",
         *test_files],
        cwd=folder,            # run inside the project, so pytest finds its tests
        capture_output=True,   # collect what pytest prints
        text=True,             # as a string, not bytes
        timeout=60,            # stop a runaway test after 60 seconds
        env={**os.environ, "COLUMNS": "400"},  # wide terminal: FAILED lines are never cut
    )
    return result.returncode == 0, (result.stdout + result.stderr).strip()


def failing_lines(output):
    """Return pytest's "FAILED ..." and "ERROR ..." summary lines, one per problem."""
    return [line for line in output.splitlines()
            if line.startswith(("FAILED", "ERROR"))]


def lint_file(path):
    """Run pyflakes on one Python file. Return a list of problem lines (empty = clean).

    CODE WORK: pyflakes finds syntax errors, undefined names and unused
    imports without running the code. The Stage 2 sensor calls this after
    every edit, so a mistake shows up on the agent's NEXT turn, not at the end.
    """
    path = Path(path)
    result = subprocess.run(
        [sys.executable, "-m", "pyflakes", path.name],  # the bare file name...
        cwd=path.parent,         # ...run from its folder, so messages say "cart.py:32", not a long path
        capture_output=True, text=True, timeout=30,
    )
    # pyflakes prints one line per problem and nothing when the file is clean.
    return [line for line in (result.stdout + result.stderr).splitlines() if line.strip()]


# --- One Agent SDK run --------------------------------------------------------

@dataclass
class AgentRun:
    """What one Agent SDK run gives back, reduced to the parts IssueBot uses."""
    text: str          # the agent's final answer (its last text message)
    turns: int         # how many model turns the SDK's loop took
    tokens_in: int     # input tokens, summed over all turns (from the API's usage record)
    tokens_out: int    # output tokens, summed over all turns
    usd: float         # the run's cost in US dollars, as the SDK reports it
    tools: list        # the tool calls the agent made, as short strings, e.g. "Edit cart.py"


def check_key():
    """Stop with a clear message if there is no API key."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit(
            "No ANTHROPIC_API_KEY found.\n"
            "Copy .env.example to .env in the repo root and paste in the class key."
        )


def run_agent(prompt, options, say=print):
    """Start ONE Claude Agent SDK run and wait for it to finish. Return an AgentRun.

    MODEL WORK happens inside: the SDK runs the agent loop (model turn, tool
    call, tool result, next turn) until the model stops, a stop rule fires
    (max_turns, max_budget_usd), or a hook ends it. Our hooks run inside that
    loop too, between the model's tool request and the tool itself.

    Arguments:
        prompt:  the task, as a string (the user message of the run)
        options: a ClaudeAgentOptions object: the harness for this run
        say:     where to print each tool call as it happens (print by default)
    """
    # Imported here, not at the top, so the offline tests and the free drills
    # run even on a machine where the Agent SDK is not installed.
    from claude_agent_sdk import (AssistantMessage, ClaudeSDKClient, ResultMessage,
                                  TextBlock, ToolUseBlock)

    async def _run():
        """The asynchronous part: open a client, send the prompt, read every message."""
        texts, tools, result = [], [], None
        # ClaudeSDKClient starts Claude Code in the background and connects to it.
        # "async with" makes sure it is shut down again, even after an error.
        async with ClaudeSDKClient(options=options) as client:
            await client.query(prompt)                   # send the task
            async for message in client.receive_response():  # read messages until the run ends
                if isinstance(message, AssistantMessage):
                    for block in message.content:
                        if isinstance(block, TextBlock):
                            texts.append(block.text)     # keep the agent's words
                        elif isinstance(block, ToolUseBlock):
                            # Show each tool call live, e.g. "  tool: Edit cart.py".
                            target = (block.input.get("file_path") or block.input.get("command")
                                      or block.input.get("pattern") or "")
                            short = f"{block.name} {Path(str(target)).name if block.name != 'Bash' else target}"
                            tools.append(short.strip())
                            say(f"  tool: {short.strip()}")
                elif isinstance(message, ResultMessage):
                    result = message                     # the last message: totals for the run
        return texts, tools, result

    # asyncio.run() starts an event loop, runs _run() to the end, and closes the loop.
    texts, tools, result = asyncio.run(_run())
    # result.usage is a dict from the API, such as {"input_tokens": 1234, "output_tokens": 56, ...}.
    usage = (result.usage or {}) if result else {}
    tokens_in = (usage.get("input_tokens", 0) + usage.get("cache_read_input_tokens", 0)
                 + usage.get("cache_creation_input_tokens", 0))
    return AgentRun(
        text=texts[-1] if texts else "",
        turns=result.num_turns if result else 0,
        tokens_in=tokens_in,
        tokens_out=usage.get("output_tokens", 0),
        usd=(result.total_cost_usd or 0.0) if result else 0.0,
        tools=tools,
    )


# --- Printing ---------------------------------------------------------------

def banner(title):
    """Print a section heading so the class can follow along on the projector."""
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


def print_cost(runs):
    """Print the totals for a list of AgentRun results. (Unit 8 is all about this number.)"""
    usd = sum(r.usd for r in runs)
    tin = sum(r.tokens_in for r in runs)
    tout = sum(r.tokens_out for r in runs)
    print(f"\nAgent runs: {len(runs)}   tokens in: {tin:,}   tokens out: {tout:,}   cost: ${usd:.2f}")
