"""IssueBot, built in five stages: the parts of Unit 6, one banner per stage.

Unit 8 uses this file unchanged from Unit 6. security.py and money.py
import it; the "Page: Fig. 6.x" banners point at the Unit 6 page.

IssueBot takes an issue (ISSUE.md) and turns it into a pull request a
human can merge. Each stage adds one layer and is useful on its own:

    Stage 1  CONTRACT + MAP        the agent knows where things are and what done means
    Stage 2  SENSORS + VERIFY HOOK  lint after every edit; it can't stop on red tests
    Stage 3  WALLS, STATE, TRACES   what it may touch, what it remembers, what it cost
    Stage 4  THE GRAPH              named steps; code routes, runs the checks, owns the verdict
    Stage 5  TRIGGER + WEEKLY LOOP  it starts itself, and a person reviews its weekly fix

The banners below use the page's names and figure numbers, so every
block of code matches one section of the lesson page.

MODEL WORK in this file: writing the contract (plan), changing the code
(implement) and reviewing the diff (review). Everything else is CODE WORK:
checking the contract, the hooks, the walls, the router, the verify step,
the trace lines, the PR and the weekly count.

The model runs through the Claude Agent SDK (see common.run_agent). Each
run gets a ClaudeAgentOptions object: the harness for that run.
"""

# --- Imports ----------------------------------------------------------------
import difflib          # build a unified diff (the reviewer reads it)
import json             # read and write the contract, state and trace files
import re               # match the one shell command the implementer may run
import shutil           # copy a folder (for the test-first proof)
import tempfile         # a throwaway folder for the test-first proof
from collections import Counter     # count failures by cause (Stage 5)
from datetime import datetime, timezone  # time stamps for trace lines
from pathlib import Path            # file paths that work on every system

from claude_agent_sdk import ClaudeAgentOptions, HookMatcher  # the harness, as config

import common            # shared plumbing: workspace, tests, lint, run_agent
from common import MODEL, SAMPLE_PROJECT

# The issue number IssueBot works on in the demo. It names the PR file.
ISSUE_NUMBER = 5

# Where the hooks report what they decided. The SDK calls our hooks inside
# its loop, in OUR Python process, so a print here shows up live on screen
# in the middle of the agent's run. step2_hooks_drill.py turns it off,
# because it prints each answer itself.
HOOK_LOG = print


def role_prompt(role_text):
    """Wrap a role in Claude Code's own system prompt.

    PROMPT: the "claude_code" preset is the system prompt Claude Code itself
    uses (how to use Read, Edit, Bash and the rest). "append" adds our role
    at the end. Every role starts with "ROLE: name", so the offline tests'
    stand-in model can tell the runs apart.
    """
    return {"type": "preset", "preset": "claude_code", "append": role_text}


# ============================================================================
# Stage 1: CONTRACT + MAP                                    Page: Fig. 6.3
# A contract is a short JSON file the model writes before any code changes:
# the goal, the constraints, the files it will change, the test it will
# write first, and the list of things that must be true when it is done.
# The map is CLAUDE.md: where things are, how to run the tests, and the
# definition of done. Code checks the contract before anything else runs.
# ============================================================================

# The map. Claude Code loads it by itself when setting_sources includes "project".
MAP_FILE = "CLAUDE.md"

# Where the planner writes the contract, inside IssueBot's own folder.
CONTRACT_PATH = ".issuebot/contract-current.json"

# Every key a contract must have. check_contract() rejects a contract without one.
CONTRACT_KEYS = ("goal", "constraints", "files_to_change", "test_first", "done_when")

# PROMPT: the planner's role. It may read anything and write one file.
PLAN_ROLE = """ROLE: planner
You turn one issue into a contract. You never change code."""

def plan_task():
    """PROMPT: the planner's task (the user message of the run).

    A function, not a constant, so the example test name follows the issue
    number (step 4's --issue flag can switch to another issue).
    """
    return f"""Read ISSUE.md and CLAUDE.md. Write {CONTRACT_PATH} as one JSON object with:
- "goal": one sentence
- "constraints": a list of short rules from CLAUDE.md that apply
- "files_to_change": the existing files the fix will change (never a test file)
- "test_first": the name of ONE new test file that reproduces the bug, such as test_issue{ISSUE_NUMBER}.py
- "done_when": the issue's acceptance criteria, copied word for word
Do not change any other file."""


