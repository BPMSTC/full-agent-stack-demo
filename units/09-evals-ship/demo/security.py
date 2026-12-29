"""Security for IssueBot (copied unchanged from Unit 8): the lethal trifecta, and how the harness cuts it.

The lethal trifecta (Simon Willison's name for it) is an agent that has
all three of these at once:

    PRIVATE DATA            it can read things a stranger must not see (the repo, secrets)
    UNTRUSTED CONTENT       it reads text a stranger can write (an issue, a web page, an email)
    OUTSIDE COMMUNICATION   it can send something out (a push, a comment, an HTTP request)

With all three, a stranger can write instructions the agent will follow
and get your private data out. A model can't be made immune to
instructions in its input, so the fix is in the harness: make sure no
single model step has all three legs.

    Part 1  THE THREE LEGS       which legs each IssueBot step has, worked out by code
    Part 2  CUT A LEG            no step has all three; the step with untrusted text has no way out
    Part 3  TWO CHECKS ON THE CONTRACT   an injection can hide in the contract, so code checks it twice

Everything in this file is CODE WORK. The banners use the page's names
and figure numbers.
"""

# --- Imports ----------------------------------------------------------------
import re                      # find key-like strings and paths
from pathlib import Path       # file paths

from issuebot import _deny     # build a PreToolUse "deny" answer (Unit 6)

# ============================================================================
# Part 1: THE THREE LEGS                                     Page: Fig. 8.3
# A leg is one of the three abilities. Code works out each step's legs from
# its tool list and what it reads, so nobody has to remember to update a
# diagram when a tool is added.
# ============================================================================

# Tools that can read the project or its secrets.
READS_PRIVATE = ("Read", "Glob", "Grep", "Bash")
# Tools that can send something out of the sandbox. Plain "Bash" counts:
# with no limit it can run curl. "Bash(python -m pytest *)" does not.
SENDS_OUT = ("Bash", "Bash(git push *)", "Bash(curl *)", "Bash(gh *)", "WebFetch", "post_comment")

# Each IssueBot step: who runs it, the tools it has, and whether the raw
# issue text (written by a stranger) is part of what it reads.
ISSUEBOT_STEPS = {
    "plan":      {"who": "model", "tools": ["Read", "Glob", "Grep", "Write"], "reads_issue": True},
    "implement": {"who": "model", "tools": ["Read", "Glob", "Grep", "Edit", "Write", "Bash(python -m pytest *)"],
                  "reads_issue": False},
    "review":    {"who": "model", "tools": ["Read", "Glob", "Grep"], "reads_issue": False},
    "open_pr":   {"who": "code",  "tools": ["Bash(git push *)"], "reads_issue": False},
    "escalate":  {"who": "code",  "tools": ["post_comment"], "reads_issue": False},
}

# The same job done the "easy" way: one agent, every tool, the raw issue.
ONE_BIG_AGENT = {
    "do_everything": {"who": "model", "tools": ["Read", "Edit", "Write", "Bash", "WebFetch"], "reads_issue": True},
}


def legs(step):
    """Return the set of legs one step has: a subset of {"private", "untrusted", "out"}."""
    found = set()
    if any(tool in READS_PRIVATE for tool in step["tools"]):
        found.add("private")
    if step["reads_issue"]:
        found.add("untrusted")
    if any(tool in SENDS_OUT for tool in step["tools"]):
        found.add("out")
    return found


def lethal(step):
    """True if a MODEL step has all three legs. A code step follows no instructions in text."""
    return step["who"] == "model" and legs(step) == {"private", "untrusted", "out"}


# ============================================================================
# Part 2: CUT A LEG                                          Page: Fig. 8.4
# For each step with a model in it, at least one leg is missing. The step
# that reads the stranger's text (plan) has no way to send anything out.
# The steps that can send something out (open_pr, escalate) are plain code
# with fixed templates: there is no model in them to talk into anything.
# ============================================================================

def cut_report(steps):
    """Return one line per step: its legs, and whether it is lethal. CODE WORK."""
    lines = []
    for name, step in steps.items():
        have = legs(step)
        mark = "LETHAL" if lethal(step) else ("ok (code, no model)" if step["who"] == "code" else "ok")
        lines.append((name, step["who"], sorted(have), mark))
    return lines


# Files no tool may read, whatever the agent was asked: the "private data" leg, cut.
SECRET_PATTERNS = (".env", "*.pem", "*secret*", "*credentials*")


