"""Step 4: the verify loop, with all seven parts on screen.

A loop is code that repeats three moves until a check the model does not
control says stop: the model produces a change, code checks it, and code
builds feedback for the next try. One pass is a round. This script prints
each part as it works (page section 4.1, FIG. 4.2):

  Part 1 TRIGGER    you run this script
  Part 2 GOAL       every test in the judge's suite passes (loop.GOAL)
  Part 3 STATE      the current cart.py plus the DEAD ENDS list, carried by
                    code from round to round. Each round is a FRESH model
                    call, not a long chat.
  Part 4 POLICY     the loop writes cart.py and nothing else (FENCE), and
                    fingerprint() voids the run if a test file changes
  Part 5 EVIDENCE   run_judge(): the real test results
  Part 6 FEEDBACK   build_feedback(): FAILED / EXPECTED / SAW / FENCE /
                    DEAD ENDS, printed before each round that uses it
  Part 7 STOP RULE  decide_exit(): SUCCESS, STALL or BUDGET, from numbers

The model never sees test_cart.py and can never write it. It sees only the
bug report, the current cart.py and the feedback. ISSUE.md mentions one bug;
the tests check three. The model can find the other two only through
feedback, one round at a time.

MODEL WORK vs CODE WORK
  The model is called on ONE line (in run_round). It reads code and
  feedback and writes a new cart.py. Everything else is code: writing only
  the fenced file, running the judge, building feedback, recording dead
  ends, checking the fingerprint, and choosing the exit.

Run:  python step4_verify_loop.py            (structured feedback)
      python step4_verify_loop.py --vague    (only "The tests failed. Try again.")
Step 3 (step3_stop_rules.py) shows the exits and the fingerprint with no model.
"""

import sys  # read the --vague flag

from common import (
    banner,            # prints a section heading
    call_model,        # sends ONE request to the model
    extract_python,    # pulls the code out of a ```python block, or returns None
    fresh_workspace,   # copies sample_project to ./workspace
    make_client,       # builds the Anthropic client from the key in .env
    print_usage,       # prints token totals at the end
    reply_text,        # pulls the plain text out of a model reply
)
from loop import (
    FENCE,             # "cart.py": the only file the model may change
    GOAL,              # the goal, in words, for printing
    VAGUE_FEEDBACK,    # "The tests failed. Try again."
    build_feedback,    # turns failures + dead ends into the feedback block
    decide_exit,       # the stop rule: SUCCESS, STALL or BUDGET
    describe_change,   # one line per attempt, for DEAD ENDS
    fingerprint,       # hash of the judge's files
    run_judge,         # runs the tests, returns facts
)

# --- Part 7 STOP RULE limits ----------------------------------------------------------
MAX_ROUNDS = 6           # BUDGET: never more than six attempts
TOKEN_BUDGET = 60_000    # BUDGET: never more than this many input tokens in total
STALL_ROUNDS = 2         # STALL: stop if failing tests do not shrink for two rounds

# --- PROMPT --------------------------------------------------------------------
SYSTEM_PROMPT = f"""You fix bugs in one Python file, {FENCE}.
Reply with the complete new {FENCE} in one ```python code block, then one sentence on what you changed.
You cannot see the tests. The feedback below each round comes from them and is the truth.
Keep every function's name and arguments the same."""


def run_round(client, issue, code, feedback):
    """MODEL WORK: one attempt (produce). Return (new_code_or_None, response).

    Each round is a fresh call with only what the model needs now (Unit 2):
    the issue, the current file and the latest feedback. Part 3 STATE, what
    carries over between rounds, lives in code, not in a growing chat.
    """
    parts = [f"Bug report:\n{issue}", f"Current {FENCE}:\n```python\n{code}```"]
    if feedback:
        parts.append(f"Feedback from the last round:\n{feedback}")
    response = call_model(client, [{"role": "user", "content": "\n\n".join(parts)}],
                          system=SYSTEM_PROMPT, max_tokens=8000)
    return extract_python(reply_text(response)), response


