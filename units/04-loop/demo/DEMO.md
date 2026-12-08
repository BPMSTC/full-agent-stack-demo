# Unit 4 live demo: the loop

**Time:** about 30 minutes. **Cost:** about 10 to 40 cents on the default model (estimate, not measured yet; steps 2 and 3 are free).

The class sees the seven parts of a loop one at a time, then all together:
a check written before the fix (Part 5), feedback built by code (Part 6), the
stop rule and the policy wall (Parts 7 and 4), and the full loop, which prints
every part by number each round.

| Script | What the class sees |
|---|---|
| `step1_red_first.py` (Part 5, EVIDENCE) | The model writes a test for `ISSUE.md`. Code runs it on the buggy code (it must be RED), applies a known one-line fix, and runs it again (it must be GREEN) |
| `step2_feedback.py` (Part 6, FEEDBACK) | One judge run turned into the verdict "The tests failed. Try again." and into FAILED / EXPECTED / SAW / FENCE / DEAD ENDS. Free |
| `step3_stop_rules.py` (Parts 7 and 4) | `decide_exit()` on four made-up runs (SUCCESS, STALL, STALL, BUDGET), then a deliberately edited test file that the fingerprint check marks VOID. Free |
| `step4_verify_loop.py` (all seven parts) | The full loop. `ISSUE.md` reports one bug; the tests check three. The model finds the other two only through feedback. Each round prints Parts 3 to 7 by number. Code picks the exit: SUCCESS, STALL or BUDGET |

`loop.py` holds the loop's parts in page order, each under a "Part N" banner:
Part 2 `GOAL`, Part 3 `describe_change()`, Part 4 `FENCE` and `fingerprint()`,
Part 5 `run_judge()`, Part 6 `build_feedback()`, Part 7 `decide_exit()`. `sample_project/README.md`
lists the three bugs. The model never sees that file or `test_cart.py`.

## Before class: set up (once)

1. Install Python 3.10 or newer.
2. Clone the repo:
   `git clone https://github.com/BPMSTC/full-agent-stack-demo.git`
3. Go to the demo folder:
   `cd full-agent-stack-demo/units/04-loop/demo`
4. Make a virtual environment:
   `python -m venv .venv`
5. Turn on the virtual environment.
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`
   - macOS or Linux: `source .venv/bin/activate`
6. Install the packages:
   `pip install -r requirements.txt`
7. Make sure the file `.env` is in the repo root and has the class key. (Unit 1, setup steps 7 and 8.)
8. Run the offline checks. They use no key and cost nothing:
   `python -m pytest tests`
9. Make sure the result says `17 passed`.

> **Key safety.** `.env` is in `.gitignore`. Do not paste the key into any
> file that Git tracks, a slide, or the chat.

## In class: run the demo

### Step 1: red first, Part 5 EVIDENCE (about 6 minutes)

1. Open `sample_project/ISSUE.md`. Ask: "How will we know when this is fixed?"
2. Run `python step1_red_first.py`.
3. Read the model's test aloud.
4. Point at `RESULT: RED`. Say: "Good. The test fails on the buggy code. It reproduces the bug."
5. Point at `RESULT: GREEN` after the one-line fix.
6. Point at the VERDICT line. Say: "A test that passes before the fix proves nothing. Watch it fail once."
7. Show `classify()`. It reads pytest's exit code. Code, not the model, decides RED or GREEN.

### Step 2: Part 6 FEEDBACK (about 5 minutes)

1. Run `python step2_feedback.py`.
2. Point at feedback A. Ask: "From this line, how many bugs are there?"
3. Point at feedback B. Read FAILED, EXPECTED and SAW for the tax test aloud. Ask: "What is the bug?"
   (Answer: 120 is 20 plus 20 times 5. The code treats 5 as a fraction, not a percent.)
4. Point at the DEAD END lines in the last block. Say: "This is memory for the loop itself."

### Step 3: Part 7 STOP RULE and Part 4 POLICY (about 5 minutes)

1. Run `python step3_stop_rules.py`. No model is called.
2. Point at each EXIT. Say: "Same numbers in, same exit out. The stop rule is code."
3. Point at "getting worse" (9, 3, 5, 6). Ask: "Why is this a STALL and not progress?"
4. Point at the two fingerprints. Say: "The script edited `test_cart.py` on purpose. The fingerprint changed, so the run is VOID."

### Step 4: the loop, all seven parts (about 12 minutes)

1. Open `step4_verify_loop.py`. Read the seven parts in the docstring.
2. Ask the class to predict: "The report names one bug. What will round 1 fix?" Write the guesses on the board.
3. Run `python step4_verify_loop.py`.
4. Point at the first four lines: Parts 1, 2, 4 and 5 (round 0) are set before the model is called.
5. Point at round 1. The model usually fixes only the reported coupon bug, because that is all it was told. Compare it with the guesses.
6. Point at "Part 6 FEEDBACK for round 2". It shows EXPECTED and SAW for the other two tests.
7. Point at round 2, then the EXIT line and the VERDICT line. Code decided, from the judge's numbers.
8. Show the model's fix next to the original code:
   `git diff --no-index sample_project/cart.py workspace/cart.py`
   Each `-` line is the buggy original and each `+` line is the model's change. Match each change to one failing test.
9. Ask the class to predict: "With only 'The tests failed. Try again.', will it still find all three bugs?"
10. Run `python step4_verify_loop.py --vague`. (It makes a fresh `workspace`, so the diff from step 8 is gone.)
11. Compare the two runs: rounds, tokens and the exit. With only a verdict, the model often stalls.

### Wrap up (about 2 minutes)

1. Show the "evidence ladder" figure on the lesson page.
2. Ask: "In our loop, where is each of the seven parts?" Point at the "Part N" banners in `loop.py`.
3. Say: "Next week: the graph. Instead of one loop, a route of steps, each with its own check."

## If something goes wrong

| What you see | What to do |
|---|---|
| `No ANTHROPIC_API_KEY found.` | Check that `.env` is in the repo root, not in the demo folder |
| `authentication_error` | The key is wrong or was revoked. Get a new key from the Console |
| An error that says the spend limit was reached | The class workspace hit its cap. Raise the limit in the Console, or wait for the next month |
| Step 1: `BROKEN CHECK` | The model's test file did not import or held no tests (often a wrong import name). Read the error aloud, then run the step again. A broken check is also a useless check: it can't fail for the right reason |
| Step 1: `USELESS CHECK` | Use it. The model's test passed on buggy code. Read it and find why it tests the wrong thing |
| Step 4: SUCCESS in round 1 | The model guessed all three bugs from the code. Say so, then run `--vague`, and show step 3's output for the other exits |
| Step 4: `BUDGET` instead of SUCCESS | The loop used all 6 rounds or 60,000 tokens while the count was still shrinking. Read the failing counts aloud: it was making progress, and code stopped it on the limit you set. Run the diff in step 8 to see how far it got |
| Step 4: `--vague` also succeeds | Possible: the model can guess. Compare tokens and rounds. Ask: "Would you bet a budget on a guess?" |
| Step 4: `VOID` | Something changed the judge's test files during the run. Delete the `workspace` folder and run again. (In step 3, VOID is expected.) |

## Reset

Delete the `workspace` folder. Git ignores it. Every script makes a fresh copy when it starts.
