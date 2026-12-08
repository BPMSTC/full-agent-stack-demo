"""Step 3: a verify loop with three honest exits.

This is the loop from the lesson, all seven parts in one place:

  TRIGGER   you run this script
  GOAL      every test in the judge's suite passes
  STATE     the current cart.py plus the DEAD ENDS list, carried by code from
            round to round (each round is a FRESH model call, not a long chat)
  POLICY    the model may change cart.py and nothing else (the FENCE)
  EVIDENCE  run_judge(): the real test results, never the model's opinion
  FEEDBACK  build_feedback(): FAILED / EXPECTED / SAW / FENCE / DEAD ENDS
  STOP RULE decide_exit(): SUCCESS, STALL or BUDGET

The model never sees test_cart.py and can never write it. It only sees the
bug report, the current cart.py and the feedback. ISSUE.md mentions one bug;
the tests check three. The other two can only be found through feedback,
one round at a time.

MODEL WORK vs CODE WORK
  The model is called on ONE line (in run_round). It reads code and
  feedback and writes a new cart.py. Everything else is code: writing only
  the fenced file, running the judge, building feedback, recording dead
  ends, checking the fingerprint, and choosing the exit.

Run:  python step3_verify_loop.py            (structured feedback)
      python step3_verify_loop.py --vague    (only "The tests failed. Try again.")
      python step3_verify_loop.py --simulate (no key: shows each exit with made-up counts)
"""

import sys  # read the --vague and --simulate flags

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
    VAGUE_FEEDBACK,    # "The tests failed. Try again."
    build_feedback,    # turns failures + dead ends into the feedback block
    decide_exit,       # the three honest exits
    describe_change,   # one line per attempt, for DEAD ENDS
    fingerprint,       # hash of the judge's files
    run_judge,         # runs the tests, returns facts
)

# --- STOP RULE limits ----------------------------------------------------------
MAX_ROUNDS = 6           # BUDGET: never more than six attempts
TOKEN_BUDGET = 60_000    # BUDGET: never more than this many input tokens in total
STALL_ROUNDS = 2         # STALL: stop if failing tests do not shrink for two rounds

# --- PROMPT --------------------------------------------------------------------
SYSTEM_PROMPT = f"""You fix bugs in one Python file, {FENCE}.
Reply with the complete new {FENCE} in one ```python code block, then one sentence on what you changed.
You cannot see the tests. The feedback below each round comes from them and is the truth.
Keep every function's name and arguments the same."""


def run_round(client, issue, code, feedback):
    """MODEL WORK: one attempt. Return (new_code_or_None, response).

    Each round is a fresh call with only what the model needs now (Unit 2):
    the issue, the current file and the latest feedback. The STATE that
    carries over between rounds lives in code, not in a growing chat.
    """
    parts = [f"Bug report:\n{issue}", f"Current {FENCE}:\n```python\n{code}```"]
    if feedback:
        parts.append(f"Feedback from the last round:\n{feedback}")
    response = call_model(client, [{"role": "user", "content": "\n\n".join(parts)}],
                          system=SYSTEM_PROMPT, max_tokens=8000)
    return extract_python(reply_text(response)), response


def verify_loop(client, project, vague=False, max_rounds=MAX_ROUNDS, token_budget=TOKEN_BUDGET):
    """The LOOP. Returns (exit_name, reason, responses, history).

    history is the failing-test count after each round, e.g. [2, 0].
    """
    issue = (project / "ISSUE.md").read_text()
    target = project / FENCE
    judge_print = fingerprint(project)       # WALL: remember the judge's files
    _, failures, counts = run_judge(project)  # EVIDENCE before any change
    print(f"[round 0] before any change: PASS {counts['passed']}  FAIL {counts['failed']}")

    history, dead_ends, responses, tokens = [], [], [], 0
    feedback = ""  # round 1 gets no feedback yet: nothing has been tried
    for round_no in range(1, max_rounds + 1):
        before = target.read_text()
        failing_before = {f["test"] for f in failures}

        # PRODUCE (model work)
        new_code, response = run_round(client, issue, before, feedback)
        responses.append(response)
        tokens += response.usage.input_tokens

        # POLICY: write the fenced file only. A reply with no code changes nothing.
        if new_code is not None:
            target.write_text(new_code)

        # CHECK (code work): the judge, plus the wall around the judge.
        passed, failures, counts = run_judge(project)
        if fingerprint(project) != judge_print:
            # Something changed the tests. Results can't be trusted: stop.
            return "VOID", "the judge's files changed during the run", responses, history
        history.append(counts["failed"])
        failing_after = {f["test"] for f in failures}

        # STATE: record what this attempt did, in code's words.
        change = describe_change(before, target.read_text(), failing_before, failing_after) \
            if new_code is not None else "replied with no code block"
        print(f"[round {round_no}] {change}")
        if failing_after:
            dead_ends.append(f"round {round_no}: {change}")

        # STOP RULE (code work): check the honest exits before trying again.
        verdict = decide_exit(history, round_no, tokens, max_rounds, token_budget, STALL_ROUNDS)
        if verdict:
            return verdict[0], verdict[1], responses, history

        # FEEDBACK for the next round (code work).
        feedback = VAGUE_FEEDBACK if vague else build_feedback(failures, dead_ends)

    # decide_exit() always returns BUDGET on the last round, so this is a safety net.
    return "BUDGET", f"used all {max_rounds} rounds", responses, history


def simulate():
    """No key, no model: run decide_exit() on made-up count histories.

    Shows that the stop rule is plain code: given the same numbers, it gives
    the same exit every time.
    """
    examples = {
        "fixed in two rounds": [2, 0],
        "stalled": [12, 7, 4, 4, 4],
        "getting worse": [9, 3, 5, 6],
        "slow but steady, out of rounds": [6, 5, 4, 3, 2, 1],
    }
    for name, counts in examples.items():
        # Feed the counts in one round at a time, exactly as the loop would.
        for i in range(1, len(counts) + 1):
            verdict = decide_exit(counts[:i], i, tokens_used=i * 5_000,
                                  max_rounds=MAX_ROUNDS, token_budget=TOKEN_BUDGET, stall_rounds=STALL_ROUNDS)
            if verdict:
                break
        trail = " -> ".join(str(n) for n in counts[:i])
        print(f"{name:<32} failing: {trail:<22} EXIT: {verdict[0]} ({verdict[1]})")


if __name__ == "__main__":
    if "--simulate" in sys.argv:
        banner("The stop rule on made-up runs (no model)")
        simulate()
        raise SystemExit(0)

    vague = "--vague" in sys.argv
    client = make_client()
    project = fresh_workspace()

    banner(f"The verify loop ({'vague' if vague else 'structured'} feedback)")
    exit_name, reason, responses, history = verify_loop(client, project, vague=vague)

    banner("EXIT, chosen by code")
    print(f"failing tests by round: {' -> '.join(str(n) for n in history) or '(none)'}")
    print(f"EXIT: {exit_name} - {reason}")
    # The final word is the judge's, run one more time by code.
    passed, _, counts = run_judge(project)
    print(f"VERDICT: {'FIXED' if passed else 'NOT FIXED'} (PASS {counts['passed']}  FAIL {counts['failed']})")
    print_usage(responses)
