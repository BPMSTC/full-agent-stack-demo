"""Demo step 1 (free, no model): Part 1, SYMPTOM. Read the evidence, not the claim.

We run broken case A: IssueBot with three loop checks switched off, played
by the scripted stand-in model. Then we read what the run left behind
(the trace file, the real diff, the PR files) and let code find the symptoms.

What it shows:
  the run         IssueBot's own output for case A (6 rounds, then it gives up)
  the evidence    the trace lines, the changed files and the cost, from disk
  Part 1 SYMPTOM  what the detectors found, each with the line that proves it

Run it:   python step1_symptoms.py          (case A)
          python step1_symptoms.py C        (any case from A to F)
"""

import json   # print trace lines
import sys    # read the case letter from the command line

import common
import issuebot
import layers


def main():
    """Run one broken case loudly, then show its evidence and its symptoms."""
    name = sys.argv[1].upper() if len(sys.argv) > 1 else "A"
    case = layers.CASES[name]
    common.banner(f"Case {name}: {case['title']}")
    print(f"Stand-in scenario: {case['scenario']}")
    print(f"HARNESS switches turned OFF for this case: {case['faults'] or 'none'}")

    # CODE WORK: run IssueBot. Its output is what you would see in a terminal.
    state, evidence, found = layers.run_case(name, say=print)

    common.banner("The evidence: .issuebot/traces.jsonl (one line per step)")
    for line in evidence["traces"]:
        short = {k: v for k, v in line.items() if k not in ("ts", "issue", "tokens")}
        print(json.dumps(short)[:150])
    print(f"\nFiles changed (the real diff): {evidence['changed']}")
    print(f"Files the contract allows:      {evidence['contract_files']}")
    print(f"PR files:                       {evidence['prs']}")
    print(f"Outcome:                        {state['outcome']}")

    common.banner("Part 1 SYMPTOM: what the evidence shows")
    if not found:
        print("No symptoms found.")
    for symptom in found:
        print(f"{symptom.name:15} {symptom.evidence}")
    print(f"\nHARNESS switches now back to Unit 6's defaults: {issuebot.HARNESS == issuebot.Harness()}")
    print("No model calls in this step. Cost: $0.00")


if __name__ == "__main__":
    main()
