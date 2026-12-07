"""Step 3: CONTEXT. Same model, same request, three different packages.

Each package (see packages.py) asks for the same thing: "Fix the failing
coupon test in cart.py", with the same output rule. We send each one ONCE.
Then code does the rest:

  1. pull the ```python block out of the reply      (extract_python)
  2. write it over cart.py in a fresh copy           (fresh_workspace)
  3. run the tests and print the verdict             (run_tests)

MODEL WORK vs CODE WORK
  The model is called once per package, on one line in try_package(). It
  reads the package and writes a new cart.py: that takes judgment. Building
  the packages, saving the file, running pytest and printing the verdict are
  all deterministic code. The model never decides whether its fix worked.

What to watch for:
  A usually fails: the model has never seen cart.py, so it invents one.
  B usually passes, but reads many times the tokens, and its package swept
    in a password that code had to redact.
  C passes with a small package. The request is boring; the context is not.

(Results can vary from run to run, because the model samples. That is the
point of the next column in the table: tokens are exact, verdicts are checked.)

Run:  python step3_three_packages.py
      python step3_three_packages.py --mine   (also try your package D, Assignment 2)
"""

import sys  # reads the optional --mine flag from the command line

# Shared helpers from common.py. Each one is explained where it is defined.
from common import (
    banner,           # prints a section heading
    call_model,       # sends ONE request to the model
    extract_python,   # pulls the code block out of a reply
    fresh_workspace,  # copies the sample project to ./workspace and returns that path
    make_client,      # builds the Anthropic client from the key in .env
    print_usage,      # prints token totals at the end
    reply_text,       # pulls the plain text out of a model reply
    run_tests,        # runs pytest (deterministic code, not the model)
)
import packages  # the three package builders


def try_package(client, package):
    """Send one package, apply the reply, run the tests. Returns (response, verdict)."""
    # MODEL WORK: the only line in this file that calls the model.
    response = call_model(client, package["messages"], system=package["system"], max_tokens=8000)

    # CODE WORK from here down.
    code = extract_python(reply_text(response))
    if code is None:
        # No code block means nothing to test. We do not guess what the model meant.
        return response, "NO CODE - the reply had no ```python block"

    workspace = fresh_workspace()                  # a clean copy, with the original bug
    (workspace / "cart.py").write_text(code)       # replace cart.py with the model's version
    passed, output = run_tests(workspace)          # the deterministic check
    last_line = output.splitlines()[-1] if output else "(no output)"
    return response, ("FIXED" if passed else "NOT FIXED") + f" - {last_line}"


if __name__ == "__main__":
    client = make_client()  # build the client (needs the key)

    package_b, secrets = packages.everything()
    rows = []       # one (label, tokens in, verdict) row per package, for the summary table
    responses = []  # every reply, for print_usage()

    to_try = [packages.message_only(), package_b, packages.curated()]
    # "--mine" on the command line adds your own package D to the run.
    if "--mine" in sys.argv:
        to_try.append(packages.my_package())

    for package in to_try:
        banner(f"Package {package['label']}")
        if package is package_b and secrets:
            print(f"(Code redacted {len(secrets)} secret(s) from this package before sending.)")
        response, verdict = try_package(client, package)
        responses.append(response)
        # The model's own one-sentence summary, which is a claim, not proof.
        claim = reply_text(response).rsplit("```", 1)[-1].strip() or "(no summary)"
        print(f"The model says: {claim}")
        print(f"VERDICT: {verdict}")
        # usage.input_tokens is the exact number of tokens the model read.
        rows.append((package["label"], response.usage.input_tokens, verdict.split(" - ")[0]))

    # --- The summary table: exact tokens, checked verdicts ------------------
    banner("Summary")
    print(f"{'Package':<18} {'Tokens in':>10}   Verdict")
    for label, tokens, verdict in rows:
        print(f"{label:<18} {tokens:>10,}   {verdict}")

    print_usage(responses)
