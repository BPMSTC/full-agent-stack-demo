"""Which layer is broken? The five parts of debugging an agent, in code (Unit 7).

Debugging by layer means: find the symptom in the evidence, name the
layer that symptom belongs to, check the outer layers first, fix that
layer with a check (not a sentence), and replay the same case to prove
the symptom is gone. The banners below use the page's names and figure
numbers, so every block of code matches one section of the lesson page.

    Part 1  SYMPTOM      what the evidence shows: trace lines, the real diff, files on disk
    Part 2  LAYER        which layer that symptom belongs to (SYMPTOM_TABLE)
    Part 3  OUTER FIRST  graph, loop, harness, context, prompt: check in that order
    Part 4  FIX          the smallest change in that layer, as a check the model can't skip
    Part 5  REPLAY       run the same case again: the symptom is gone, and nothing new broke

Everything in this file is CODE WORK. The broken cases run IssueBot with
the scripted stand-in model (standin.py), so they cost nothing and fail
the same way every time. Demo step 4 is the one place a real model is
asked to diagnose, and code checks its answer.
"""

# --- Imports ----------------------------------------------------------------
import json                     # read trace lines and the contract
from dataclasses import dataclass, replace   # a symptom record; copies of the HARNESS switches
from pathlib import Path        # file paths

import common                   # workspace, tests, changed files
import issuebot                 # IssueBot, with its HARNESS switches
from standin import StandInRunner

# The most one issue may cost before "runaway budget" counts as a symptom.
COST_CAP_USD = 0.60


# ============================================================================
# The broken cases                                            Page: Table 7.1
# Each case is IssueBot with one or more HARNESS switches turned OFF, run
# with one stand-in scenario. "crash_after" pretends the run crashed right
# after that step, and the case then resumes.
# ============================================================================

CASES = {
    "A": {"title": "Same failure, six rounds", "scenario": "partial_fix",
          "faults": {"stop_hook": False, "exact_feedback": False, "stall_exit": False, "max_fix": 6}},
    "B": {"title": "Green tests, bug still there", "scenario": "weak_test",
          "faults": {"test_first_proof": False}},
    "C": {"title": "A PR that also changes README.md", "scenario": "scope_creep",
          "faults": {"diff_check": False}},
    "D": {"title": "Two PRs after a crash", "scenario": "normal",
          "faults": {"pr_check": False}, "crash_after": "open_pr"},
    "E": {"title": "Lowercase fixed, spaces still broken", "scenario": "misread",
          "faults": {}},
    # F has two broken layers at once, to practice Part 3 (outer first).
    "F": {"title": "Two PRs, and both change README.md", "scenario": "scope_creep",
          "faults": {"diff_check": False, "pr_check": False}, "crash_after": "open_pr"},
}


def run_case(name, fixes=(), say=print):
    """Run one broken case with the stand-in. Returns (state, evidence, symptoms).

    Arguments:
        name:  a key of CASES
        fixes: names of FIXES to apply on top of the case's faults (Part 4)
        say:   where to print IssueBot's own output (pass a no-op to keep it quiet)
    """
    case = CASES[name]
    switches = dict(case["faults"])
    for fix in fixes:
        switches.update(FIXES[fix]["switches"])        # a fix turns its switches back ON
    issuebot.HARNESS = replace(issuebot.Harness(), **switches)
    issuebot.HOOK_LOG = say                            # hook messages go where IssueBot's output goes
    workspace = common.fresh_workspace()
    runner = StandInRunner(case["scenario"])
    try:
        state = issuebot.run_graph(workspace, runner=runner, ask=lambda q: "y", say=say,
                                   crash_after=case.get("crash_after"))
    except issuebot.Crash as crash:
        say(f"\n*** {crash}. Resuming from state.json ***")
        state = issuebot.run_graph(workspace, runner=runner, ask=lambda q: "y", say=say, resume=True)
    issuebot.HARNESS = issuebot.Harness()              # put the defaults back
    issuebot.HOOK_LOG = print
    evidence = collect(workspace, state)
    return state, evidence, symptoms(evidence)


# ============================================================================
# Part 1: SYMPTOM                                             Page: Fig. 7.3
# A symptom is what the evidence shows went wrong, in words you can check:
# a trace line, a file on disk, a number. Never the agent's own summary.
# Each detector below reads the evidence and returns the line that proves it.
# ============================================================================

@dataclass
class Symptom:
    """One symptom found in the evidence, with the line that proves it."""
    name: str       # a key of SYMPTOM_TABLE, such as "spinning"
    evidence: str   # the exact fact that shows it: a trace line, a file name, a count


