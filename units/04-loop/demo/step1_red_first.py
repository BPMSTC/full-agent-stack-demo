"""Step 1 (loop part 5, EVIDENCE): write the check before the code, and watch it fail once.

Part 5 EVIDENCE is how the loop measures progress. For IssueBot the evidence
is a test, and a test is evidence only if it can fail. Before anyone fixes
the coupon bug, we need a test that reproduces it. Then two things must be
true (page FIG. 4.7 and Interactive 4.1):

  RED first   the new test FAILS on today's buggy code. A test that already
              passes before the fix proves nothing.
  GREEN after the same test PASSES once the bug is fixed.

  MODEL WORK  read the bug report and write a test for it (judgment)
  CODE WORK   run that test, before and after a known fix, and classify
              the result: RED, GREEN or BROKEN (one right answer)

The "known fix" here is one line changed by code, so this step can prove
the test works without asking the model to fix anything. Step 4 is where
the model does the fixing.

Run:  python step1_red_first.py
"""

import subprocess  # run pytest on just the new test file
import sys         # the Python running this script, so pytest uses the same packages

from common import (
    banner,            # prints a section heading
    call_model,        # sends ONE request to the model
    extract_python,    # pulls the code out of a ```python block, or returns None
    fresh_workspace,   # copies sample_project to ./workspace and returns that path
    make_client,       # builds the Anthropic client from the key in .env
    print_usage,       # prints token totals at the end
    reply_text,        # pulls the plain text out of a model reply
)

# --- PROMPT ------------------------------------------------------------------
# Clear words (Unit 2): what to write, the file it goes in, the exact format.
TEST_PROMPT = """You write one pytest test that reproduces a bug report.
Reply with one ```python code block and nothing else.
The block is the whole file test_issue.py. It imports from cart (the module shown below)
and holds exactly ONE test function whose name starts with test_.
Use the exact numbers from the bug report. The test must fail on the current code
and pass once the bug is fixed. Do not fix the bug."""

# The one-line fix code applies in the "GREEN after" check. (Step 4 lets the
# model find the fixes itself; here we only need to prove the test works.)
BUGGY_LINE = "return round(discount, 2)"
FIXED_LINE = "return round(total - discount, 2)"


def run_one_test_file(folder, filename):
    """Run pytest on ONE file. Return (exit_code, last_line_of_output).

    pytest's exit codes mean: 0 = all passed, 1 = some failed,
    2 = interrupted, 4 = bad usage, 5 = no tests found. Anything other than
    0 or 1 means the test file itself is broken.
    """
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--tb=line", "-p", "no:cacheprovider", filename],
        cwd=folder, capture_output=True, text=True, timeout=60,
    )
    # Keep the last non-empty line, e.g. "1 failed in 0.01s".
    lines = [l for l in (result.stdout + result.stderr).splitlines() if l.strip()]
    return result.returncode, (lines[-1] if lines else "(no output)")


def classify(exit_code):
    """CODE WORK: turn a pytest exit code into RED, GREEN or BROKEN."""
    if exit_code == 1:
        return "RED"      # at least one test ran and failed: the bug is reproduced
    if exit_code == 0:
        return "GREEN"    # every test passed
    return "BROKEN"       # the file would not import, or held no tests


def write_red_test(client, project):
    """MODEL WORK: ask for the test. Return (code_or_None, response)."""
    issue = (project / "ISSUE.md").read_text()
    cart = (project / "cart.py").read_text()
    message = f"Bug report (ISSUE.md):\n{issue}\n\nThe module under test (cart.py):\n{cart}"
    # The one line in this file that calls the model.
    response = call_model(client, [{"role": "user", "content": message}], system=TEST_PROMPT, max_tokens=4000)
    return extract_python(reply_text(response)), response


if __name__ == "__main__":
    client = make_client()
    project = fresh_workspace()   # a clean copy with all three bugs still in it

    banner("MODEL WORK: the model writes a test for ISSUE.md")
    code, response = write_red_test(client, project)
    if code is None:
        print(reply_text(response))
        print("\nNo code block in the reply. Nothing to check.")
        raise SystemExit(1)
    print(code)
    (project / "test_issue.py").write_text(code)

    banner("CODE WORK: RED first. Run the new test on today's buggy code")
    exit_code, last = run_one_test_file(project, "test_issue.py")
    before = classify(exit_code)
    print(f"{last}\nRESULT: {before}")

    banner("CODE WORK: GREEN after. Apply the known one-line fix, run it again")
    cart = project / "cart.py"
    cart.write_text(cart.read_text().replace(BUGGY_LINE, FIXED_LINE))
    exit_code, last = run_one_test_file(project, "test_issue.py")
    after = classify(exit_code)
    print(f"{last}\nRESULT: {after}")

    banner("VERDICT on the test itself")
    if before == "RED" and after == "GREEN":
        print("VERDICT: GOOD CHECK - it failed before the fix and passed after it.")
    elif before == "GREEN":
        print("VERDICT: USELESS CHECK - it passed on the buggy code, so it proves nothing.")
    elif before == "BROKEN" or after == "BROKEN":
        print("VERDICT: BROKEN CHECK - the test file did not run. Read the output above.")
    else:
        print("VERDICT: WRONG CHECK - it failed before AND after the fix. It tests something else.")
    print_usage([response])