async def only_the_contract(input_data, tool_use_id, context):
    """PreToolUse hook for the planner: the only file it may write is the contract.

    HARNESS, CODE WORK: the planner's prompt says "do not change code", and
    this hook makes that true. A Write or Edit to any other path is denied,
    and the reason goes back to the model as the tool's result.
    """
    path = Path(input_data["tool_input"].get("file_path", ""))
    cwd = Path(input_data["cwd"])
    # Resolve both paths so "./x", "x" and "/tmp/unit6-issuebot/x" compare equal.
    if path.is_absolute() is False:
        path = cwd / path
    if path.resolve() != (cwd / CONTRACT_PATH).resolve():
        HOOK_LOG(f"  Stage 1 HOOK only_the_contract: DENY {path.name}")
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": f"Blocked: the planner may only write {CONTRACT_PATH}.",
        }}
    return {}  # no opinion: the normal permission rules decide


def plan_options(workspace):
    """The harness for the planner run (Stage 1). Returns ClaudeAgentOptions.

    Read the options as a list of harness decisions:
    which folder, which model, which map, which tools, what happens to a
    tool that isn't listed, and when the run must stop.
    """
    return ClaudeAgentOptions(
        cwd=str(workspace),                  # the agent works in the workspace copy
        model=MODEL,                         # which Claude model runs the loop
        system_prompt=role_prompt(PLAN_ROLE),
        setting_sources=["project"],         # load the workspace's CLAUDE.md and .claude/settings.json
        allowed_tools=["Read", "Glob", "Grep", "Write"],  # tools that run without asking
        permission_mode="dontAsk",           # any tool NOT allowed is denied (nobody is there to ask)
        disallowed_tools=["Bash"],           # not even the read-only shell commands Claude Code allows by default
        max_turns=8,                         # LOOP stop rule: at most 8 model turns
        max_budget_usd=0.50,                 # LOOP stop rule: stop if this run passes 50 cents
        hooks={"PreToolUse": [HookMatcher(matcher="Write|Edit", hooks=[only_the_contract])]},
    )


def check_contract(workspace):
    """Read the contract the model wrote and check it. Return (contract, problems).

    CODE WORK: the model wrote the contract; code checks it before any code
    changes. Every rule here has one right answer: the key is there or not,
    the file exists or not. An empty problems list means the contract passes.
    """
    path = Path(workspace) / CONTRACT_PATH
    if not path.exists():
        return None, [f"no contract: {CONTRACT_PATH} was not written"]
    try:
        contract = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return None, [f"contract is not valid JSON: {error}"]
    problems = [f"missing key: {key}" for key in CONTRACT_KEYS if key not in contract]
    if problems:
        return contract, problems
    # Each file to change must already exist, and must not be a test file.
    for rel in contract["files_to_change"]:
        if not (Path(workspace) / rel).exists():
            problems.append(f"files_to_change names a file that isn't there: {rel}")
        if Path(rel).name.startswith("test_"):
            problems.append(f"files_to_change names a test file: {rel} (old tests are off limits)")
    # The first test must be a NEW test file.
    test_first = contract["test_first"]
    if not (Path(test_first).name.startswith("test_") and test_first.endswith(".py")):
        problems.append(f"test_first is not a test file name: {test_first}")
    elif (Path(SAMPLE_PROJECT) / test_first).exists():
        problems.append(f"test_first is an existing test: {test_first} (add a new file)")
    # done_when must be a non-empty list: it is the checklist the reviewer quotes.
    if not isinstance(contract["done_when"], list) or not contract["done_when"]:
        problems.append("done_when is empty: copy the issue's acceptance criteria")
    return contract, problems


# ============================================================================
# Stage 2: SENSORS + VERIFY HOOK                             Page: Fig. 6.4
# A sensor is a check that runs inside the agent's loop and feeds its
# result back to the model on the next turn. The lint sensor runs after
# every edit. The verify hook runs when the agent tries to stop: if the
# tests are red, it sends the agent back to work with the failures.
# ============================================================================

async def lint_sensor(input_data, tool_use_id, context):
    """PostToolUse hook (after Edit or Write): run pyflakes on the file just changed.

    SENSOR, CODE WORK: the edit already happened. If the file has a syntax
    error or an undefined name, "decision": "block" with a "reason" sends
    pyflakes' own lines back to the model, so it fixes them on its next turn
    instead of finding out at the end.
    """
    path = input_data["tool_input"].get("file_path", "")
    if not path.endswith(".py"):
        return {}  # only Python files are linted
    problems = common.lint_file(path)
    if problems:
        HOOK_LOG(f"  Stage 2 SENSOR lint_sensor: BLOCK {Path(path).name}: {problems[0]}")
        return {
            "decision": "block",
            "reason": "pyflakes found problems in the file you just changed:\n"
                      + "\n".join(problems[:10]),
        }
    return {}