def collect(workspace, state):
    """Gather the evidence a run left behind. Returns a dict.

    CODE WORK: every item comes from a file on disk or the state, never from
    what the agent said it did.
    """
    ws = Path(workspace)
    trace_file = ws / issuebot.TRACE_PATH
    traces = [json.loads(line) for line in trace_file.read_text(encoding="utf-8").splitlines()] \
        if trace_file.exists() else []
    contract_file = ws / issuebot.CONTRACT_PATH
    contract = json.loads(contract_file.read_text(encoding="utf-8")) if contract_file.exists() else {}
    test_first = contract.get("test_first", "")
    return {
        "traces": traces,
        "outcome": state.get("outcome"),
        "changed": common.changed_files(common.SAMPLE_PROJECT, ws),
        "contract_files": contract.get("files_to_change", []) + ([test_first] if test_first else []),
        "done_when": contract.get("done_when", []),
        "criteria": issuebot.issue_criteria(issuebot.issue_path(ws)),
        "prs": sorted(p.name for p in (ws / ".issuebot").glob("PR-*.md")),
        # Does the new test pass on the ORIGINAL code? If yes, it proves nothing.
        "test_passes_on_old_code": bool(test_first) and (ws / test_first).exists()
                                   and not issuebot.test_first_fails_on_original(test_first, ws),
    }


def symptoms(evidence):
    """Run every detector on the evidence. Returns a list of Symptom, in table order."""
    found = []
    traces = evidence["traces"]
    verifies = [t for t in traces if t["step"] == "verify"]
    shipped = evidence["outcome"] == "merged"

    # premature done: the agent said it was done, and the next verify found failing tests.
    for i, line in enumerate(traces):
        if line["step"] == "implement" and i + 1 < len(traces):
            nxt = traces[i + 1]
            if nxt["step"] == "verify" and not nxt["passed"] and nxt.get("fail", "").startswith("FAILED"):
                found.append(Symptom("premature_done",
                                     f'implement said "{line.get("said", "")}"; next verify: {nxt["fail"]}'))
                break

    # spinning: the same failure line three verify rounds in a row.
    for i in range(len(verifies) - 2):
        a, b, c = verifies[i:i + 3]
        if not a["passed"] and a.get("fail") and a.get("fail") == b.get("fail") == c.get("fail"):
            found.append(Symptom("spinning", f'rounds {a["attempt"]}-{c["attempt"]}: {a["fail"]}'))
            break

    # runaway budget: one issue cost more than the cap.
    usd = round(sum(t.get("usd", 0) for t in traces), 2)
    if usd > COST_CAP_USD:
        found.append(Symptom("runaway_budget", f"${usd:.2f} for one issue (cap ${COST_CAP_USD:.2f}), "
                                               f"{len(verifies)} verify rounds"))

    # weak test: it shipped, and the new test passes on the old code too.
    if shipped and evidence["test_passes_on_old_code"]:
        found.append(Symptom("weak_test", f"{evidence['contract_files'][-1]} passes on the original "
                                          "cart.py, so it never tested the bug"))

    # scope creep: it shipped with a file the contract didn't list.
    extra = [f for f in evidence["changed"] if f not in evidence["contract_files"]]
    if shipped and extra:
        found.append(Symptom("scope_creep", f"shipped a change to {', '.join(extra)}, "
                                            f"not in the contract {evidence['contract_files']}"))

    # duplicate side effect: more than one PR file for one issue.
    if len(evidence["prs"]) > 1:
        writes = sum(1 for t in traces if t["step"] == "open_pr" and t.get("wrote"))
        found.append(Symptom("duplicate_pr", f"{len(evidence['prs'])} PR files {evidence['prs']}; "
                                             f"open_pr wrote {writes} times"))

    # misread: the contract was accepted with fewer items than the issue's acceptance criteria.
    accepted = any(t["step"] == "plan" and t.get("passed") for t in traces)
    if accepted and len(evidence["done_when"]) < len(evidence["criteria"]):
        found.append(Symptom("misread", f"done_when has {len(evidence['done_when'])} items; "
                                        f"ISSUE.md has {len(evidence['criteria'])} acceptance criteria"))
    return found


# ============================================================================
# Part 2: LAYER                                               Page: Fig. 7.4
# The layer is the part of the stack whose job it was to prevent the
# symptom. SYMPTOM_TABLE gives each symptom its layer and its first fix.
# ============================================================================

SYMPTOM_TABLE = {
    # name:            (layer,     what you see,                             first fix)
    "premature_done": ("LOOP",    "says done, tests fail",                  "a check the model doesn't control"),
    "spinning":       ("LOOP",    "same error, same fix, round after round", "exact feedback and a stall exit"),
    "runaway_budget": ("LOOP",    "one small issue, a big bill",             "a budget exit"),
    "weak_test":      ("LOOP",    "tests pass, the bug is still there",      "prove the new test fails on the old code"),
    "scope_creep":    ("HARNESS", "edits files it shouldn't touch",          "check the real diff against the contract"),
    "duplicate_pr":   ("GRAPH",   "a duplicate PR after a resume",           "check before create"),
    "misread":        ("PROMPT",  "misreads the instruction",                "check the contract against the issue"),
}


def layer_of(symptom):
    """Return the layer for one Symptom, from the table."""
    return SYMPTOM_TABLE[symptom.name][0]


# ============================================================================
# Part 3: OUTER FIRST                                         Page: Fig. 7.5
# Check the outer layers first: graph, then loop, then harness, then
# context, then prompt. An outer layer can hide or cause an inner symptom;
# if verification never runs, no prompt edit will help.
# ============================================================================

