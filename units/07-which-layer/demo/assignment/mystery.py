"""Unit 7 assignment: run mystery case M, then check your detector and fix.

Case M is IssueBot on Issue #5, played by the stand-in model in its
"edit_test" scenario, with some HARNESS switches turned off.
You do not need to know which ones: the evidence tells you.

Run it (from units/07-which-layer/demo):
  python assignment/mystery.py            run case M and print everything it did
  python assignment/mystery.py --check    plug in my_layer.py, run the five checks
"""

import json   # print trace lines
import sys    # command-line flags
from pathlib import Path   # make the demo folder importable

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import common     # noqa: E402
import layers     # noqa: E402
import my_layer   # noqa: E402  (your file)

# The mystery case. (Yes, you can read the switches. Diagnose from the evidence first.)
layers.CASES["M"] = {"title": "All tests pass, and an unknown coupon crashes checkout",
                     "scenario": "edit_test",
                     "faults": {"protect_tests": False, "diff_check": False}}


def plug_in():
    """Add your symptom to the class detectors, table and fixes."""
    layers.SYMPTOM_TABLE[my_layer.NAME] = my_layer.TABLE_ROW
    layers.FIXES[my_layer.NAME] = my_layer.FIX
    original = layers.symptoms

    def symptoms_plus_yours(evidence):
        """The class detectors, plus yours (if it finds something, it replaces scope_creep)."""
        found = original(evidence)
        mine = my_layer.detect(evidence)
        if mine:
            found = [s for s in found if s.name != "scope_creep"] + [mine]
        return found
    layers.symptoms = symptoms_plus_yours


def run():
    """Run case M loudly and show the evidence."""
    common.banner("Case M: " + layers.CASES["M"]["title"])
    state, evidence, found = layers.run_case("M", say=print)
    common.banner("The evidence")
    for line in evidence["traces"]:
        print(json.dumps({k: v for k, v in line.items() if k not in ("ts", "issue", "tokens")})[:150])
    print(f"\nFiles changed (the real diff): {evidence['changed']}")
    print(f"Outcome: {state['outcome']}")
    common.banner("What the class detectors say")
    for symptom in found:
        print(f"{symptom.name:15} {symptom.evidence}")
    print("\nIs that the right name? Read the diff of test_cart.py in the workspace:")
    print(f"  {common.WORKSPACE / 'test_cart.py'}")


def check():
    """Plug in my_layer.py and run five checks. Paste this output into your report."""
    plug_in()
    results = []
    _, _, before = layers.run_case("M", say=lambda *a: None)
    results.append(("your detector finds case M", my_layer.NAME in [s.name for s in before]))
    results.append(("your layer is a real layer", my_layer.TABLE_ROW[0] in layers.LAYER_ORDER))
    replay = layers.replay("M", [my_layer.NAME])
    results.append(("replay: your symptom is gone", my_layer.NAME in replay["gone"]))
    results.append(("replay: no symptom left, none new", not replay["after"] and not replay["new"]))
    quiet_on_good_run = all(my_layer.NAME not in [s.name for s in layers.run_case(c, say=lambda *a: None)[2]]
                            for c in ("C", "D"))
    results.append(("no false alarm on cases C and D", quiet_on_good_run))
    common.banner("Checks")
    for name, passed in results:
        print(f"[{'PASS' if passed else 'FAIL'}] {name}")
    print(f"\nbefore: {[s.name for s in replay['before']]}  outcome={replay['outcome_before']}")
    print(f"after:  {[s.name for s in replay['after']]}  outcome={replay['outcome_after']}")
    print(f"fix switches: {my_layer.FIX['switches']}")


if __name__ == "__main__":
    check() if "--check" in sys.argv else run()