def verify_loop(client, project, vague=False, max_rounds=MAX_ROUNDS, token_budget=TOKEN_BUDGET):
    """The loop. Returns (exit_name, reason, responses, history).

    history is the failing-test count after each round, e.g. [2, 0].
    """
    issue = (project / "ISSUE.md").read_text()
    target = project / FENCE
    # Part 4 POLICY: remember the judge's files before anything runs.
    judge_print = fingerprint(project)
    # Part 5 EVIDENCE before any change: how many tests fail today?
    _, failures, counts = run_judge(project)
    print(f"Part 2 GOAL:      {GOAL} ({counts['passed'] + counts['failed']} tests)")
    print(f"Part 4 POLICY:    the loop writes {FENCE} only; judge fingerprint {judge_print[:12]}...")
    print(f"Part 5 EVIDENCE:  round 0, before any change: PASS {counts['passed']}  FAIL {counts['failed']}")

    history, dead_ends, responses, tokens = [], [], [], 0
    feedback = ""  # round 1 gets no feedback yet: nothing has been tried
    for round_no in range(1, max_rounds + 1):
        print(f"\n--- round {round_no} ---")
        before = target.read_text()
        failing_before = {f["test"] for f in failures}

        # PRODUCE (model work): one fresh call with the issue, the file and the feedback.
        new_code, response = run_round(client, issue, before, feedback)
        responses.append(response)
        tokens += response.usage.input_tokens

        # Part 4 POLICY: write the fenced file only. A reply with no code changes nothing.
        if new_code is not None:
            target.write_text(new_code)

        # Part 5 EVIDENCE (code work): run the judge on the new cart.py.
        passed, failures, counts = run_judge(project)
        # Part 4 POLICY: if the test files changed, no result can be trusted.
        if fingerprint(project) != judge_print:
            return "VOID", "the judge's files changed during the run", responses, history
        history.append(counts["failed"])
        failing_after = {f["test"] for f in failures}
        print(f"Part 5 EVIDENCE:  PASS {counts['passed']}  FAIL {counts['failed']}")

        # Part 3 STATE: record what this attempt did, in code's words.
        change = describe_change(before, target.read_text(), failing_before, failing_after) \
            if new_code is not None else "replied with no code block"
        print(f"Part 3 STATE:     {change}")
        if failing_after:
            dead_ends.append(f"round {round_no}: {change}")

        # Part 7 STOP RULE (code work): check the three exits before trying again.
        verdict = decide_exit(history, round_no, tokens, max_rounds, token_budget, STALL_ROUNDS)
        if verdict:
            return verdict[0], verdict[1], responses, history
        print(f"Part 7 STOP RULE: no exit yet (failing so far: {' -> '.join(str(n) for n in history)})")

        # Part 6 FEEDBACK for the next round (code work), printed so the class
        # can read exactly what the model will read.
        feedback = VAGUE_FEEDBACK if vague else build_feedback(failures, dead_ends)
        print(f"Part 6 FEEDBACK for round {round_no + 1}:")
        # Indent each feedback line by four spaces so it stands out on screen.
        print("\n".join("    " + line for line in feedback.splitlines()))

    # decide_exit() always returns BUDGET on the last round, so this is a safety net.
    return "BUDGET", f"used all {max_rounds} rounds", responses, history


if __name__ == "__main__":
    vague = "--vague" in sys.argv
    client = make_client()
    project = fresh_workspace()

    banner(f"The verify loop ({'vague' if vague else 'structured'} feedback)")
    print("Part 1 TRIGGER:   you ran this script")
    exit_name, reason, responses, history = verify_loop(client, project, vague=vague)

    banner("Part 7 STOP RULE: the exit, chosen by code")
    print(f"failing tests by round: {' -> '.join(str(n) for n in history) or '(none)'}")
    print(f"EXIT: {exit_name} - {reason}")
    # The final word is the judge's, run one more time by code.
    passed, _, counts = run_judge(project)
    print(f"VERDICT: {'FIXED' if passed else 'NOT FIXED'} (PASS {counts['passed']}  FAIL {counts['failed']})")
    print_usage(responses)
