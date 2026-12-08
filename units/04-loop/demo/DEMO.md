# Unit 4 live demo: the loop

**Time:** about 30 minutes. **Cost:** about 10 to 40 cents on the default model (estimate, not measured yet; step 2 and `--simulate` are free).

The class sees a check written before the fix, feedback that turns "red" into
a direction, and a loop that stops for honest reasons only.

| Script | What the class sees |
|---|---|
| `step1_red_first.py` | The model writes a test for `ISSUE.md`. Code runs it on the buggy code (it must be RED), applies a known one-line fix, and runs it again (it must be GREEN) |
| `step2_feedback.py` | The same test run turned into "The tests failed. Try again." and into FAILED / EXPECTED / SAW / FENCE / DEAD ENDS. Free |
| `step3_verify_loop.py` | The full loop. `ISSUE.md` reports one bug; the tests check three. The model finds the other two only through feedback. Code picks the exit: SUCCESS, STALL or BUDGET |

`loop.py` holds the loop's parts: the judge, the feedback builder, the dead-end
recorder, the stop rule and the fingerprint wall. `sample_project/README.md`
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
9. Make sure the result says `15 passed`.

> **Key safety.** `.env` is in `.gitignore`. Do not paste the key into any
> file that Git tracks, a slide, or the chat.

## In class: run the demo

### Step 1: the check before the code (about 7 minutes)

1. Open `sample_project/ISSUE.md`. Ask: "How will we know when this is fixed?"
2. Run `python step1_red_first.py`.
3. Read the model's test aloud.
4. Point at `RESULT: RED`. Say: "Good. The test fails on the buggy code. It reproduces the bug."
5. Point at `RESULT: GREEN` after the one-line fix.
6. Point at the VERDICT line. Say: "A test that passes before the fix proves nothing. Watch it fail once."
7. Show `classify()`. It reads pytest's exit code. Code, not the model, decides RED or GREEN.

### Step 2: verdict or feedback (about 6 minutes)

1. Run `python step2_feedback.py`.
2. Point at feedback A. Ask: "From this line, how many bugs are there?"
3. Point at feedback B. Read FAILED, EXPECTED and SAW for the tax test aloud. Ask: "What is the bug?"
   (Answer: 120 is 20 plus 20 times 5. The code treats 5 as a fraction, not a percent.)
4. Point at the DEAD END lines in the last block. Say: "This is memory for the loop itself."

### Step 3: the loop (about 12 minutes)

1. Open `step3_verify_loop.py`. Read the seven parts in the docstring.
2. Run `python step3_verify_loop.py --simulate`. No model is called.
3. Point at each EXIT. Say: "Same numbers in, same exit out. The stop rule is code."
4. Run `python step3_verify_loop.py`.
5. Point at round 1. The model usually fixes only the reported coupon bug, because that is all it was told.
6. Point at round 2. The feedback showed EXPECTED and SAW for the other two tests.
7. Point at the EXIT line and the VERDICT line. The judge decided, not the model.
8. Run `python step3_verify_loop.py --vague`.
9. Compare the two runs: rounds, tokens and the exit. With only a verdict, the model often stalls.

### Wrap up (about 3 minutes)

1. Show the "evidence ladder" figure on the lesson page.
2. Ask: "In our loop, where is each of the seven parts?" Point at the docstring.
3. Say: "Next week: the graph. Instead of one loop, a route of steps, each with its own check."

## If something goes wrong

| What you see | What to do |
|---|---|
| `No ANTHROPIC_API_KEY found.` | Check that `.env` is in the repo root, not in the demo folder |
| `authentication_error` | The key is wrong or was revoked. Get a new key from the Console |
| An error that says the spend limit was reached | The class workspace hit its cap. Raise the limit in the Console, or wait for the next month |
| Step 1: `USELESS CHECK` | Use it. The model's test passed on buggy code. Read it and find why it tests the wrong thing |
| Step 3: SUCCESS in round 1 | The model guessed all three bugs from the code. Say so, then run `--vague` and the simulation to show the other exits |
| Step 3: `--vague` also succeeds | Possible: the model can guess. Compare tokens and rounds. Ask: "Would you bet a budget on a guess?" |
| Step 3: `VOID` | Something changed `test_cart.py` during the run. Run `git status` and restore the file |

## Reset

Delete the `workspace` folder. Git ignores it. Every script makes a fresh copy when it starts.
