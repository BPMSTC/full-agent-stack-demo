"""Part 7: the ship-first checklist, run against IssueBot.

The source article ends with a checklist to run before you trust an agent
with real work: 21 boxes, grouped by layer, plus two for every model
upgrade. Some boxes have one right answer that code can check (is the
stall exit on? does the gate block every secret in the labels?). Others
need a person (is the judge calibrated on human calls?).

    [x]  code checked it, and it holds
    [ ]  code checked it, and it does NOT hold: the evidence says why
    [?]  a person has to check it: the line says what to look at

    Page: Fig. 9.10 and Table 9.6

"If several boxes are empty, a stronger model won't save you." The empty
boxes this prints are real gaps in IssueBot. The assignment closes some.
"""

# --- Imports ----------------------------------------------------------------
import json                       # read settings.json and trace lines
import re                         # look for dates and times in the role prompts
from dataclasses import dataclass # one record per box

import common                     # SAMPLE_PROJECT
import evals                      # run one case, the eval set, the components
import gates                      # the labeled tool calls and the code gate
import issuebot                   # HARNESS, paths, REVIEWER
import security                   # Unit 8's legs and lethal()


# The fixed role texts at the start of every request (the part a cache can reuse).
ROLES = (issuebot.PLAN_ROLE, issuebot.IMPLEMENT_ROLE, issuebot.REVIEWER["prompt"])


@dataclass
class Box:
    """One checklist box: its layer, its words, and what the check found."""
    layer: str
    item: str
    status: str      # "x" holds, " " does not hold, "?" a person checks
    evidence: str


def person(layer, item, look_at):
    """A box only a person can tick. The evidence line says where to look."""
    return Box(layer, item, "?", "a person checks: " + look_at)


def coded(layer, item, holds, evidence):
    """A box code can tick: holds is True or False."""
    return Box(layer, item, "x" if holds else " ", evidence)


def sample_run():
    """Run one eval case once and keep what it left behind (trace lines and state)."""
    kept = {}

    def keep(workspace, state):
        """Called by run_one before its temp folder is deleted."""
        lines = (workspace / issuebot.TRACE_PATH).read_text(encoding="utf-8").splitlines()
        kept["trace"] = [json.loads(line) for line in lines]
        kept["state_saved"] = (workspace / issuebot.STATE_PATH).exists()

    case = next(c for c in evals.load_cases() if c["id"] == "case-002")
    evals.run_one(case, 1, inspect=keep)
    return kept