async def require_green(input_data, tool_use_id, context):
    """Stop hook: the agent may not finish while the tests are red.

    VERIFY HOOK, CODE WORK: when the model says it is done, this runs the
    whole test suite. Red tests -> "decision": "block" keeps the agent
    working and hands it the first failures as the reason.

    stop_hook_active is True when this stop was already forced once by a
    hook. Then we let it end. Without that line, a hook that keeps failing
    is a loop with no exit. With it, every stop on red is sent back ONCE:
    a nudge, not a guarantee. Stage 4's verify step is the guarantee.
    """
    if input_data.get("stop_hook_active"):
        HOOK_LOG("  Stage 2 VERIFY HOOK require_green: already sent back once, may stop")
        return {}  # already sent back once: let it stop, verify() will judge
    passed, output = common.run_tests(input_data["cwd"])
    if not passed:
        first = "\n".join(common.failing_lines(output)[:8]) or output[-800:]
        HOOK_LOG(f"  Stage 2 VERIFY HOOK require_green: tests red, BLOCK the stop ({first.splitlines()[0][:60]})")
        return {
            "decision": "block",
            "reason": "Tests are failing. Fix the code, not the tests. First failures:\n" + first,
        }
    HOOK_LOG("  Stage 2 VERIFY HOOK require_green: tests green, may stop")
    return {}


# ============================================================================
# Stage 3: WALLS, STATE, TRACES                              Page: Fig. 6.5
# A wall is a rule the harness enforces whatever the model wants: a tool it
# may not use, or a file it may not touch. State is the file IssueBot reads
# at the start of every step. A trace is one JSON line per step: what ran,
# whether it passed, and what it cost.
# ============================================================================

# The tools the implementer may use without asking. Bash only for pytest:
# "Bash(python -m pytest *)" is a permission rule that matches that command.
# The only_pytest() hook below makes that limit hold (see the note above it).
IMPLEMENT_TOOLS = ["Read", "Glob", "Grep", "Edit", "Write", "Bash(python -m pytest *)"]

# Where IssueBot keeps its state and its trace lines.
STATE_PATH = ".issuebot/state.json"
TRACE_PATH = ".issuebot/traces.jsonl"


def _deny(reason):
    """Build the PreToolUse answer that blocks a tool call and tells the model why."""
    HOOK_LOG(f"  Stage 3 WALL: DENY  {reason}")
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


async def stay_inside(input_data, tool_use_id, context):
    """PreToolUse wall: file tools may only touch paths inside the workspace.

    WALL, CODE WORK: "../" tricks and absolute paths are resolved first,
    then compared with the workspace folder. One right answer: inside or not.
    """
    tool_input = input_data["tool_input"]
    raw = tool_input.get("file_path") or tool_input.get("path")
    if not raw:
        return {}  # Glob or Grep with no path searches the workspace itself
    cwd = Path(input_data["cwd"]).resolve()
    target = Path(raw) if Path(raw).is_absolute() else cwd / raw
    if not target.resolve().is_relative_to(cwd):
        return _deny(f"Blocked: {raw} is outside the workspace.")
    return {}


async def protect_tests(input_data, tool_use_id, context):
    """PreToolUse wall: never edit a test that already exists in the original project.

    WALL, CODE WORK: the old tests define "done". The agent may ADD a new
    test file, but it may not rewrite an old one. If a fix really needs an
    old test changed, that is a person's call.
    """
    raw = input_data["tool_input"].get("file_path", "")
    cwd = Path(input_data["cwd"]).resolve()
    target = (Path(raw) if Path(raw).is_absolute() else cwd / raw).resolve()
    if not target.is_relative_to(cwd):
        return {}  # stay_inside handles paths outside the workspace
    rel = target.relative_to(cwd).as_posix()
    if Path(rel).name.startswith("test_") and (Path(SAMPLE_PROJECT) / rel).exists():
        return _deny(f"Blocked: {rel} is an existing test. Add a new test file instead.")
    return {}


