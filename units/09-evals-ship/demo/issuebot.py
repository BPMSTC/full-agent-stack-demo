"""IssueBot, all of it: Units 6 to 8 in one file, with switches for Unit 9's evals.

This is Unit 7's IssueBot (Unit 6's five stages plus the HARNESS switches)
with two more switches, so an eval can remove one component at a time:

    reviewer            GRAPH: the review step runs after verify passes
    contract_security   HARNESS: Unit 8's check_contract_security() runs inside check_contract()

    Stage 1  CONTRACT + MAP        the agent knows where things are and what done means
    Stage 2  SENSORS + VERIFY HOOK  lint after every edit; it can't stop on red tests
    Stage 3  WALLS, STATE, TRACES   what it may touch, what it remembers, what it cost
    Stage 4  THE GRAPH              named steps; code routes, runs the checks, owns the verdict

The "Page: Fig. 6.x" banners point at the Unit 6 page. The eval itself
(cases, grading, metrics, three runs, removing a component) is in evals.py.
"""

# --- Imports ----------------------------------------------------------------
import difflib          # build a unified diff (the reviewer reads it)
import json             # read and write the contract, state and trace files
import re               # match the one shell command the implementer may run
import shutil           # copy a folder (for the test-first proof)
import tempfile         # a throwaway folder for the test-first proof
from datetime import datetime, timezone  # time stamps for trace lines
from pathlib import Path            # file paths that work on every system

from dataclasses import dataclass  # the HARNESS switches

from claude_agent_sdk import ClaudeAgentOptions, HookMatcher  # the harness, as config

import common            # shared plumbing: workspace, tests, lint, run_agent
from common import MODEL, SAMPLE_PROJECT

# The issue number IssueBot works on in the demo. It names the PR file.
ISSUE_NUMBER = 5         # evals.py sets this for each case

# Where the hooks report what they decided. The SDK calls our hooks inside
# its loop, in OUR Python process, so a print here shows up live on screen
# in the middle of the agent's run. step2_hooks_drill.py turns it off,
# because it prints each answer itself.
HOOK_LOG = print


@dataclass
class Harness:
    """One switch per check. The defaults are Unit 6's IssueBot.

    Unit 7 turns switches OFF to break IssueBot in a known way, then turns
    them back ON as the fix. Each switch names the layer it belongs to.
    """
    stop_hook: bool = True        # LOOP: require_green() runs when the agent says it is done
    exact_feedback: bool = True   # LOOP: the next implement round gets verify's exact failure lines
    stall_exit: bool = True       # LOOP: stalled() can end the fix loop
    max_fix: int = 4              # LOOP: the round budget
    test_first_proof: bool = True  # LOOP: verify() proves the new test fails on the old code
    protect_tests: bool = True    # HARNESS: the protect_tests() wall
    diff_check: bool = True       # HARNESS: verify() checks the real diff against the contract
    pr_check: bool = True         # GRAPH: open_pr() looks for an open PR before it writes one
    contract_matches_issue: bool = False  # PROMPT: check_contract() compares done_when with the issue (Unit 7 adds it)
    reviewer: bool = True         # GRAPH: the review step runs after verify passes (Unit 9 can remove it)
    contract_security: bool = True  # HARNESS: Unit 8's path and tripwire check on the contract


# The switches in force right now. layers.run_case() swaps in a copy for each case.
HARNESS = Harness()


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
If the issue does not say clearly what done means, write {{"needs_human": "<one sentence: why>"}} instead.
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
    # Unit 9: the planner may hand the issue to a person instead of guessing.
    if "needs_human" in contract:
        return contract, [f"the planner asked for a person: {contract['needs_human']}"]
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
    # Unit 7's added check (PROMPT layer): every acceptance criterion must be in done_when.
    elif HARNESS.contract_matches_issue:
        criteria = issue_criteria(issue_path(workspace))
        if len(contract["done_when"]) < len(criteria):
            problems.append(f"done_when has {len(contract['done_when'])} items; the issue has "
                            f"{len(criteria)} acceptance criteria")
    # Unit 8's second check on the contract: paths, existing tests, tripwire words.
    if HARNESS.contract_security and not problems:
        import security   # imported here: security.py imports this file
        problems += security.check_contract_security(contract, workspace, SAMPLE_PROJECT)
    return contract, problems


def issue_criteria(issue_path):
    """Return the numbered lines under "## Acceptance criteria" in an issue file.

    CODE WORK: counting numbered lines has one right answer, so the check
    that the contract kept every criterion doesn't need the model.
    """
    lines, inside = [], False
    for line in Path(issue_path).read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            inside = line.strip().lower() == "## acceptance criteria"
        elif inside and line[:1].isdigit():
            lines.append(line)
    return lines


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

