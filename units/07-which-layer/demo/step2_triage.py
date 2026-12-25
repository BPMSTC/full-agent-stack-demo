"""Demo step 2 (free, no model): Part 2 LAYER and Part 3 OUTER FIRST.

We run all six broken cases quietly, name the layer of every symptom from
SYMPTOM_TABLE, and then sort case F's two symptoms outer layer first.

What it shows:
  Part 2 LAYER        every case's symptoms, each with its layer and first fix
  Part 3 OUTER FIRST  case F has a GRAPH symptom and a HARNESS symptom: fix the graph first

Run it:   python step2_triage.py
"""

import common
import layers


def quiet(*args):
    """Throw away IssueBot's output: this step only needs the evidence."""


def main():
    """Name the layer for every case, then triage the case with two broken layers."""
    common.banner("Part 2 LAYER: symptom -> layer -> first fix (SYMPTOM_TABLE)")
    print(f"{'case':5}{'symptom':16}{'layer':9}first fix")
    for name in layers.CASES:
        _, _, found = layers.run_case(name, say=quiet)
        for symptom in found:
            layer, _, first_fix = layers.SYMPTOM_TABLE[symptom.name]
            print(f"{name:5}{symptom.name:16}{layer:9}{first_fix}")

    common.banner(f"Part 3 OUTER FIRST: check in this order: {' > '.join(layers.LAYER_ORDER)}")
    _, _, found = layers.run_case("F", say=quiet)
    print(f"Case F, as the detectors found them: {[s.name for s in found]}")
    for rank, symptom in enumerate(layers.triage(found), start=1):
        print(f"  {rank}. {layers.layer_of(symptom):8} {symptom.name:14} {symptom.evidence}")
    print("\nFix #1 first, replay, and only then look at #2 (step 3).")
    print("No model calls in this step. Cost: $0.00")


if __name__ == "__main__":
    main()