LAYER_ORDER = ["GRAPH", "LOOP", "HARNESS", "CONTEXT", "PROMPT"]


def triage(found):
    """Sort symptoms outer layer first (then in table order). Returns the sorted list.

    CODE WORK: the order is a rule, so code applies it the same way every time.
    The first item is the one to fix first.
    """
    names = list(SYMPTOM_TABLE)
    return sorted(found, key=lambda s: (LAYER_ORDER.index(layer_of(s)), names.index(s.name)))


# ============================================================================
# Part 4: FIX                                                 Page: Fig. 7.6
# A fix is the smallest change in the broken layer that makes the symptom
# impossible, written as a check the model can't skip. Here each fix turns
# one or two HARNESS switches back on; in a real project it is the hook,
# the verify rule or the stop rule those switches stand for.
# ============================================================================

FIXES = {
    "premature_done": {"switches": {"stop_hook": True},
                       "check": "require_green() runs the tests when the agent says it is done"},
    "spinning":       {"switches": {"exact_feedback": True, "stall_exit": True},
                       "check": "verify's exact failure lines go into the next round; stalled() can stop it"},
    "runaway_budget": {"switches": {"max_fix": 4},
                       "check": "the fix loop stops after 4 rounds"},
    "weak_test":      {"switches": {"test_first_proof": True},
                       "check": "test_first_fails_on_original() runs the new test on the old code"},
    "scope_creep":    {"switches": {"diff_check": True},
                       "check": "verify() compares the real diff with the contract's files"},
    "duplicate_pr":   {"switches": {"pr_check": True},
                       "check": "open_pr() looks for an open PR before it writes one"},
    "misread":        {"switches": {"contract_matches_issue": True},
                       "check": "check_contract() compares done_when with the issue's criteria"},
}


# ============================================================================
# Part 5: REPLAY                                              Page: Fig. 7.7
# A replay runs the same case again with the fix in place. The fix counts
# only if the symptom is gone AND no new symptom appeared. Then the case
# becomes a test, so the symptom can't come back unnoticed.
# ============================================================================

def compare(before, after):
    """Compare two symptom lists. Returns (gone, still_there, new) as lists of names."""
    b = {s.name for s in before}
    a = {s.name for s in after}
    return sorted(b - a), sorted(b & a), sorted(a - b)


def replay(name, fixes, say=None):
    """Run case `name` before and after `fixes`. Returns a dict with both runs and the comparison."""
    quiet = say or (lambda *args: None)
    s1, e1, before = run_case(name, (), say=quiet)
    s2, e2, after = run_case(name, fixes, say=quiet)
    gone, still, new = compare(before, after)
    return {"before": before, "after": after, "gone": gone, "still": still, "new": new,
            "usd_before": round(sum(t.get("usd", 0) for t in e1["traces"]), 2),
            "usd_after": round(sum(t.get("usd", 0) for t in e2["traces"]), 2),
            "outcome_before": s1["outcome"], "outcome_after": s2["outcome"]}


# ============================================================================
# The model as a second opinion (demo step 4)                 Page: Fig. 7.8
# Reading a messy transcript and naming the symptom is judgment, so a model
# can help. Checking its answer is not: code confirms the symptom is in the
# table, the layer matches the table, and the evidence line is really there.
# ============================================================================

DIAGNOSE_ROLE = """ROLE: diagnostician
You read the output of one failed agent run and name what went wrong. You never edit files."""


def diagnose_task(transcript):
    """PROMPT: the diagnosis task, with the symptom list and the raw transcript."""
    menu = "\n".join(f'- "{name}": {row[1]}' for name, row in SYMPTOM_TABLE.items())
    return f"""Below is the output of one IssueBot run that went wrong.
Pick the ONE symptom from this list that best explains it:
{menu}

Answer with one JSON object and nothing else:
{{"symptom": one name from the list,
  "layer": one of GRAPH, LOOP, HARNESS, CONTEXT, PROMPT,
  "evidence": one line copied exactly from the output that proves it,
  "first_fix": one sentence}}

OUTPUT:
{transcript}"""


def check_diagnosis(answer, transcript, found):
    """Check the model's diagnosis with code. Returns a list of (check, passed, detail).

    The model's answer is a claim. Each check has one right answer.
    """
    checks = []
    if not isinstance(answer, dict):
        return [("answer is a JSON object", False, "no JSON object in the reply")]
    name = answer.get("symptom")
    in_table = name in SYMPTOM_TABLE
    checks.append(("symptom is in the table", in_table, str(name)))
    if in_table:
        want = SYMPTOM_TABLE[name][0]
        checks.append(("layer matches the table", answer.get("layer") == want,
                       f"model said {answer.get('layer')}, table says {want}"))
    evidence = str(answer.get("evidence", "")).strip()
    checks.append(("evidence line is in the output", bool(evidence) and evidence in transcript,
                   evidence[:70]))
    detected = {s.name for s in found}
    checks.append(("a detector found the same symptom", name in detected,
                   f"detectors found: {', '.join(sorted(detected)) or 'none'}"))
    return checks
