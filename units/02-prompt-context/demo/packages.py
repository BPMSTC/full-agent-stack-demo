"""CONTEXT: three ways to build the package the model reads for one job.

The job is always the same: fix the coupon bug in the sample project, and
reply with the whole new cart.py. What changes is the PACKAGE: everything
the model reads on that one call.

  message_only()  - just the request. The model has never seen the code.
  everything()    - every file in the folder plus a big server log, "just in
                    case", with the project rules buried at the end.
  curated()       - the rules first, a map of the files, only cart.py, the
                    real failing test output, then a boring one-line request.

Every function in this file is CODE WORK. Building a context package means
choosing files, ordering them, counting tokens and scanning for secrets.
Each of those jobs has one right answer, so plain Python does them. The model
only READS the package; it never chooses what goes in it here. (In Unit 3
the agent will fetch files itself with tools. Even then, code decides which
tools it has.)

Steps 2, 3 and 4 and the offline tests all import from this file.
"""

import random  # makes the fake server log; seeded, so it is the same every run
import re      # regular expressions, used to spot things that look like secrets

from common import SAMPLE_PROJECT, run_tests  # project path, and the deterministic test runner

# --- PROMPT: the output rule ------------------------------------------------
# All three packages end with the same output rule, so the only thing that
# differs between them is the context. That keeps the comparison fair.
OUTPUT_RULE = (
    "Reply with the complete new cart.py inside one ```python code block, "
    "then one sentence that says what you changed."
)

# The boring request. The quality should come from what surrounds it.
TASK = "Fix the failing coupon test in cart.py."

# Files the "everything" package sweeps in. sorted() keeps the order the same
# on every computer, because folder listings are not always sorted.
ALL_FILES = sorted(p.name for p in SAMPLE_PROJECT.iterdir() if p.is_file())

# --- HARNESS preview: tool lists cost tokens too -----------------------------
# A tool definition is text the model reads on every call. Step 2 counts what
# 3 tools cost versus 30. (Unit 3 is where tools are actually run.)
TOOLS_3 = [
    {"name": "list_files", "description": "List the files in the project folder.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "read_file", "description": "Read one file from the project folder.",
     "input_schema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "run_tests", "description": "Run the project's unit tests and return the output.",
     "input_schema": {"type": "object", "properties": {}}},
]

# 27 more plausible tools that this job does not need. Each one is generated
# from a name and a description, so the list stays short in the source code.
_EXTRA_TOOL_NAMES = [
    ("send_email", "Send an email to a customer."), ("refund_order", "Refund a customer's order."),
    ("query_database", "Run a read-only SQL query on the shop database."),
    ("update_price", "Change the price of a product."), ("create_coupon", "Create a new coupon code."),
    ("delete_coupon", "Delete a coupon code."), ("list_orders", "List recent orders."),
    ("get_order", "Get one order by its number."), ("ship_order", "Mark an order as shipped."),
    ("restock_item", "Add stock for a product."), ("list_customers", "List customers."),
    ("get_customer", "Get one customer's details."), ("post_to_slack", "Post a message to the team chat."),
    ("open_ticket", "Open a support ticket."), ("close_ticket", "Close a support ticket."),
    ("deploy_site", "Deploy the website to production."), ("rollback_site", "Roll back the last deploy."),
    ("read_logs", "Read the server logs."), ("search_web", "Search the web."),
    ("fetch_url", "Download a web page."), ("translate_text", "Translate text into another language."),
    ("make_chart", "Draw a chart from numbers."), ("schedule_job", "Schedule a job to run later."),
    ("git_commit", "Commit staged changes."), ("git_push", "Push commits to the remote."),
    ("open_pull_request", "Open a pull request."), ("run_linter", "Run the code linter."),
]
# A list comprehension: build one tool dict per (name, description) pair, then
# add them after the 3 useful tools. Each takes one optional text input.
TOOLS_30 = TOOLS_3 + [
    {"name": name, "description": desc,
     "input_schema": {"type": "object", "properties": {"text": {"type": "string"}}}}
    for name, desc in _EXTRA_TOOL_NAMES
]

# Patterns that look like secrets. A real harness has a longer list; these are
# enough to catch the fake password in config.local.ini and a Claude API key.
# re.IGNORECASE makes "password" and "PASSWORD" both match.
SECRET_PATTERNS = [
    re.compile(r"password\s*=\s*\S+", re.IGNORECASE),
    re.compile(r"sk-ant-[A-Za-z0-9_-]+"),
    re.compile(r"api[_-]?key\s*=\s*\S+", re.IGNORECASE),
]


def read(name):
    """Read one file from the sample project as text."""
    return (SAMPLE_PROJECT / name).read_text()