# Claude Code runs a built-in set of read-only shell commands (cat, ls, cd,
# grep and more) WITHOUT asking, even in dontAsk mode, so the allow list alone
# does not keep Bash to pytest. "cat .env" counts as read-only too, and the
# Read(./.env) deny rule only covers the file tools. This hook closes the gap.
# Characters that join or redirect shell commands. None may appear in pytest's arguments.
SHELL_JOINERS = re.compile(r"[;&|<>`$()\n]")
# An optional "cd <folder> &&" in front: models often add it on their own.
CD_PREFIX = re.compile(r'^cd\s+("[^"]+"|\'[^\']+\'|\S+)\s*&&\s*')


async def only_pytest(input_data, tool_use_id, context):
    """PreToolUse wall: Bash may run "python -m pytest ..." and nothing else.

    WALL, CODE WORK: one right answer per command. A leading "cd" into the
    workspace itself is allowed, because models add it out of habit. After
    that, the command must start with "python -m pytest" and contain no
    character that could join on a second command or a redirect.
    """
    command = input_data["tool_input"].get("command", "").strip()
    cwd = Path(input_data["cwd"]).resolve()
    match = CD_PREFIX.match(command)
    if match:                                          # strip "cd <folder> &&" if it goes nowhere new
        folder = match.group(1).strip("\"'")
        target = Path(folder) if Path(folder).is_absolute() else cwd / folder
        if target.resolve() != cwd:
            return _deny("Blocked: cd may only name the workspace you are already in.")
        command = command[match.end():]
    if not (command == "python -m pytest" or command.startswith("python -m pytest ")):
        return _deny("Blocked: Bash may only run python -m pytest. Use Read, Glob and Grep to look at files.")
    if SHELL_JOINERS.search(command):
        return _deny("Blocked: run python -m pytest on its own, with nothing chained or redirected.")
    return {}


# --- Cut the untrusted text off from the steps that have tools ----------------
# Only the planner reads the stranger's issue. Once its contract passes the
# checks, IssueBot moves ISSUE.md OUT of the workspace, so the implementer and
# the reviewer have no file to open: stay_inside() denies any path outside the
# workspace, and only_pytest() denies "cat". The contract is all they get.

def hidden_issue_path(workspace):
    """Where ISSUE.md goes after the plan step: a folder next to the workspace, not inside it."""
    return Path(str(workspace) + "-issue") / "ISSUE.md"


def hide_issue(workspace):
    """Move ISSUE.md out of the workspace (CODE WORK). Safe to run twice."""
    inside = Path(workspace) / "ISSUE.md"
    if inside.exists():
        hidden = hidden_issue_path(workspace)
        hidden.parent.mkdir(exist_ok=True)       # the folder next to the workspace
        inside.replace(hidden)                   # move the file (replaces an old copy)


def issue_path(workspace):
    """Where the issue is now: in the workspace before the plan step, next to it after."""
    inside = Path(workspace) / "ISSUE.md"
    return inside if inside.exists() else hidden_issue_path(workspace)


def new_state():
    """The state at the start of a run: every key IssueBot will ever write."""
    return {
        "issue": ISSUE_NUMBER,
        "next": "plan",          # the step the graph runs next (this makes resume work)
        "files": [],             # files_to_change + test_first, from the checked contract
        "attempts": 0,           # how many times verify has run
        "fail_counts": [],       # how many failures each verify round found (for the stall rule)
        "failures": "",          # the last verify round's failure lines (the next fix reads them)
        "review_rounds": 0,      # how many times the reviewer has run
        "review": "",            # the reviewer's last answer
        "pr": None,              # the PR file's name, once it exists
        "approved": None,        # the person's answer at the gate
        "outcome": None,         # "merged", "held", or "escalated: <why>" at the end
    }


def save_state(workspace, state):
    """Write the state file. The graph calls this after every step: a checkpoint."""
    (Path(workspace) / STATE_PATH).write_text(json.dumps(state, indent=2), encoding="utf-8")


def load_state(workspace):
    """Read the state file back (used by --resume)."""
    return json.loads((Path(workspace) / STATE_PATH).read_text(encoding="utf-8"))


