"""The loop's parts: evidence, feedback, state and stop rules.

A loop is four moves: produce, check, correct, repeat. The model only does
"produce". Everything in this file is the other three, and all of it is
deterministic code:

  EVIDENCE   run_judge()       runs the tests and turns the result into facts
  FEEDBACK   build_feedback()  FAILED / EXPECTED / SAW / FENCE / DEAD ENDS
  STATE      describe_change() what an attempt changed, so it can become a dead end
  STOP RULE  decide_exit()     SUCCESS, BUDGET or STALL. Never "the model says done"
  WALL       fingerprint()     proves the judge's files did not change

MODEL WORK vs CODE WORK
  Nothing in this file calls the model. If the model could change any of
  these parts (the tests, the feedback, the stop rule), it could "win"
  without doing the work. So none of them are in its reach.

This file is imported by the step scripts; it does nothing if you run it.
"""

# --- Imports ----------------------------------------------------------------
import ast             # read Python code as a tree, to see which functions changed
import hashlib         # make a fingerprint (SHA-256 hash) of the test files
import os              # copy the environment, to set the terminal width for pytest
import re              # pull EXPECTED and SAW out of an assertion message
import subprocess      # run pytest as a separate program
import sys             # find the Python that is running this script
from pathlib import Path  # file paths that work on any OS

# The only file the agent may change. This is the FENCE in the feedback, and
# the step 3 loop writes nothing else, whatever the model replies.
FENCE = "cart.py"


# =============================================================================
# EVIDENCE: what the judge says, as facts the loop can use
# =============================================================================

def run_judge(project):
    """Run the test suite. Return (passed, failures, counts).

    failures is a list of dicts, one per failing test:
        {"test": "test_ten_percent_coupon", "expected": "45.0", "saw": "5.0", "message": "..."}
    counts is {"passed": n, "failed": n}.

    This is the STRONGEST kind of evidence: a deterministic test exits with a
    code. It cannot be talked into a different answer.
    """
    result = subprocess.run(
        # -q = quiet; -rf = one "FAILED name - message" line per failure;
        # --tb=no = no tracebacks (we only need the messages);
        # -p no:cacheprovider = don't write a .pytest_cache folder.
        [sys.executable, "-m", "pytest", "-q", "-rf", "--tb=no", "-p", "no:cacheprovider"],
        cwd=project, capture_output=True, text=True, timeout=60,
        # Pretend the terminal is very wide, so pytest never cuts a message short.
        env={**os.environ, "COLUMNS": "400"},
    )
    output = result.stdout + result.stderr

    failures = []
    for line in output.splitlines():
        if not line.startswith("FAILED "):
            continue
        # "FAILED test_cart.py::test_x - assert 5.0 == 45.0" -> name and message.
        name, _, message = line[len("FAILED "):].partition(" - ")
        test = name.split("::")[-1]  # just the function name
        # An assertion "assert SAW == EXPECTED" tells us both sides.
        # (pytest writes the value the code produced on the left.)
        match = re.match(r"assert (.+?) == (.+)$", message.strip())
        failures.append({
            "test": test,
            "saw": match.group(1) if match else message.strip(),
            "expected": match.group(2) if match else "(see message)",
            "message": message.strip(),
        })

    # Counts from the last line, e.g. "3 failed, 2 passed in 0.02s".
    passed_n = re.search(r"(\d+) passed", output)
    failed_n = re.search(r"(\d+) failed", output)
    errors_n = re.search(r"(\d+) errors?", output)
    counts = {
        "passed": int(passed_n.group(1)) if passed_n else 0,
        # A file that will not even import counts as failing, so a syntax
        # error can never look like progress.
        "failed": (int(failed_n.group(1)) if failed_n else 0) + (int(errors_n.group(1)) if errors_n else 0),
    }
    if errors_n and not failures:
        failures.append({"test": "(collection)", "saw": "the tests could not run",
                         "expected": "cart.py imports without errors", "message": output.strip()[-300:]})
    return result.returncode == 0, failures, counts


