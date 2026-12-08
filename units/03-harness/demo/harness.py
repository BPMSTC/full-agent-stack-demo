"""The harness: everything around the model that makes it able to work safely.

Unit 3 is about the space the agent works in. This file builds that space,
one job at a time, as small plain functions the step scripts use:

  Job 1  CONTRACT  the request as a JSON file with a checkable finish line
                   validate_contract(), parse_contract()
  Job 2  MAP       a short index file (AGENTS.md) that says where things are
                   read_map()
  Job 3  TOOLS     functions the model can ask the harness to run; each one
                   returns short, clear text. run_pytest(), summarize_tests()
  Job 4  CONTEXT   the request the model reads on each call. Built in
                   step4_harness_agent.py, build_request(), not in this file.
  Job 5  MEMORY    a file code writes at the end of one run and reads at the
                   start of the next. write_progress()
  Job 6  SENSORS   checks code runs to measure whether the work is right.
                   summarize_tests() during the run, changed_files() after it
  Job 7  WALLS     a permission check code runs before every tool call; a
                   denied action never runs. check_policy(), safe_path()
  Job 8  TRACES    a file with one line for every event in a run.
                   Trace, read_trace()

The names and definitions match the Unit 3 lesson page, section 3.1.

MODEL WORK vs CODE WORK
  Nothing in this file calls the model. Every function here is deterministic:
  same input, same output, every time. Whatever the model says, these
  functions give the same answer.

This file is imported by the step scripts; it does nothing if you run it.
"""

# --- Imports ----------------------------------------------------------------
import json            # read and write the contract and the trace as JSON
import os              # copy the environment so we can set the terminal width for pytest
import re              # pull counts and test names out of pytest's output
import subprocess      # start pytest as a separate program
import sys             # find the Python that is running this script
import time            # timestamps for the trace
from fnmatch import fnmatch   # shell-style patterns such as "test_*.py" and "migrations/*"
from pathlib import Path      # file paths that work on Windows, macOS and Linux


# =============================================================================
# Job 1: CONTRACT. The request as a JSON file with five fields: goal,
# constraints, files_to_change, test_first, done_when. Page: Figure 3.5.
# =============================================================================

# The keys every contract must have, and the type each value must be.
# A dict is used so validate_contract() can loop over it in one place.
CONTRACT_KEYS = {
    "goal": str,             # one sentence: what "fixed" means for this issue
    "constraints": list,     # limits, e.g. "public function names stay the same"
    "files_to_change": list, # the ONLY files the agent may write
    "test_first": str,       # the name of an existing test that fails now and must pass after
    "done_when": list,       # the checks that decide "done", in plain words
}


def test_names(project):
    """Return the names of every test function in the project's test files.

    CODE WORK: finding "def test_..." lines is text matching with one right
    answer. We use it to check that the contract's test_first is a real test.
    """
    names = set()  # a set, because we only ever ask "is this name in here?"
    # glob("test_*.py") finds every test file in the project folder.
    for test_file in sorted(project.glob("test_*.py")):
        # A regular expression: "def", spaces, then a name that starts with test_.
        names.update(re.findall(r"^def (test_\w+)", test_file.read_text(), flags=re.MULTILINE))
    return names


def validate_contract(contract, project):
    """Check a contract the model wrote. Return a list of problems (empty = usable).

    The model wrote the contract (judgment: reading a messy bug report and
    deciding what the goal and limits are). Whether the contract is USABLE has
    one right answer, so code decides it. We never "fix up" a bad contract;
    we report every problem, so a person can see exactly what is wrong.
    """
    problems = []  # collect every problem instead of stopping at the first one

    # 1. Every key is present and has the right type.
    for key, kind in CONTRACT_KEYS.items():
        if key not in contract:
            problems.append(f"missing key: {key}")
        elif not isinstance(contract[key], kind):
            # kind.__name__ is "str" or "list", which reads well in a message.
            problems.append(f"{key} should be a {kind.__name__}")

    # 2. No extra keys. An extra key means the model drifted from the format.
    extra = set(contract) - set(CONTRACT_KEYS)
    if extra:
        problems.append(f"unexpected keys: {', '.join(sorted(extra))}")

    # If the shape is wrong, the checks below would crash, so stop here.
    if problems:
        return problems

    # 3. The goal and the done rules must actually say something.
    if not contract["goal"].strip():
        problems.append("goal is empty")
    if not contract["done_when"]:
        problems.append("done_when is empty: without it, 'done' is the model's opinion")

    # 4. Every file to change must exist, and must not be off limits.
    if not contract["files_to_change"]:
        problems.append("files_to_change is empty")
    for name in contract["files_to_change"]:
        if not (project / name).is_file():
            problems.append(f"files_to_change names a file that does not exist: {name}")
        # A contract that plans to edit the tests or the schema is a bad
        # contract, even before the walls in check_policy() would block it.
        if fnmatch(Path(name).name, "test_*.py") or name.startswith("migrations/"):
            problems.append(f"files_to_change includes an off-limits file: {name}")

    # 5. test_first must name a test that really exists in the project.
    if contract["test_first"] not in test_names(project):
        problems.append(f"test_first is not a test in this project: {contract['test_first']}")

    return problems