def make_server_log(lines=500):
    """Make a long, boring, realistic-looking server log.

    This stands in for the "paste the whole log just in case" habit. Seeding
    the random generator with a fixed number (7) makes the log identical on
    every run, so token counts and test results can be compared.
    """
    rng = random.Random(7)  # a private random generator with a fixed seed
    paths = ["/", "/cart", "/checkout", "/api/stock", "/api/ship", "/static/app.js", "/health"]
    out = []
    for i in range(lines):
        # Build one log line from made-up but plausible parts.
        minute, second = divmod(i, 60)
        status = rng.choice([200, 200, 200, 200, 304, 404, 500])  # mostly fine, some errors
        ms = rng.randint(3, 900)                                  # response time in milliseconds
        out.append(
            f"2026-12-01T10:{minute % 60:02d}:{second:02d}Z INFO web-{rng.randint(1, 4)} "
            f"GET {rng.choice(paths)} status={status} time_ms={ms} "
            f"req=7f{rng.getrandbits(40):010x}"
        )
    return "\n".join(out)


def find_secrets(text):
    """CODE WORK: return every piece of `text` that looks like a secret."""
    found = []
    for pattern in SECRET_PATTERNS:
        # findall returns every match of this pattern in the text.
        found.extend(pattern.findall(text))
    return found


def redact(text):
    """CODE WORK: replace anything that looks like a secret with [REDACTED]."""
    for pattern in SECRET_PATTERNS:
        # sub() swaps every match for the replacement text.
        text = pattern.sub("[REDACTED]", text)
    return text


def failing_test_output():
    """Run the tests on the untouched sample project and return pytest's output.

    CODE WORK: we do not ask the model what fails. We run the tests and paste
    the real result into the context. That is the cheapest, most accurate
    context there is.
    """
    _, output = run_tests(SAMPLE_PROJECT)  # _ ignores the True/False part
    return output


def message_only():
    """Package A: the request and nothing else."""
    return {
        "label": "A: message only",
        "system": None,  # no standing rules at all
        "messages": [{"role": "user", "content": f"{TASK}\n\n{OUTPUT_RULE}"}],
    }


def everything():
    """Package B: every file plus a big log, rules at the end. "Just in case."

    Returns the package and the list of secrets it swept in, so the caller can
    show what a careless package would have leaked.
    """
    chunks = []
    # Paste every file, in folder order. PROJECT_RULES.md happens to land in the
    # middle, buried between other files, which is part of the problem.
    for name in ALL_FILES:
        chunks.append(f"--- {name} ---\n{read(name)}")
    # Add the whole server log, just in case it helps.
    chunks.append(f"--- server.log (last 500 lines) ---\n{make_server_log()}")
    # The request comes last, after thousands of tokens of noise.
    chunks.append(f"{TASK}\n\n{OUTPUT_RULE}")
    content = "\n\n".join(chunks)

    secrets = find_secrets(content)  # did "everything" include something it never should?
    # We redact before anything is sent, even though the password is fake.
    # The point stands: sweeping in a whole folder sweeps in secrets too.
    content = redact(content)
    return {"label": "B: everything", "system": None, "messages": [{"role": "user", "content": content}]}, secrets


def curated():
    """Package C: chosen, ordered and small.

    ALWAYS   the rules (system prompt) and a map of the files
    RETRIEVED only the file that matters, plus the real failing test output
    NEVER    secrets, the log, unrelated modules
    """
    # The map is just the file names. The model learns what exists without
    # paying for every file's contents. (In Unit 3 it could ask for one by path.)
    file_map = "\n".join(f"- {name}" for name in ALL_FILES if name != "config.local.ini")
    content = (
        f"[MAP] Files in the project:\n{file_map}\n\n"
        f"[RETRIEVED] cart.py:\n```python\n{read('cart.py')}```\n\n"
        f"[TEST OUTPUT] python -m pytest -q:\n{failing_test_output()}\n\n"
        f"[TASK] {TASK}\n\n{OUTPUT_RULE}"
    )
    return {
        "label": "C: curated",
        "system": read("PROJECT_RULES.md"),  # ORDER: rules go first, in the system prompt
        "messages": [{"role": "user", "content": content}],
    }


def my_package():
    """Package D: YOUR package, for Assignment 2, Part B.

    Goal: the smallest package that still gets the verdict FIXED. Start from
    a copy of curated() and remove or shrink parts, one change at a time.
    Run it with:  python step3_three_packages.py --mine

    Until you change it, this returns the same package as curated().
    """
    package = curated()            # start from package C
    package["label"] = "D: mine"   # so the summary table shows your row
    # TODO (assignment): change package["system"] and package["messages"] here.
    return package
