# Unit 9 report: an eval case, a gate you can trust, and the ship-first checklist

Copy this file, fill in every section, and hand it in on Blackboard with
your `case-007/` folder, `my_gate.py` and `gate_labels_b.jsonl`.

## 1. Part A: your eval case
- The hidden-test inputs you chose, and why the issue's own example is not enough:
- Which mistake in `"mistakes"` you set, and what IssueBot did about it in the three runs:

## 2. Part B: the gate
- The secret patterns you added, and why each is safe (it blocks no call the labels allow):
- Your labels for calls 108, 113, 115 and 116, with one sentence each:
- For each rule you added to `POLICY_MINE`: the kind of call it covers, and whether it flapped before.

## 3. Part C: the checklist
For each `[?]` box, write your judgment (ticked or not) and the evidence you looked at.

| Box | Ticked? | Evidence |
|---|---|---|
| | | |

For each box that is still empty, say what you would change in IssueBot to fill it.

## 4. The decay check
Demo step 3 showed the Stop hook and the stall exit with NO MEASURED WEIGHT.
Pick one. Describe an eval case that would show whether it earns its place:
the issue, the mistake the stand-in should make, and what the table would show.

## 5. Self-check
Paste the whole output of `python assignment/check_mine.py`.
