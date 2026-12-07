"""Step 2: "red" is a verdict. The loop needs feedback.

An agent that hears only "the tests failed, try again" retries in the dark,
and often fails the same way again. Feedback says WHERE it is wrong, HOW it
is wrong, where it may work, and what it already tried:

  FAILED     test_ten_percent_coupon
  EXPECTED   45.0
  SAW        5.0
  FENCE      cart.py only
  DEAD ENDS  none yet

This step builds both kinds from the same real test run, so the class can
compare them. Then it adds two pretend earlier rounds, to show how DEAD ENDS
grow. All CODE WORK: no model, no key, no cost.

Run:  python step2_feedback.py
"""

from common import banner, fresh_workspace
from loop import VAGUE_FEEDBACK, build_feedback, run_judge

if __name__ == "__main__":
    project = fresh_workspace()  # all three bugs still in place

    banner("The judge runs the tests (deterministic)")
    passed, failures, counts = run_judge(project)
    print(f"PASS {counts['passed']}  FAIL {counts['failed']}")

    banner("Feedback A: a verdict only")
    print(VAGUE_FEEDBACK)

    banner("Feedback B: built by code from the same run")
    print(build_feedback(failures, dead_ends=[]))

    banner("Feedback B after two rounds that did not work")
    # Two made-up earlier attempts, written the way step 3 writes them, to show
    # what the model reads on round 3. In step 3 these lines come from real rounds.
    dead_ends = [
        "round 1: changed apply_discount -> failing 3 -> 2 (still failing: test_subtotal_rounds_to_cents, test_tax_is_a_percent)",
        "round 2: changed add_tax -> failing 2 -> 2 (still failing: test_subtotal_rounds_to_cents, test_tax_is_a_percent)",
    ]
    print(build_feedback(failures[1:], dead_ends))
    print("\nAsk: with feedback A, how would the model know there are three bugs,")
    print("not one? With feedback B, what should round 3 try that round 2 did not?")
