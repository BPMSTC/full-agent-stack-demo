# Unit 5 report: the graph

Copy this file, fill it in, and hand it in on Blackboard with the other files
listed on the lesson page.

**Name:**

## Part A: run the graph

1. The plan from step 1 (paste the JSON):

2. Did the edge check accept it? (paste the EDGE line):

3. Step 4, first run (answer `n` at the gate):

| Question | Your answer |
|---|---|
| Model calls | |
| Nodes in the fan-out | |
| Fix tries (cycle) | |
| Gate tier | |
| VERDICT line | |

4. Step 4 with `--resume` (answer `y`): how many model calls? Which nodes ran? Why?

5. What did the audit report about `shipping.py`? Did `shipping.py` change? How do you know?

## Part B: the edge test on Issue #4

1. Paste your `NODES` and `HABIT_CHAIN` from `edge_test_mine.py`:

2. Paste the output of `python assignment/edge_test_mine.py`:

3. Which arrows in your chain are habits? For each one, what would break if the second node started first?

4. Which node or nodes need a gate? What tier, and why? (Use the price of undo.)

## Part C: a gate rule of your own

1. The label and path rules you added to `graph.py` (paste the code):

2. Your new offline tests (paste the test functions):

3. Output of `python -m pytest tests` (paste the last line):

4. In two or three sentences: why does this change need that tier?
