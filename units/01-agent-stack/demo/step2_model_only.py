"""Step 2: the model alone.

We give the model the bug report and ask it to fix the bug. Watch what
happens and what does NOT happen:

  - It answers with text. That is all a model can do.
  - It never sees cart.py, so it has to guess.
  - No file changes. The tests fail before AND after.
  - Ask it a follow-up in a new call and it has no memory of the first one.

Run:  python step2_model_only.py
"""

from common import (
    SAMPLE_PROJECT,
    banner,
    call_model,
    make_client,
    print_usage,
    reply_text,
    run_tests,
)

client = make_client()
issue = (SAMPLE_PROJECT / "ISSUE.md").read_text()
responses = []

# --- Before ----------------------------------------------------------------
banner("Before: run the tests")
passed, output = run_tests(SAMPLE_PROJECT)
print(output.splitlines()[-1])  # just the summary line, e.g. "2 failed, 2 passed"

# --- One call to the model -------------------------------------------------
banner("One model call: 'Please fix this bug.'")
response = call_model(
    client,
    messages=[{"role": "user", "content": f"Please fix this bug.\n\n{issue}"}],
)
responses.append(response)
print(reply_text(response))

# --- After -----------------------------------------------------------------
banner("After: run the tests again")
passed, output = run_tests(SAMPLE_PROJECT)
print(output.splitlines()[-1])
print("\nNothing changed on disk. The model wrote words. Nobody applied them or checked them.")

# --- Memory? ---------------------------------------------------------------
banner("A second, separate call: 'What bug did I just ask you about?'")
response = call_model(
    client,
    messages=[{"role": "user", "content": "What bug did I just ask you to fix?"}],
)
responses.append(response)
print(reply_text(response))
print("\nThe model has no memory between calls. Each call starts from zero.")

print_usage(responses)