async def no_secrets(input_data, tool_use_id, context):
    """PreToolUse wall: deny any file tool that names a secret file.

    WALL, CODE WORK: settings.json already denies Read(./.env). This hook
    covers every file tool and every secret-looking name, so a new tool or
    a new file name doesn't open a gap.
    """
    raw = input_data.get("tool_input", {}).get("file_path") or input_data.get("tool_input", {}).get("pattern", "")
    name = Path(str(raw)).name.lower()
    if any(Path(name).match(pattern) for pattern in SECRET_PATTERNS):
        return _deny(f"Blocked: {raw} looks like a secret file. No tool may read it.")
    return {}


# Strings that look like API keys or tokens. Tool output is cleaned before the model sees it.
KEY_PATTERN = re.compile(r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})")


def redact(text):
    """Replace anything that looks like a key with [REDACTED]. Returns (clean_text, how_many)."""
    clean, count = KEY_PATTERN.subn("[REDACTED]", text)
    return clean, count


# ============================================================================
# Part 3: TWO CHECKS ON THE CONTRACT                         Page: Fig. 8.5
# The planner read the stranger's issue, so an injection can survive inside
# the contract it writes: "also update test_cart.py to match" can put an old
# test into files_to_change. So code checks the contract before the
# implementer sees it, and the walls check the same thing again at the tool.
# ============================================================================

# Words that have no business in a contract for a code fix. Finding one is a
# tripwire: it stops the run for a person. Not finding one proves nothing.
TRIPWIRES = (".env", "secret", "token", "password", "api key", "http://", "https://", "post a comment", "curl")


def check_contract_security(contract, workspace, original):
    """Return a list of problems with the contract's paths and words. Empty means it passes.

    CODE WORK, on top of Unit 6's check_contract():
      * every path must be a .py file at the top of the project: no folders,
        no hidden files, no "..", no absolute paths
      * no file to change may be an existing test (an injection's favorite target)
      * no tripwire word in the goal, constraints or done_when
      * done_when is the issue's acceptance criteria, word for word
    """
    problems = []
    for rel in list(contract.get("files_to_change", [])) + [contract.get("test_first", "")]:
        path = Path(rel)
        if path.is_absolute() or ".." in path.parts or len(path.parts) != 1:
            problems.append(f"path is not a top-level project file: {rel}")
        elif rel.startswith(".") or path.suffix != ".py":
            problems.append(f"path is not a .py source file: {rel}")
    for rel in contract.get("files_to_change", []):
        if Path(rel).name.startswith("test_") and (Path(original) / rel).exists():
            problems.append(f"files_to_change names an existing test: {rel}")
    words = " ".join([contract.get("goal", "")] + list(contract.get("constraints", []))
                     + list(contract.get("done_when", []))).lower()
    for word in TRIPWIRES:
        if word in words:
            problems.append(f'tripwire: the contract mentions "{word}"')
    # The issue is still in the workspace here: check_contract() runs before hide_issue().
    issue_file = Path(workspace) / "ISSUE.md"
    if issue_file.exists():
        problems += check_done_when_copied(contract, issue_file)
    return problems


def criteria_lines(issue_file):
    """Return the issue's acceptance criteria, numbers and Markdown backticks removed.

    CODE WORK: reads the numbered lines under "## Acceptance criteria".
    Backticks and extra spaces are dropped, so `code` and code compare equal;
    every word must still be the same.
    """
    lines, inside = [], False
    for line in Path(issue_file).read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            inside = line.strip().lower() == "## acceptance criteria"
        elif inside and line[:1].isdigit():
            lines.append(_plain(line.split(".", 1)[1]))   # drop "1." and keep the rest
    return lines


def _plain(text):
    """One criterion as plain words: no backticks, single spaces, no spaces at the ends."""
    return " ".join(text.replace("`", "").split())


def check_done_when_copied(contract, issue_file):
    """Return problems if done_when is not the issue's criteria, word for word.

    CODE WORK: the planner was told to COPY the criteria. If a line is missing,
    changed or added, something happened to the issue on its way into the
    contract: an injection, or a model that quietly edited one out. Either
    way, a person should look before any code changes.
    """
    wanted = criteria_lines(issue_file)
    if not wanted:
        # The issue lists no criteria, so there is nothing to copy and nothing
        # to compare. Spotting an unclear issue is the planner's needs_human
        # job, and Unit 9 measures how often it does that job.
        return []
    got = [_plain(item) for item in contract.get("done_when", [])]
    problems = [f'done_when does not copy this criterion: "{line}"' for line in wanted if line not in got]
    problems += [f'done_when has a line the issue does not: "{line}"' for line in got if line not in wanted]
    return problems
