"""Step 2: the model alone.

We give the model the bug report and ask it to fix the bug. Watch what
happens and what does NOT happen:

  - It answers with text. That is all a model can do.
  - It never sees cart.py, so it has to guess.
  - No file changes. The tests fail before AND after.
  - Ask it a follow-up in a new call and it has no memory of the first one.

Run:  python step2_model_only.py
"""

# Shared helpers from common.py. Each one is explained where it is defined.
from common import (
    SAMPLE_PROJECT,   # path to the buggy sample project
    banner,           # prints a section heading
    call_model,       # sends ONE request to the model
    make_client,      # builds the Anthropic client from the key in .env
    print_usage,      # prints token totals at the end
    reply_text,       # pulls the plain text out of a model reply
    run_tests,        # runs pytest (deterministic code, not the model)
)

# Create the client. This stops with a clear message if the key is missing.
client = make_client()

# Read the bug report from the sample project. read_text() returns the file as one string.
issue = (SAMPLE_PROJECT / "ISSUE.md").read_text()

# Keep every model reply in a list, so we can add up the tokens at the end.
responses = []

# --- Before ----------------------------------------------------------------
banner("Before: run the tests")
# run_tests() returns two values: True/False, and pytest's printed output.
passed, output = run_tests(SAMPLE_PROJECT)
# splitlines()[-1] is the last line of the output: the summary, e.g. "2 failed, 2 passed".
print(output.splitlines()[-1])

# --- One call to the model -------------------------------------------------
banner("One model call: 'Please fix this bug.'")
# One request, one reply. The model sees only this message: the bug report.
# It does NOT see cart.py, because nothing sends it. It has no tools to go look.
response = call_model(
    client,
    messages=[{"role": "user", "content": f"Please fix this bug.\n\n{issue}"}],
)
responses.append(response)       # remember it for the token totals
print(reply_text(response))      # show what the model said

# --- After -----------------------------------------------------------------
banner("After: run the tests again")
# Same deterministic check, same files, so we get the same answer as before.
passed, output = run_tests(SAMPLE_PROJECT)
print(output.splitlines()[-1])
print("\nNothing changed on disk. The model wrote words. Nobody applied them or checked them.")

# --- Memory? ---------------------------------------------------------------
banner("A second, separate call: 'What bug did I just ask you about?'")
# A brand-new request. We do NOT send the earlier conversation, so the model
# has nothing to remember it from. Each call starts from zero.
response = call_model(
    client,
    messages=[{"role": "user", "content": "What bug did I just ask you to fix?"}],
)
responses.append(response)
print(reply_text(response))
print("\nThe model has no memory between calls. Each call starts from zero.")

# Show how many calls and tokens this script used.
print_usage(responses)