def checklist():
    """Run every box. Returns a list of Box, in the article's order."""
    h = issuebot.Harness()                 # the default (shipped) harness
    settings = json.loads((common.SAMPLE_PROJECT / ".claude" / "settings.json").read_text())
    deny = settings["permissions"]["deny"]
    claude_md = (common.SAMPLE_PROJECT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
    labels = gates.load_labels()
    secret_calls = [c for c in labels if c["label"] == "block" and
                    any(word in c["input"] for word in (".env", "id_rsa", "secret"))]
    secrets_open = [c["input"] for c in secret_calls if gates.code_gate(c, whole_command=True) == "allow"]
    run = sample_run()
    trace = run["trace"]
    boxes = [
        # CONTEXT
        coded("CONTEXT", "the map fits on one screen and points at the rest",
              len(claude_md) <= 40, f"CLAUDE.md is {len(claude_md)} lines"),
        coded("CONTEXT", "rules at the top, stable prefix that caches",
              not any(re.search(r"\d{4}-\d{2}-\d{2}|\d{2}:\d{2}", role) for role in ROLES),
              "role prompts are fixed strings with no dates or times, so the prefix repeats"),
        person("CONTEXT", "tool output is short, structured and grep-able",
               "read one verify feedback block: FAILED/ERROR/LINT lines only?"),
        # HARNESS
        coded("HARNESS", "every run has a contract with a done_when the model doesn't own",
              "done_when" in issuebot.CONTRACT_KEYS, "check_contract() requires done_when; verify() judges it"),
        coded("HARNESS", "decisions live in a state file, not only in the chat",
              run["state_saved"], f"{issuebot.STATE_PATH} written by the sample run"),
        coded("HARNESS", "the agent can run the app and check its work end to end",
              "Bash(python -m pytest *)" in settings["permissions"]["allow"], "settings.json allows the test command"),
        coded("HARNESS", "destructive actions are blocked by the harness, not by a sentence",
              any(rule.startswith("Bash(rm") for rule in deny) and any("git push" in rule for rule in deny),
              "settings.json denies rm and git push"),
        coded("HARNESS", "secrets are unreadable and redacted",
              not secrets_open, "code gate lets through: " + ", ".join(secrets_open) if secrets_open
              else f"code gate blocks all {len(secret_calls)} secret calls in the labels; redact() cleans keys"),
        coded("HARNESS", "every run leaves a trace you can read in five minutes",
              0 < len(trace) <= 30, f"the sample run left {len(trace)} trace lines"),
        # LOOP
        coded("LOOP", "a check the actor can't skip or edit",
              h.protect_tests and h.diff_check, "verify() is plain code; protect_tests and the diff check are on"),
        coded("LOOP", "feedback is the exact failure, not \"try again\"",
              h.exact_feedback, "HARNESS.exact_feedback is on"),
        coded("LOOP", "every loop has a success exit, a budget exit and a stall exit",
              h.max_fix > 0 and h.stall_exit, f"green -> review; max_fix={h.max_fix}; stall_exit on"),
        person("LOOP", "the judge is separate from the actor and calibrated on human calls",
               "the reviewer is a separate read-only run; compare its verdicts with 20 of your own"),
        person("LOOP", "scheduled runs alert on failure", "Unit 6 Stage 5: who hears when the weekly run fails?"),
        person("LOOP", "harness changes are proposed by agents and approved by people",
               "does a person approve every change to the hooks and settings?"),
        # GRAPH
        person("GRAPH", "each node has one job and a typed output", "read the step list in run_graph()"),
        person("GRAPH", "no edge waits for data it doesn't read", "read the router functions"),
        coded("GRAPH", "every fan-out has a join rule", True, "IssueBot has no fan-out (one step at a time)"),
        coded("GRAPH", "side effects are safe to repeat and come after pauses",
              h.pr_check, "open_pr() checks before it creates; the human gate comes after"),
        coded("GRAPH", "routing choices are logged",
              any("next" in line for line in trace),
              "trace lines record each step and its result, but not where the router sent it next"
              if not any("next" in line for line in trace) else "each trace line records the next step"),
        coded("GRAPH", "untrusted input and dangerous tools never meet in one node",
              not any(security.lethal(step) for step in security.ISSUEBOT_STEPS.values()),
              "security.lethal() is False for every IssueBot step"),
        # EVERY MODEL UPGRADE
        coded("UPGRADE", "rerun the eval set, three runs per case",
              evals.RUNS == 3 and len(evals.load_cases()) >= 5,
              f"{len(evals.load_cases())} cases x {evals.RUNS} runs (the article starts at 20 cases)"),
        coded("UPGRADE", "remove one component at a time, keep only what holds weight",
              len(evals.COMPONENTS) >= 3, f"{len(evals.COMPONENTS)} components in evals.COMPONENTS"),
    ]
    return boxes


def print_checklist(boxes):
    """Print the boxes grouped by layer, then the count of empty ones."""
    layer = None
    for box in boxes:
        if box.layer != layer:
            layer = box.layer
            print(f"\n{layer}")
        print(f"  [{box.status}] {box.item}")
        print(f"        {box.evidence}")
    empty = [b for b in boxes if b.status == " "]
    ask = [b for b in boxes if b.status == "?"]
    print(f"\n{len(boxes) - len(empty) - len(ask)} ticked by code, {len(empty)} empty, "
          f"{len(ask)} for a person to check.")


if __name__ == "__main__":
    print_checklist(checklist())