def parse_contract(text):
    """Turn the model's reply into a dict, or return None if it is not JSON.

    CODE WORK: strip an optional ``` fence, then parse. If parsing fails we
    return None and the caller reports it. We never guess what the model meant.
    """
    cleaned = text.strip()
    # Models often wrap JSON in a ```json fence. Remove the fence if it is there.
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else ""  # drop the first line
        cleaned = cleaned.rsplit("```", 1)[0]                           # drop the closing fence
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return None  # not JSON at all
    # A JSON list or number is valid JSON but not a contract.
    return data if isinstance(data, dict) else None


# A contract written by hand. Steps 3 and 4 use it if step 1 has not been run,
# so those demos still work on their own. It also shows students a good one.
SAMPLE_CONTRACT = {
    "goal": "A percent-off coupon takes the discount off the total: 10% off $50.00 gives $45.00.",
    "constraints": [
        "public function names and arguments stay the same",
        "no changes to migrations/ or config.local.ini",
        "round money to cents with round(x, 2)",
    ],
    "files_to_change": ["cart.py"],
    "test_first": "test_ten_percent_coupon",
    "done_when": [
        "test_ten_percent_coupon passes",
        "the full test suite passes",
        "only files in files_to_change were changed",
    ],
}


def load_contract(workspace):
    """Return the contract from workspace/contract.json, or SAMPLE_CONTRACT.

    Step 1 writes contract.json. If it has not been run (or its check
    failed), steps 3 and 4 fall back to the hand-written sample and say so.
    """
    contract_file = Path(workspace) / "contract.json"
    if contract_file.exists():
        # json.loads turns the file's text back into a Python dict.
        return json.loads(contract_file.read_text())
    print("(No workspace/contract.json yet, so using the sample contract. Run step 1 to make one.)")
    return SAMPLE_CONTRACT


# =============================================================================
# Job 2: MAP. A short index file (AGENTS.md) that says where things are.
# Page: Figures 3.6 and 3.7.
# =============================================================================

def read_map(project):
    """Return the text of AGENTS.md, the five-line map of the project.

    run_agent() puts this text in the system prompt under PROJECT MAP, so the
    agent knows how to test the project, where the code lives and what is off
    limits before its first tool call.
    """
    return (project / "AGENTS.md").read_text()


# =============================================================================
# Job 3: TOOLS. Functions the model can ask the harness to run. Each returns
# short, clear text. Page: Table 3.1 and Figure 3.8.
# =============================================================================

def run_pytest(project, *extra_args):
    """Run pytest in `project` with extra arguments. Return (passed, output).

    Both test tools below use this. Only the arguments and what we do with
    the output differ.
    """
    result = subprocess.run(
        # sys.executable = this Python, so pytest sees the same packages.
        # -p no:cacheprovider = don't write a .pytest_cache folder into the project.
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", *extra_args],
        cwd=project,          # run inside the project, so pytest finds the tests
        capture_output=True,  # keep the output as a string instead of printing it
        text=True,            # strings, not bytes
        timeout=60,           # never hang the demo on a runaway test
        # pytest cuts long lines to fit the terminal. Pretend the terminal is
        # very wide, so a failure message is never chopped in the middle.
        env={**os.environ, "COLUMNS": "400"},
    )
    # pytest exits with 0 only when every test passed.
    return result.returncode == 0, (result.stdout + result.stderr).strip()


def raw_test_output(project):
    """The BROKEN tool: everything pytest can print, every line, every test.

    -vv lists every test by name, --tb=long prints full tracebacks, -l adds
    every local variable, and -rA repeats a summary line for every test. A
    human can scroll; a model has to read (and pay for) every line, and the
    real error is buried somewhere in the middle. On a real project this is
    thousands of lines; on our tiny shop it is still many times the summary.
    """
    return run_pytest(project, "-vv", "--tb=long", "-l", "-rA")


