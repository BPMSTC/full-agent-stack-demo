"""Step 3 (loop parts 4 and 7, POLICY and STOP RULE): the guard rails, with no model.

Part 4 POLICY is what each round may change. In this loop: cart.py only
(FENCE), and the judge's test files must stay the same. fingerprint() hashes
the test files before round 1 and after every round; if the hash changes,
the run is VOID. Page: FIG. 4.6.

Part 7 STOP RULE is when the loop ends. decide_exit() reads only numbers
(failing tests per round, rounds used, tokens used) and picks one of three
exits, in this order. Page: FIG. 4.9.

  SUCCESS  the judge reports 0 failing tests
  STALL    the failing count did not shrink for 2 rounds in a row
  BUDGET   out of rounds or out of tokens

This step drives both parts by hand, so the class sees them work before the
real loop in step 4:

  1. The stop rule on four made-up runs: same numbers in, same exit out.
  2. The fingerprint before and after someone edits test_cart.py: VOID.

MODEL WORK vs CODE WORK
  All CODE WORK. Hashing bytes and comparing numbers have one right answer,
  so no model, no key and no cost.

Run:  python step3_stop_rules.py
"""

from common import banner, fresh_workspace
from loop import FENCE, decide_exit, fingerprint

# --- Part 7 STOP RULE limits ---------------------------------------------------
# The same limits step 4 uses, so the made-up runs end the way a real one would.
MAX_ROUNDS = 6           # BUDGET: never more than six rounds
TOKEN_BUDGET = 60_000    # BUDGET: never more than this many input tokens in total
STALL_ROUNDS = 2         # STALL: stop if failing tests do not shrink for two rounds

# Four made-up runs: the failing-test count after each round. Each one ends
# at a different exit, so the class sees all three.
EXAMPLE_RUNS = {
    "fixed in two rounds": [2, 0],
    "stalled": [12, 7, 4, 4, 4],
    "getting worse": [9, 3, 5, 6],
    "slow but steady, out of rounds": [6, 5, 4, 3, 2, 1],
}


def simulate(runs=EXAMPLE_RUNS):
    """Part 7: feed each made-up run to decide_exit(), one round at a time.

    Returns {run name: (exit name, reason, counts seen)} so the offline tests
    can check the exits without reading printed text.
    """
    results = {}
    for name, counts in runs.items():
        # Give decide_exit() the history one round longer each time, exactly
        # as the loop does after every round, and stop at the first exit.
        for round_no in range(1, len(counts) + 1):
            verdict = decide_exit(counts[:round_no], round_no,
                                  tokens_used=round_no * 5_000,  # a made-up 5,000 tokens per round
                                  max_rounds=MAX_ROUNDS, token_budget=TOKEN_BUDGET,
                                  stall_rounds=STALL_ROUNDS)
            if verdict:
                break
        seen = counts[:round_no]
        # " -> ".join(...) turns [12, 7, 4] into "12 -> 7 -> 4" for the projector.
        trail = " -> ".join(str(n) for n in seen)
        print(f"{name:<32} failing: {trail:<27} EXIT: {verdict[0]} ({verdict[1]})")
        results[name] = (verdict[0], verdict[1], seen)
    return results


def fingerprint_drill(project):
    """Part 4: show that any change to a test file changes the fingerprint.

    Takes the fingerprint, edits test_cart.py the way a "shortcut" would
    (a test that always passes), and takes it again. Returns True if the
    loop would call this run VOID (the two fingerprints differ).
    """
    before = fingerprint(project)
    # [:12] prints only the first 12 characters; the full hash is 64.
    print(f"fingerprint before:  {before[:12]}...")
    # Replace the judge's tests with one that can never fail.
    (project / "test_cart.py").write_text("def test_everything():\n    assert True\n")
    after = fingerprint(project)
    print(f"fingerprint after:   {after[:12]}...   (test_cart.py was edited)")
    void = before != after
    print(f"run result:          {'VOID: the judge changed, so the results cannot be trusted' if void else 'OK'}")
    return void


if __name__ == "__main__":
    banner("Part 7 STOP RULE: decide_exit() on made-up runs (no model)")
    simulate()

    banner("Part 4 POLICY: what each round may change")
    print(f"FENCE: the loop writes {FENCE} and nothing else, whatever the model replies.")
    # A fresh copy of the sample project, so the drill never touches the original.
    fingerprint_drill(fresh_workspace())

    print("\nNo model was called. Step 4 runs these same checks after every round.")
