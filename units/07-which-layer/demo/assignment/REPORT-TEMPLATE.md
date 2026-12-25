# Unit 7 report: which layer broke in case M?

Copy this file, fill in every section, and hand it in on Blackboard with
your `my_layer.py`.

## 1. Part 1 SYMPTOM
- Paste the one line of evidence that shows what went wrong (a trace line,
  a file name from the real diff, or a line from the changed file):
- In one sentence, what did the agent claim, and what does the evidence show?

## 2. Why "scope_creep" is the wrong name
The class detectors call case M scope creep. In two or three sentences, say
why that name points at the wrong problem. (Hint: what does `test_cart.py`
decide?)

## 3. Part 2 LAYER and Part 3 OUTER FIRST
- The layer you chose:
- The article puts this symptom under LOOP, but the check that stops it is a
  wall in the harness (a PreToolUse hook). Explain in two or three sentences
  how both can be true.
- Is there an outer layer you checked first? What did you find there?

## 4. Part 4 FIX
- The switch(es) in your FIX, and the real check each one stands for
  (name the function in `issuebot.py`):
- Why you did not need more switches than that:

## 5. Part 5 REPLAY
Paste the whole output of `python assignment/mystery.py --check`.

## 6. One prompt sentence that would NOT have fixed it
Write one sentence someone might add to the implementer's prompt to stop
this, and say in one or two sentences why the check is the better fix.