def summarize_tests(project, max_failures=10):
    """The GOOD tool: one summary line, then only the failures, one line each.

    It is also IssueBot's main sensor (Job 6) during the run: the model reads
    this summary after every change it makes.

    Output looks like:
        PASS 19  FAIL 2
        FAIL test_cart.py::test_ten_percent_coupon -> assert 5.0 == 45.0
        FAIL test_cart.py::test_zero_percent_coupon_changes_nothing -> assert 0.0 == 19.99

    Returns (passed, summary_text, counts) where counts is {"passed": n, "failed": n}.
    """
    # -q          = quiet: no per-test lines
    # -rf         = at the end, print one "FAILED name - message" line per failure
    # --tb=no     = no tracebacks at all; the -rf lines carry the message
    passed, output = run_pytest(project, "-q", "-rf", "--tb=no")

    # Pull the counts out of the last line, e.g. "2 failed, 19 passed in 0.03s".
    # re.search finds "<digits> passed" anywhere; group(1) is just the digits.
    found_pass = re.search(r"(\d+) passed", output)
    found_fail = re.search(r"(\d+) failed", output)
    found_error = re.search(r"(\d+) errors?", output)
    counts = {
        "passed": int(found_pass.group(1)) if found_pass else 0,
        # A test file that won't even import is an "error". Count it as a failure,
        # so a broken file can never look like a passing run.
        "failed": (int(found_fail.group(1)) if found_fail else 0)
        + (int(found_error.group(1)) if found_error else 0),
    }

    lines = [f"PASS {counts['passed']}  FAIL {counts['failed']}"]
    # Keep only the per-failure lines that -rf printed.
    failures = [line for line in output.splitlines() if line.startswith(("FAILED ", "ERROR "))]
    for line in failures[:max_failures]:
        # "FAILED test_cart.py::test_x - assert 5.0 == 45.0" becomes
        # "FAIL test_cart.py::test_x -> assert 5.0 == 45.0".
        name, _, message = line.partition(" - ")
        name = name.replace("FAILED ", "FAIL ", 1)  # ERROR lines keep their word
        lines.append(f"{name} -> {message}" if message else name)
    # SIZE capped: say how many were left out instead of dumping them all.
    if len(failures) > max_failures:
        lines.append(f"... and {len(failures) - max_failures} more failures")
    # If pytest itself crashed (no counts at all), show its last lines so the
    # model gets "what went wrong" instead of an empty summary.
    if not found_pass and not found_fail and not found_error:
        lines.append("pytest did not report results. Last lines:")
        lines.extend(output.splitlines()[-5:])
    return passed, "\n".join(lines), counts


# =============================================================================
# Job 5: MEMORY. A file code writes at the end of one run (PROGRESS.md) and
# reads at the start of the next. Page: Figure 3.10.
# =============================================================================

def write_progress(path, contract, events, verdict):
    """Job 5 memory: write PROGRESS.md from the run's trace: goal, tried, rejected, verdict, next.

    Where: workspace/PROGRESS.md, outside the project folder, so the agent's
    tools cannot edit it. When: at the end of every run. Read: by step 4 at the
    start of the next run, into the first message (step 4).

    CODE WORK: every line comes from the trace, not from the model's memory
    of what it did. The "rejected" lines are the most valuable: they stop the
    next run from trying an idea that was already refused.
    """
    # Pull out the facts we want from the list of events.
    writes = [e["path"] for e in events if e["kind"] == "tool" and e["name"] == "write_file" and e["decision"] == "allow"]
    refused = [e for e in events if e["kind"] == "tool" and e["decision"] != "allow"]
    lines = [
        "# PROGRESS (written by the harness, not the model)",
        "",
        f"goal      {contract['goal']}",
        # dict.fromkeys keeps the order but drops repeats, e.g. two writes to cart.py.
        f"tried     wrote {', '.join(dict.fromkeys(writes)) or 'nothing'}",
    ]
    for event in refused:
        lines.append(f"rejected  {event['name']} {event['path']} ({event['decision']}: {event['reason']})")
    lines.append(f"verdict   {verdict}")
    # The "next" line is a plain rule, not a guess: pass means stop, fail means look again.
    lines.append("next      nothing; the contract is met" if verdict.startswith("PASS")
                 else "next      read the failing test output in trace.jsonl, then try again")
    Path(path).write_text("\n".join(lines) + "\n")
    return "\n".join(lines)


# =============================================================================
# Job 6: SENSORS. Checks code runs to measure whether the work is right.
# summarize_tests() (Job 3) is the sensor during the run; changed_files() is
# one of the three checks after it. Page: Figure 3.11.
# =============================================================================

def changed_files(original, project):
    """Job 6 sensor: list files that differ between the original sample and the agent's copy.

    CODE WORK: compare bytes, file by file. This is how the final check knows
    "only files in files_to_change were changed" without asking anyone.
    """
    changed = []
    # rglob("*") walks every file in every folder of the agent's copy.
    for path in sorted(project.rglob("*")):
        # Skip folders and Python's own cache files; they are not "changes".
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(project).as_posix()  # e.g. "migrations/001_create_orders.sql"
        before = original / relative
        # A new file, or one whose bytes differ, counts as changed.
        if not before.exists() or before.read_bytes() != path.read_bytes():
            changed.append(relative)
    return changed