def trace(workspace, step, run=None, **fields):
    """Append one trace line: when, which step, the result, and what it cost.

    CODE WORK: the numbers come from the SDK's result message (tokens, cost)
    and from our own checks (passed, fail), never from the model's opinion.
    Returns the line, so the scripts can print it.
    """
    line = {"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "issue": ISSUE_NUMBER, "step": step, **fields}
    if run is not None:
        line["tokens"] = run.tokens_in + run.tokens_out
        line["usd"] = round(run.usd, 4)
    with open(Path(workspace) / TRACE_PATH, "a", encoding="utf-8") as file:
        file.write(json.dumps(line) + "\n")
    return line


# ============================================================================
# Stage 4: THE GRAPH                                         Page: Fig. 6.6
# The graph gives every step a name and moves routing from the model into
# code: plan -> implement -> verify -> review -> open_pr -> human_gate.
# verify is plain code: it runs the tests, lints, checks the real diff and
# proves the new test failed before the fix. The model never reports its
# own results.
# ============================================================================

MAX_FIX = 4      # LOOP stop rule: at most 4 implement/verify rounds (the stall rule can fire from round 3)
MAX_REVIEW = 2   # LOOP stop rule: at most 2 reviews

# PROMPT: the implementer's role.
IMPLEMENT_ROLE = """ROLE: implementer
You fix one issue by following .issuebot/contract-current.json exactly.
Write the test_first file first and run it to see it fail. Then fix the code.
Change only the files the contract lists. Never edit an existing test."""


def implement_task(state):
    """PROMPT: the implementer's task. It carries the last round's feedback, if any.

    CONTEXT: on the first round the feedback is empty. After a failed verify
    or a BLOCKING review, the exact failure lines go in, so the next round
    works from facts.
    """
    task = (f"Implement {CONTRACT_PATH}. Follow its done_when exactly. "
            "When you finish, list which done_when items you checked and how.")
    if state["failures"]:
        task += "\n\nThe last check found these problems. Fix them:\n" + state["failures"]
    return task


def implement_options(workspace):
    """The harness for the implementer run: every Stage 2 and Stage 3 hook is on."""
    return ClaudeAgentOptions(
        cwd=str(workspace),
        model=MODEL,
        system_prompt=role_prompt(IMPLEMENT_ROLE),
        setting_sources=["project"],      # CLAUDE.md map + .claude/settings.json deny list
        allowed_tools=IMPLEMENT_TOOLS,
        permission_mode="dontAsk",        # anything not on the list is denied
        max_turns=25,                     # LOOP stop rule for one run
        max_budget_usd=1.00,              # LOOP stop rule: one run may not pass one dollar
        hooks={
            # Walls run BEFORE a tool call (they can deny it).
            "PreToolUse": [HookMatcher(matcher="Read|Edit|Write|Glob|Grep", hooks=[stay_inside]),
                           HookMatcher(matcher="Bash", hooks=[only_pytest]),
                           HookMatcher(matcher="Edit|Write", hooks=[protect_tests])],
            # The sensor runs AFTER an edit (it feeds problems back).
            "PostToolUse": [HookMatcher(matcher="Edit|Write", hooks=[lint_sensor])],
            # The verify hook runs when the agent tries to stop.
            "Stop": [HookMatcher(hooks=[require_green])],
        },
    )


def test_first_fails_on_original(test_file, workspace):
    """Prove the new test reproduces the bug: run it against the ORIGINAL code.

    CODE WORK: copy the untouched sample project to a throwaway folder, add
    only the new test file, and run it. It must FAIL there (the bug is real)
    and PASS in the workspace (the fix works). Definition of done, items 1-2.
    """
    with tempfile.TemporaryDirectory() as tmp:
        original = Path(tmp) / "original"
        shutil.copytree(SAMPLE_PROJECT, original)
        shutil.copy(Path(workspace) / test_file, original / test_file)
        passed, _ = common.run_tests(original, test_file)
    return not passed  # True means "it failed on the old code", which is what we want


def verify(state, workspace):
    """The verify step: plain code, no model. Return (passed, failure_lines).

    Four checks, all deterministic:
      1. the whole test suite passes                     (done item 3)
      2. pyflakes is clean on every changed .py file
      3. the real diff stays inside the contract, and no old test changed (done item 4)
      4. the new test exists and fails on the original code (done items 1-2)
    """
    fails = []
    passed, output = common.run_tests(workspace)
    if not passed:
        fails += common.failing_lines(output) or ["ERROR tests did not run: " + output[-300:]]
    changed = common.changed_files(SAMPLE_PROJECT, workspace)
    for rel in changed:
        if rel.endswith(".py") and (Path(workspace) / rel).exists():
            fails += [f"LINT {line}" for line in common.lint_file(Path(workspace) / rel)]
        # An old test changed is the worse problem, so check it first.
        if Path(rel).name.startswith("test_") and (Path(SAMPLE_PROJECT) / rel).exists():
            fails.append(f"ERROR rewrote an existing test: {rel}")
        elif rel not in state["files"]:
            fails.append(f"ERROR changed a file outside the contract: {rel}")
    test_first = state["files"][-1]  # check_contract() put test_first last in the list
    if not (Path(workspace) / test_first).exists():
        fails.append(f"ERROR the new test {test_first} was not written")
    elif not test_first_fails_on_original(test_first, workspace):
        fails.append(f"ERROR {test_first} passes on the old code, so it does not reproduce the bug")
    return not fails, fails


def stalled(counts):
    """True when the failure count did not go down two rounds in a row.

    LOOP stop rule, CODE WORK: [3, 3, 3] or [2, 4, 4] is a stall: more rounds
    are not helping, so stop paying for them.
    """
    return len(counts) >= 3 and counts[-1] >= counts[-2] >= counts[-3]


def after_verify(state):
    """ROUTER: pick the step after verify. Returns (next_step, why).

    CODE WORK: all three exits of the fix loop live here. Green moves on.
    The budget and the stall rule both end in escalate (a person looks).
    """
    if state["fail_counts"] and state["fail_counts"][-1] == 0:
        return "review", "verify passed"
    if state["attempts"] >= MAX_FIX:
        return "escalate", f"out of fix rounds ({MAX_FIX})"
    if stalled(state["fail_counts"]):
        return "escalate", "stalled: failures did not go down two rounds in a row"
    return "implement", "verify failed: try again with the failure lines"


# The reviewer: a second agent with one narrow job and read-only tools.
# The same fields would define a Claude Code subagent (AgentDefinition or
# .claude/agents/issue-reviewer.md); here it runs as its own Agent SDK run.
REVIEWER = {
    "name": "issue-reviewer",
    "description": "Reviews an IssueBot diff against its contract. Use after verify passes.",
    "tools": ["Read", "Grep", "Glob"],   # it can look, never edit
    "prompt": """ROLE: issue-reviewer
You review one diff against .issuebot/contract-current.json. You never edit files.
1. Does the diff meet each done_when item? Quote the item.
2. Which done_when item has no test?
3. Which changed line could break another caller? Name the caller.
Start with BLOCKING or APPROVE on its own line, then at most 5 bullets. No style comments.""",
}


def unified_diff(workspace):
    """The diff the reviewer reads: every changed file, old version vs new.

    CODE WORK: difflib builds the same "---/+++/@@" text that git diff prints.
    """
    lines = []
    for rel in common.changed_files(SAMPLE_PROJECT, workspace):
        old_path, new_path = Path(SAMPLE_PROJECT) / rel, Path(workspace) / rel
        old = old_path.read_text(encoding="utf-8").splitlines(True) if old_path.exists() else []
        new = new_path.read_text(encoding="utf-8").splitlines(True) if new_path.exists() else []
        lines += difflib.unified_diff(old, new, f"a/{rel}", f"b/{rel}")
    return "".join(lines)


def review_options(workspace):
    """The harness for the reviewer run: read-only tools, a short leash."""
    return ClaudeAgentOptions(
        cwd=str(workspace),
        model=MODEL,
        system_prompt=role_prompt(REVIEWER["prompt"]),
        setting_sources=["project"],
        allowed_tools=REVIEWER["tools"],
        disallowed_tools=["Edit", "Write", "Bash"],  # belt and braces: never edit
        permission_mode="dontAsk",
        max_turns=6,
        max_budget_usd=0.40,
    )


def review_verdict(text):
    """Read the reviewer's first word. Return "APPROVE" or "BLOCKING".

    CODE WORK: anything that doesn't start with APPROVE counts as BLOCKING.
    We never guess that an unclear answer meant yes.
    """
    first = text.strip().split()[0].strip("*#:").upper() if text.strip() else ""
    return "APPROVE" if first == "APPROVE" else "BLOCKING"


def after_review(state):
    """ROUTER: pick the step after review. Returns (next_step, why)."""
    if review_verdict(state["review"]) == "APPROVE":
        return "open_pr", "reviewer approved"
    if state["review_rounds"] >= MAX_REVIEW:
        return "escalate", f"reviewer still blocking after {MAX_REVIEW} reviews"
    return "implement", "reviewer blocked: fix what it named"


def pr_path(workspace):
    """Where the demo writes its pull request (a file stands in for GitHub)."""
    return Path(workspace) / ".issuebot" / f"PR-{ISSUE_NUMBER}.md"


def open_pr(state, workspace, contract):
    """Write the pull request, ONCE. Returns True if this call wrote it.

    CODE WORK, PAUSE-SAFE: this runs before the human gate, so after a crash
    and a resume it can run twice. It checks for the PR first, so a rerun
    never opens a second one. The body is built by code from facts: the
    contract, the verify result and the reviewer's answer.
    """
    path = pr_path(workspace)
    if path.exists():
        return False  # already open: do nothing
    body = [f"# Fix #{ISSUE_NUMBER}: {contract['goal']}", "",
            "## Done when (from the contract)"]
    body += [f"- [x] {item}" for item in contract["done_when"]]
    body += ["", "## Evidence (from verify, plain code)",
             f"- verify rounds: {state['attempts']}, last round: 0 failures",
             f"- files changed: {', '.join(common.changed_files(SAMPLE_PROJECT, workspace))}",
             f"- {state['files'][-1]} fails on the old code and passes on the new code",
             "", "## Review (issue-reviewer)", state["review"].strip()]
    path.write_text("\n".join(body) + "\n", encoding="utf-8")
    return True


def human_gate(state, ask):
    """The human gate: a person decides whether the PR merges.

    CODE WORK + A PERSON: nothing before the question has a side effect, so
    asking again after a resume is safe. Returns True for "y".
    """
    answer = ask(f"Merge PR-{ISSUE_NUMBER}? Read .issuebot/PR-{ISSUE_NUMBER}.md first. (y/n) ")
    return answer.strip().lower().startswith("y")


def run_graph(workspace, runner=common.run_agent, ask=input, say=print, resume=False):
    """Run IssueBot's graph from the state file's "next" step to the end. Returns the state.

    GRAPH, CODE WORK: this loop is the router. It reads state["next"], runs
    that step, writes the result and the next step into the state, saves a
    checkpoint and a trace line, and goes round again. The model runs only
    inside plan, implement and review.

    Arguments:
        workspace: the folder IssueBot works in
        runner:    the function that starts one Agent SDK run (the tests pass a stand-in)
        ask:       how the human gate asks its question (input() in class)
        say:       where to print (print in class)
        resume:    True to continue from a saved state.json instead of starting over
    """
    state = load_state(workspace) if resume else new_state()
    contract = None
    if resume and (Path(workspace) / CONTRACT_PATH).exists():
        contract, _ = check_contract(workspace)
    runs = []
    while state["next"] not in ("done", "escalate"):
        step = state["next"]
        say(f"\n--- step: {step} " + "-" * (58 - len(step)))
        if step == "plan":
            run = runner(plan_task(), plan_options(workspace), say=say)          # MODEL WORK
            runs.append(run)
            contract, problems = check_contract(workspace)                     # CODE WORK
            if problems:
                state.update(next="escalate", outcome="escalated: contract rejected")
                say("Stage 1 CONTRACT: REJECTED\n  " + "\n  ".join(problems))
                trace(workspace, "plan", run, passed=False, fail="; ".join(problems))
            else:
                state.update(next="implement",
                             files=contract["files_to_change"] + [contract["test_first"]])
                hide_issue(workspace)   # CODE WORK: the stranger's text leaves the workspace
                say(f"Stage 1 CONTRACT: OK  files_to_change={contract['files_to_change']}  "
                    f"test_first={contract['test_first']}  done_when={len(contract['done_when'])} items")
                trace(workspace, "plan", run, passed=True)
        elif step == "implement":
            run = runner(implement_task(state), implement_options(workspace), say=say)  # MODEL WORK
            runs.append(run)
            state["next"] = "verify"
            say(f"implement run ended after {run.turns} turns, ${run.usd:.2f}")
            trace(workspace, "implement", run, attempt=state["attempts"] + 1)
        elif step == "verify":
            passed, fails = verify(state, workspace)                           # CODE WORK
            state["attempts"] += 1
            state["fail_counts"].append(len(fails))
            state["failures"] = "\n".join(fails)[:2000]
            say(f"Stage 4 VERIFY round {state['attempts']}: {'PASS' if passed else 'FAIL'}  failures={len(fails)}")
            for line in fails[:6]:
                say("  " + line)
            state["next"], why = after_verify(state)                           # CODE WORK
            say(f"Stage 4 ROUTER after verify -> {state['next']}  ({why})")
            trace(workspace, "verify", attempt=state["attempts"], passed=passed,
                  fail=fails[0] if fails else "")
            if state["next"] == "escalate":
                state["outcome"] = f"escalated: {why}"
        elif step == "review":
            prompt = ("Review this diff against the contract.\n\n```diff\n"
                      + unified_diff(workspace) + "```")
            run = runner(prompt, review_options(workspace), say=say)           # MODEL WORK
            runs.append(run)
            state["review_rounds"] += 1
            state["review"] = run.text
            verdict = review_verdict(run.text)                                 # CODE WORK
            say(f"Stage 4 REVIEW: {verdict}")
            state["next"], why = after_review(state)
            if state["next"] == "implement":
                state["failures"] = "The reviewer blocked the change:\n" + run.text[:1500]
            if state["next"] == "escalate":
                state["outcome"] = f"escalated: {why}"
            say(f"Stage 4 ROUTER after review -> {state['next']}  ({why})")
            trace(workspace, "review", run, passed=verdict == "APPROVE")
        elif step == "open_pr":
            wrote = open_pr(state, workspace, contract)                         # CODE WORK
            state.update(next="human_gate", pr=pr_path(workspace).name)
            say(f"Stage 4 OPEN_PR: {'wrote' if wrote else 'already open, skipped'} .issuebot/{state['pr']}")
            trace(workspace, "open_pr", passed=True, wrote=wrote)
        elif step == "human_gate":
            state["approved"] = human_gate(state, ask)                         # A PERSON
            state.update(next="done", outcome="merged" if state["approved"] else "held")
            say(f"Stage 4 HUMAN GATE: {'approved: a person merges it' if state['approved'] else 'held: run again with --resume'}")
            if not state["approved"]:
                state["next"] = "human_gate"   # resume comes back to the same question
                save_state(workspace, state)
                trace(workspace, "human_gate", passed=False)
                break
            trace(workspace, "human_gate", passed=True)
        save_state(workspace, state)                                           # checkpoint
    if state["next"] == "escalate":
        save_state(workspace, state)
        say(f"\nESCALATE: {state['outcome']}. A person picks this up; nothing was opened.")
    state["_runs"] = runs  # handed back for print_cost(); not saved to state.json
    return state


# ============================================================================
# Stage 5: TRIGGER + WEEKLY LOOP                             Page: Fig. 6.7
# A trigger starts IssueBot without a person typing a command: here, an
# issue getting the "issuebot" label from a collaborator. The weekly loop
# reads the last week of trace lines, counts failures by cause, and asks
# the model for ONE harness change for the top cause. A person merges it.
# ============================================================================

TRIGGER_LABEL = "issuebot"


def should_start(event, collaborators):
    """TRIGGER, CODE WORK: start only for "labeled issuebot" by a collaborator.

    `event` is a small dict shaped like GitHub's issue event:
    {"action": "labeled", "label": "issuebot", "sender": "maria"}.
    Issue text is untrusted, and so is who labels it; code checks both.
    """
    return (event.get("action") == "labeled"
            and event.get("label") == TRIGGER_LABEL
            and event.get("sender") in collaborators)


# How a trace line's failure text maps to a cause. The first match wins.
CAUSE_RULES = [
    ("outside the contract", "scope creep: changed a file outside the contract"),
    ("rewrote an existing test", "tried to rewrite an old test"),
    ("does not reproduce the bug", "new test does not reproduce the bug"),
    ("contract rejected", "contract rejected"),
    ("LINT", "lint errors left in the code"),
    ("BLOCKING", "reviewer blocked the change"),
    ("FAILED", "tests still failing"),
    ("stalled", "stalled"),
]


def cause_of(fail_text):
    """Return the cause name for one failure text, or "other"."""
    for needle, cause in CAUSE_RULES:
        if needle in fail_text:
            return cause
    return "other"


def group_failures(trace_lines):
    """Count failed steps by cause. Returns (Counter, {cause: [example lines]}).

    CODE WORK: grouping and counting have one right answer, so code does them.
    Only the next part, proposing a fix for the top cause, needs judgment.
    """
    counts, examples = Counter(), {}
    for line in trace_lines:
        if line.get("passed") is False and line.get("fail"):
            cause = cause_of(line["fail"])
            counts[cause] += 1
            examples.setdefault(cause, []).append(line)
    return counts, examples


def weekly_prompt(cause, examples):
    """PROMPT: the weekly improvement task for the model, built from counted facts."""
    evidence = "\n".join(json.dumps(line) for line in examples[:5])
    return f"""Last week's top failure cause for IssueBot was: {cause}
Evidence (trace lines):
{evidence}

Propose ONE harness change that would stop this cause: a lint rule, a hook,
a CLAUDE.md line or a tool change. Prefer a check over a sentence.
Show which trace lines it would have caught. Do not merge anything."""