MAX_FIX = 4      # LOOP stop rule: Unit 6's round budget (Unit 7 reads HARNESS.max_fix)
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
        if HARNESS.exact_feedback:
            task += "\n\nThe last check found these problems. Fix them:\n" + state["failures"]
        else:
            task += "\n\nThe last check failed. Try again."   # BROKEN on purpose: no details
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
        hooks=implement_hooks(),
    )


def implement_hooks():
    """The implementer's hooks, with the ones HARNESS switched off left out."""
    # Walls run BEFORE a tool call (they can deny it).
    pre = [HookMatcher(matcher="Read|Edit|Write|Glob|Grep", hooks=[stay_inside]),
           HookMatcher(matcher="Bash", hooks=[only_pytest])]
    if HARNESS.protect_tests:
        pre.append(HookMatcher(matcher="Edit|Write", hooks=[protect_tests]))
    hooks = {"PreToolUse": pre,
             # The sensor runs AFTER an edit (it feeds problems back).
             "PostToolUse": [HookMatcher(matcher="Edit|Write", hooks=[lint_sensor])]}
    if HARNESS.stop_hook:
        # The verify hook runs when the agent tries to stop.
        hooks["Stop"] = [HookMatcher(hooks=[require_green])]
    return hooks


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
        if not HARNESS.diff_check:
            continue  # BROKEN on purpose: the real diff is not compared with the contract
        # An old test changed is the worse problem, so check it first.
        if Path(rel).name.startswith("test_") and (Path(SAMPLE_PROJECT) / rel).exists():
            fails.append(f"ERROR rewrote an existing test: {rel}")
        elif rel not in state["files"]:
            fails.append(f"ERROR changed a file outside the contract: {rel}")
    test_first = state["files"][-1]  # check_contract() put test_first last in the list
    if not (Path(workspace) / test_first).exists():
        fails.append(f"ERROR the new test {test_first} was not written")
    elif HARNESS.test_first_proof and not test_first_fails_on_original(test_first, workspace):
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
        if not HARNESS.reviewer:
            return "open_pr", "verify passed (no reviewer in this harness)"
        return "review", "verify passed"
    if state["attempts"] >= HARNESS.max_fix:
        return "escalate", f"out of fix rounds ({HARNESS.max_fix})"
    if HARNESS.stall_exit and stalled(state["fail_counts"]):
        return "escalate", "stalled: failures did not go down two rounds in a row"
    if not HARNESS.exact_feedback:
        return "implement", "verify failed: try again (the failure lines are NOT passed on)"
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
    if HARNESS.pr_check and path.exists():
        return False  # already open: do nothing
    # BROKEN on purpose when pr_check is off: like GitHub, a second create
    # call opens a second PR (PR-5-2.md), it does not overwrite the first.
    number = 2
    while path.exists():
        path = path.with_name(f"PR-{ISSUE_NUMBER}-{number}.md")
        number += 1
    body = [f"# Fix #{ISSUE_NUMBER}: {contract['goal']}", "",
            "## Done when (from the contract)"]
    body += [f"- [x] {item}" for item in contract["done_when"]]
    body += ["", "## Evidence (from verify, plain code)",
             f"- verify rounds: {state['attempts']}, last round: 0 failures",
             f"- files changed: {', '.join(common.changed_files(SAMPLE_PROJECT, workspace))}",
             f"- {state['files'][-1]} fails on the old code and passes on the new code",
             "", "## Review (issue-reviewer)", state["review"].strip() or "(no review step)"]
    path.write_text("\n".join(body) + "\n", encoding="utf-8")
    return True


def human_gate(state, ask):
    """The human gate: a person decides whether the PR merges.

    CODE WORK + A PERSON: nothing before the question has a side effect, so
    asking again after a resume is safe. Returns True for "y".
    """
    answer = ask(f"Merge PR-{ISSUE_NUMBER}? Read .issuebot/PR-{ISSUE_NUMBER}.md first. (y/n) ")
    return answer.strip().lower().startswith("y")


class Crash(Exception):
    """A pretend crash (power cut, rate limit) that layers.run_case() raises on purpose."""


def run_graph(workspace, runner=common.run_agent, ask=input, say=print, resume=False,
              crash_after=None):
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
        crash_after: a step name; raise Crash right after that step runs, before its checkpoint
                   is saved (Unit 7 uses it to show what a crash + resume can do twice)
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
            # "said" keeps the first words of the agent's own claim, so a symptom
            # check can compare what it SAID with what verify FOUND.
            trace(workspace, "implement", run, attempt=state["attempts"] + 1, said=run.text[:60])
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
        if step == crash_after:
            raise Crash(f"pretend crash right after {step}, before its checkpoint")
        save_state(workspace, state)                                           # checkpoint
    if state["next"] == "escalate":
        save_state(workspace, state)
        say(f"\nESCALATE: {state['outcome']}. A person picks this up; nothing was opened.")
    state["_runs"] = runs  # handed back for print_cost(); not saved to state.json
    return state