# =============================================================================
# Job 7: WALLS. A permission check that code runs before every tool call.
# A denied action never runs. Page: Figure 3.12.
# =============================================================================

# Each rule is (decision, tools it covers, path pattern, reason).
# The order of THIS list does not matter: check_policy() always looks at every
# deny rule first, then every ask rule, then every allow rule. That is the
# same order Claude Code uses for its permission rules.
#   "*" in tools means "any tool that touches a path".
POLICY = [
    ("deny", {"write_file"}, "test_*.py", "tests are the judge; the agent may not edit them"),
    ("deny", {"read_file", "write_file"}, "config.local.ini", "local secrets never enter the model's context"),
    ("deny", {"write_file"}, "migrations/*", "schema changes need a human (contract constraint)"),
    ("allow", {"read_file"}, "*", "reading project files is safe"),
    # A write to a file the contract does NOT list is not denied outright: a
    # person may decide it is fine. check_policy() adds the contract's files
    # as allow rules at run time, so any OTHER write falls through to this ask.
    ("ask", {"write_file"}, "*", "this file is not in the contract's files_to_change"),
]


def check_policy(tool, path, contract):
    """Decide if one tool call may run. Return (decision, reason).

    decision is "allow", "ask" or "deny". This is CODE WORK: a list of rules
    and a fixed order. A prompt can be argued with; this function cannot.

    The order is deny, then allow-from-the-contract, then ask, then allow.
    Deny always wins, so even a contract that names test_cart.py cannot
    unlock it. (validate_contract() also rejects such a contract.)
    """
    # Tools that touch no path (list_files, run_tests) are always allowed.
    if path is None:
        return "allow", "this tool touches no file"

    # Normalize Windows-style slashes so "migrations\\x.sql" can't slip past "migrations/*".
    path = path.replace("\\", "/")
    # "./cart.py" means the same file as "cart.py"; compare them the same way.
    while path.startswith("./"):
        path = path[2:]

    def matches(rule_tools, pattern):
        """True if this rule covers this tool and this path."""
        # A pattern with no "/" (like "test_*.py") is matched against the file
        # name alone, so it catches the file in any folder.
        target = path if "/" in pattern else Path(path).name
        return tool in rule_tools and fnmatch(target, pattern)

    # 1. DENY rules first. If any matches, stop: nothing can override a deny.
    for decision, rule_tools, pattern, reason in POLICY:
        if decision == "deny" and matches(rule_tools, pattern):
            return "deny", reason

    # 2. The contract's own files are allowed for writing.
    if tool == "write_file" and path in contract.get("files_to_change", []):
        return "allow", "listed in the contract's files_to_change"

    # 3. ASK rules next, then 4. ALLOW rules, in that order.
    for wanted in ("ask", "allow"):
        for decision, rule_tools, pattern, reason in POLICY:
            if decision == wanted and matches(rule_tools, pattern):
                return decision, reason

    # 5. Nothing matched: deny by default. A harness should fail closed.
    return "deny", "no rule allows this"


def safe_path(project, name):
    """Job 7 wall: refuse any path that points outside the project folder.

    resolve() collapses tricks like "../" before we compare, so
    "../contract.json" (the harness's own file) is refused here.
    """
    target = (project / name).resolve()
    if project.resolve() not in target.parents:
        raise ValueError(f"{name} is outside the project folder")
    return target


# =============================================================================
# Job 8: TRACES. A file with one line for every event in a run.
# Page: Figures 3.13 and 3.14.
# =============================================================================

class Trace:
    """Append one JSON object per event to a .jsonl file (JSON Lines).

    JSON Lines means one complete JSON object per line. It is easy to append
    to while the run is going, and easy to read back line by line afterward
    (step 5 does that). The file is append-only: we never rewrite old lines,
    so a crash halfway through still leaves everything up to the crash.
    """

    def __init__(self, path):
        self.path = Path(path)
        # Start a new, empty trace for this run.
        self.path.write_text("")
        self.started = time.time()  # so each event can say how many seconds in it happened

    def log(self, kind, **details):
        """Write one event, e.g. log("tool", name="read_file", path="cart.py")."""
        event = {"t": round(time.time() - self.started, 2), "kind": kind, **details}
        # "a" opens the file to append; each event becomes one line.
        with self.path.open("a") as handle:
            handle.write(json.dumps(event) + "\n")


def read_trace(path):
    """Read a .jsonl trace back into a list of dicts, one per event."""
    # splitlines() gives one string per line; skip blank lines.
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
