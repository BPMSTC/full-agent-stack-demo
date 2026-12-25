"""Step 1 (graph parts 1 and 2, NODE and EDGE): one model node, then the edge
that checks its output.

Run from the demo folder:   python step1_node_edge.py

What the class sees:
  Part 1 NODE   the SCOPE node: the exact message it sends to the model, and
                the plan (a JSON object) that comes back. One model call.
  Part 2 EDGE   check_plan() checks the plan in code before any other node
                runs. Then two broken plans go through the same check, with
                no model, and are rejected before a single token is spent.

Page: Fig. 5.3 (node) and Fig. 5.4 (edge).
"""

import json  # print the plan as tidy, indented JSON

from common import SAMPLE_PROJECT, banner, make_client, print_usage
from graph import NODES, SCOPE_SYSTEM, check_plan, new_state, run_scope, scope_request

# Two broken plans for the edge check. They are made up, so no model is called.
BROKEN_PLANS = {
    "no test_first": {"summary": "Coupon returns the discount.", "fix": {"file": "cart.py"},
                      "audits": [], "docs": True, "labels": ["pricing"]},
    "a file that isn't there": {"summary": "Coupon returns the discount.",
                                "fix": {"file": "checkout.py", "test_first": "test_ten_percent_coupon"},
                                "audits": ["shipping.py"], "docs": True, "labels": ["pricing", "money"]},
}


def show_node(name):
    """Print one node's card: its job, what it reads and what it writes."""
    node = NODES[name]
    print(f"Part 1 NODE:  {node.name} ({node.kind} work)")
    print(f"  job:    {node.job}")
    print(f"  reads:  {', '.join(node.reads)}")
    print(f"  writes: {node.writes}")


if __name__ == "__main__":
    client = make_client()
    # The scope node only reads, so it can read the sample project directly. Nothing is written.
    state = new_state(SAMPLE_PROJECT)

    banner("Part 1 NODE: the scope node, and the exact input the model reads")
    show_node("scope")
    print("\n--- system prompt ---")
    print(SCOPE_SYSTEM)
    print("\n--- message ---")
    print(scope_request(state)[0]["content"])

    banner("MODEL WORK: the scope node's output (the plan)")
    result = run_scope(client, state, SAMPLE_PROJECT)
    print(json.dumps(result["output"], indent=2))

    banner("Part 2 EDGE: scope -> fix, audit, docs. CODE WORK: check the plan")
    problems = check_plan(result["output"], state)
    if problems:
        print("EDGE: REJECTED - " + "; ".join(problems))
    else:
        print("EDGE: OK - the plan has every key, real files, a real test and known labels")

    banner("Part 2 EDGE: two broken plans, same check, no model")
    for name, plan in BROKEN_PLANS.items():
        found = check_plan(plan, state)
        print(f"{name:<25} EDGE: {'REJECTED - ' + '; '.join(found) if found else 'OK'}")
    print("\nA rejected plan stops here. The fix, audit and docs nodes never run, so no tokens are spent on them.")

    print_usage([result["response"]])
