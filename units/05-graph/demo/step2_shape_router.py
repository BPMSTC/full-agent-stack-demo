"""Step 2 (graph parts 2, 3 and 4, EDGE, STATE and ROUTER): the shape of the
work, then the router on made-up states. No model, so it is free.

Run from the demo folder:   python step2_shape_router.py

What the class sees:
  Part 2 EDGE    the early-start test on every arrow of the order someone
                 first thought of. Two of the six arrows are habits.
                 Then the waves: which nodes can run at the same time.
  Part 3 STATE   one state, printed on one screen.
  Part 4 ROUTER  route() on five made-up states: what it read, what it
                 chose and why. Same state in, same choice out.

Page: Fig. 5.4 (edge), Fig. 5.5 (state), Fig. 5.6 (router).
"""

import copy  # copy.deepcopy() makes a full, separate copy of a nested dict
import json  # print the state as indented JSON

from common import SAMPLE_PROJECT, banner
from graph import HABIT_CHAIN, edge_test, new_state, route, waves

# A plan like the one the scope node writes for Issue #3 (made up, so no model).
PLAN = {"summary": "apply_discount returns the discount instead of the new total.",
        "fix": {"file": "cart.py", "test_first": "test_ten_percent_coupon"},
        "audits": ["shipping.py"], "docs": True, "labels": ["pricing", "docs"]}


def made_up_states():
    """Five states from different moments of a run. Each is a full state dict."""
    start = new_state(SAMPLE_PROJECT)
    start["issue"] = start["issue"].splitlines()[0]   # keep the printout short

    planned = copy.deepcopy(start)
    planned["plan"], planned["frozen"], planned["attempts"] = PLAN, ["scope"], {"scope": 1}

    fix_failed = copy.deepcopy(planned)
    fix_failed["frozen"] += ["audit", "docs"]
    fix_failed["attempts"].update({"fix": 1, "audit": 1, "docs": 1})
    fix_failed["results"]["fix"] = {"status": "fail", "output": {"passed": False}}
    fix_failed["fix_feedback"] = ["FAILED test_cart.py::test_ten_percent_coupon - assert 4.5 == 45.0"]

    fix_out = copy.deepcopy(fix_failed)
    fix_out["attempts"]["fix"] = 3

    joined = copy.deepcopy(fix_failed)
    joined["frozen"] += ["fix", "join"]
    joined["fix_feedback"] = []

    return {"start": start, "plan written": planned, "fix failed once": fix_failed,
            "fix failed 3 times": fix_out, "branches joined": joined}


if __name__ == "__main__":
    banner("Part 2 EDGE: the early-start test on the order someone first thought of")
    print("  " + " -> ".join(HABIT_CHAIN))
    for a, b, carries in edge_test():
        verdict = f"real: {b} reads {carries}" if carries else f"habit: {b} reads nothing from {a}"
        print(f"  {a:>6} -> {b:<6} {verdict}")

    banner("Part 2 EDGE: the waves (nodes in one wave can run at the same time)")
    for number, wave in enumerate(waves(), start=1):
        print(f"  wave {number}: {', '.join(wave)}")
    print(f"\n  The chain takes {len(HABIT_CHAIN)} steps in a row. The graph takes {len(waves())} waves.")

    states = made_up_states()
    banner("Part 3 STATE: the state after 'fix failed once', on one screen")
    for key, value in states["fix failed once"].items():
        if key not in ("route_log", "gate_log"):
            # One line per key, so the whole state fits on one screen.
            print(f"  {key:<13} {json.dumps(value)}")

    banner("Part 4 ROUTER: route() on five made-up states (no model)")
    for name, state in states.items():
        chosen, read, why = route(state)
        print(f"{name}")
        print(f"  read:  {read}")
        print(f"  chose: {', '.join(chosen)}")
        print(f"  why:   {why}")

    print("\nNo model was called. Step 4 calls route() after every node and prints the same three lines.")