def fingerprint(project):
    """Return one SHA-256 hash of every test file's bytes.

    WALL for the judge: the loop takes a fingerprint before round 1 and checks
    it after every round. If it ever changes, something edited the judge's
    inputs, and the run is void. (The fence already stops our loop from
    writing tests; this proves it.)
    """
    digest = hashlib.sha256()
    # sorted() so the files are always hashed in the same order.
    for path in sorted(project.glob("test_*.py")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


# =============================================================================
# FEEDBACK: turn a red light into a direction
# =============================================================================

VAGUE_FEEDBACK = "The tests failed. Try again."


def build_feedback(failures, dead_ends, fence=FENCE):
    """Build the feedback block the model reads at the start of the next round.

    FAILED     which test, by name
    EXPECTED   what the test wanted
    SAW        what the code produced
    FENCE      the only file it may change, so the next try stays small
    DEAD ENDS  what earlier rounds already tried, so round 3 can't quietly
               become round 1 again

    CODE WORK: every line comes from the judge's output or the loop's own
    records. Nothing here is the model's opinion.
    """
    lines = []
    for f in failures:
        lines.append(f"FAILED     {f['test']}")
        lines.append(f"EXPECTED   {f['expected']}")
        lines.append(f"SAW        {f['saw']}")
    lines.append(f"FENCE      {fence} only")
    if dead_ends:
        for d in dead_ends:
            lines.append(f"DEAD END   {d}")
    else:
        lines.append("DEAD ENDS  none yet")
    return "\n".join(lines)


# =============================================================================
# STATE: what each attempt changed, in words code can produce
# =============================================================================

def function_sources(code):
    """Map each top-level function name to its source text. {} if the code won't parse."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return {}
    # ast.get_source_segment() gives back the exact text of one function.
    return {node.name: ast.get_source_segment(code, node)
            for node in tree.body if isinstance(node, ast.FunctionDef)}


def describe_change(before, after, failing_before, failing_after):
    """Describe one attempt in one line, e.g.
    "round 2: changed subtotal -> failing 2 -> 1 (still failing: test_tax_is_a_percent)"

    CODE WORK: compare the two versions function by function. The model
    does not get to write its own history.
    """
    old, new = function_sources(before), function_sources(after)
    if not new:
        changed = "wrote code that does not parse"
    else:
        # A function counts as changed if it is new or its text differs.
        names = [n for n in new if old.get(n) != new[n]]
        changed = "changed " + ", ".join(names) if names else "changed nothing"
    still = ", ".join(sorted(failing_after)) or "none"
    return f"{changed} -> failing {len(failing_before)} -> {len(failing_after)} (still failing: {still})"


# =============================================================================
# STOP RULE: three honest exits
# =============================================================================

def decide_exit(history, round_no, tokens_used, max_rounds, token_budget, stall_rounds=2):
    """Return (exit_name, reason), or None to keep going.

    history is the list of failing-test counts after each round so far,
    e.g. [3, 1, 1]. The three honest exits, checked in this order:

      SUCCESS  the evidence says done: 0 failing tests
      STALL    the count did not shrink for `stall_rounds` rounds in a row
      BUDGET   out of rounds or out of tokens

    The dishonest exit, "the model says it's done", is not on the list.
    """
    if history and history[-1] == 0:
        return "SUCCESS", "the judge reports 0 failing tests"
    # Stall: look at the last stall_rounds + 1 counts. If none of the steps
    # between them went down, more rounds of the same are not helping.
    recent = history[-(stall_rounds + 1):]
    if len(recent) == stall_rounds + 1 and all(b >= a for a, b in zip(recent, recent[1:])):
        trail = " -> ".join(str(n) for n in recent)
        return "STALL", f"failing tests went {trail}: no progress in {stall_rounds} rounds"
    if round_no >= max_rounds:
        return "BUDGET", f"used all {max_rounds} rounds"
    if tokens_used >= token_budget:
        return "BUDGET", f"used {tokens_used:,} of {token_budget:,} input tokens"
    return None
