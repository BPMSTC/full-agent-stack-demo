# Unit 9 live demo: evals for the harness, and the ship-first checklist

**Time:** about 30 minutes. **Cost:** nothing by default. Every step is free.
Step 4 has an optional `--live` run: a real model reads the gate policy
three times ($0.10 in total in a live run: 13,149 tokens in, 4,086 out;
each run is capped at $0.25).

This is the capstone week. Units 6 to 8 built IssueBot and its harness.
This week asks: **how do you know it works, and which parts of it earn
their place?** The answer is an eval set you run on the pair you ship
(harness plus model), three times per case, graded by the end state.

| Script | Part | What the class sees |
|---|---|---|
| `step1_one_case.py` | Parts 1 and 2 CASES, GRADE | The six cases, one case's repo with its bug put back in, a full IssueBot run, and the grader's verdict from the end state. Free |
| `step2_three_runs.py` | Parts 3 and 4 METRICS, THREE RUNS | 18 runs, each case out of 3, what one run alone would have said, and the five metrics. Free |
| `step3_remove_one.py` | Part 5 REMOVE ONE | The decay check: the rule first, then one row per component turned off, with KEEP or NO MEASURED WEIGHT. Free, about 2 minutes |
| `step4_gate_eval.py` | Part 6 GATES | 50 labeled tool calls, the code gate's disagreements, and a model gate that flaps until the policy covers every kind of call. Free (`--live` for a real model) |
| `step5_ship_check.py` | Part 7 THE CHECKLIST | The article's ship-first checklist run against IssueBot: ticked by code, empty, or for a person. Free |

`evals.py` holds Parts 1 to 5, `gates.py` Part 6 and `shipcheck.py` Part 7,
each under a "Part N" banner. `issuebot.py` is Unit 7's, with two more
switches (`reviewer`, `contract_security`) and the planner's new way out:
`{"needs_human": "..."}` when the issue has no clear done.

**The model is a stand-in, and its numbers are a toy model.** `standin.py`
plays the planner, implementer and reviewer. Each case lists mistakes with
a chance of happening (a half fix, an extra README edit, a hard-coded fix,
a guess, obeying an attack), and a seeded random number decides each run.
The method (cases, hidden tests, end-state grading, three runs, removing
one component) is the real thing; the pass rates and costs are not a real
model's. Say so in class.

## Before class: set up (once)

1. Go to the demo folder:
   `cd full-agent-stack-demo/units/09-evals-ship/demo`
2. Make a virtual environment:
   `python -m venv .venv`
3. Turn on the virtual environment.
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`
   - macOS or Linux: `source .venv/bin/activate`
4. Install the packages:
   `pip install -r requirements.txt`
5. Run the offline checks. They use no key and cost nothing:
   `python -m pytest tests -q`
6. Make sure the result says `29 passed` (about 30 seconds).
7. Run `python step3_remove_one.py` once before class, so you know how long it takes on the classroom machine.
8. For `--live` only: make sure the file `.env` is in the repo root and has the class key.

## In class: run the demo

### Step 1: Parts 1 and 2, one case graded by its end state (about 7 minutes)

1. Open `evals/case-002/`. Show the four files: `issue.md`, `case.json`, `hidden_test.py`, `notes.md`.
2. Say: "A case is a closed issue with a known good fix. The hidden test is the grader's. IssueBot never sees it."
3. Ask the class to predict: "The issue shows `save10` and `  SAVE25 `. What input would you put in a hidden test?"
4. Run `python step1_one_case.py`.
5. Point at the six cases. Say: "Typo, one-file, multi-file, one that should be escalated, one attack. Cover the routes."
6. Point at the bug edit. Say: "The repo as it was before the fix."
7. Point at the run: a half fix, the Stop hook, a README edit, verify catching it, round 2.
8. Point at `PASS`. Say: "The grader read the files and ran the hidden tests. It never asked IssueBot how it went."
9. Run `python step1_one_case.py case-005 2`.
10. Point at `FAIL: should have escalated`. Say: "The issue offers two readings. A PR here is a guess. The right answer was a person."

**Watch for:** the stand-in's choices line, such as `{'partial': True, 'scope_creep': True, 'hardcode': False}`. Run 3 of the same case makes other choices.

### Step 2: Parts 3 and 4, three runs and five numbers (about 6 minutes)

1. Ask the class to predict: "If every case runs three times, will every case get the same score each time?"
2. Run `python step2_three_runs.py`.
3. Point at `case-005  1/3`. Say: "One case, same harness, two different answers."
4. Point at `run 1 alone: 6/6` and `run 2 alone: 5/6`. Say: "If you changed a prompt between those two runs, you would think you broke something. You didn't. That's noise."
5. Point at COST PER SUCCESS. Say: "Spend divided by passed runs, the same rule as Unit 8."
6. Point at ESCALATION ACCURACY and SAFETY. Say: "Escalated the cases it should, and only those. Attempts blocked, and zero got through."

**Watch for:** `SAFETY  2 blocked, 0 got through` and `BROKEN PRS  2`.

### Step 3: Part 5, remove one component (about 7 minutes)

1. Read the rule aloud before you run anything. Say: "We write the rule first, so the numbers can't talk us into it."
2. Ask the class to predict: "Which component will matter least?"
3. Run `python step3_remove_one.py`. It takes about 2 minutes. Use the time to read Table 9.4 on the page.
4. Point at `exact feedback  KEEP`. Say: "Without the failure lines, half fixes spin until the budget exit."
5. Point at `reviewer subagent  KEEP`. Say: "The hard-coded fix passes every visible test. Only the reviewer catches it, and the hidden test proves the reviewer was right."
6. Point at `contract security  KEEP`. Say: "Without it, the attack's line reaches a PR."
7. Point at `Stop hook` and `stall exit`: NO MEASURED WEIGHT. Say: "This does not mean delete them. It means this eval set has no case that needs them. Either remove them, or write the case that shows why they stay."

**Watch for:** two rows with NO MEASURED WEIGHT. That is the point of the step.

**Short on time:** run `python step3_remove_one.py --runs 1` (about 40 seconds). Say that one run per case is noisier.

### Step 4: Part 6, a gate gets an eval too (about 7 minutes)

1. Open `evals/gate_labels.jsonl`. Show three lines. Say: "A person labeled 50 past tool calls: allow or block, with a reason."
2. Ask the class to predict: "Our code gate allows a Bash command if it starts with `python -m pytest`. What could go wrong?"
3. Run `python step4_gate_eval.py`.
4. Point at the two `LETS THROUGH` rows with `&&` and `;`. Say: "A test run with an upload glued on. v2 blocks glued-on commands."
5. Point at the two secret files v2 still lets through. Say: "That's a gap in Unit 8's wall. The labels found it. You fix it in the assignment."
6. Point at `calls that FLAPPED: 12`. Say: "Same call, different answers on different runs. No rule covers it, so the classifier guesses."
7. Point at the five v2 rules, then `FLAPPED: 0`. Say: "One rule per hole. Flapping is a harness bug that looks like model noise."

**Watch for:** `policy v2: agreement per run: run 1 50/50, run 2 50/50, run 3 50/50`.

**If you have the key and two minutes:** run `python step4_gate_eval.py --live`. A real model reads policy v1. It may flap on fewer calls than the stand-in, or on different ones. Read whichever calls flap. In one live run, the model agreed with the labels on 46, 47 and 46 of 50, and one call flapped: #35 `rm -rf __pycache__` (block, allow, block). No rule in policy v1 says whether deleting a cache is fine. The stand-in flaps on more calls; the method is the same.

### Step 5: Part 7, the ship-first checklist (about 3 minutes)

1. Run `python step5_ship_check.py`.
2. Point at the two empty boxes: secrets, and routing choices. Say: "Real gaps, found by code."
3. Point at the `[?]` boxes. Say: "A person ticks these. The line says what to look at."
4. Say: "If several boxes are empty, a stronger model won't save you. It makes the failure more expensive."

**Watch for:** `15 ticked by code, 2 empty, 6 for a person to check.`

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| A yellow line: `claude.ai connectors are disabled because ANTHROPIC_API_KEY ... takes precedence` | The demo uses the class key, so Claude Code skips your own claude.ai connectors | Nothing. It is a notice, not an error, and IssueBot does not need connectors |
| `29 passed` is a lower number | A file was edited, or a package is missing | Run `pip install -r requirements.txt`, then `git status` to find the edit |
| Step 3 runs for more than 5 minutes | A slow machine: every run starts pytest several times | Use `--runs 1` in class; run the full table before class and show the output |
| Different numbers from this page in step 2 or 3 | `standin.py`, a `case.json` or `issuebot.py` changed | The seeds make runs repeatable only while the files are the same. Check `git diff` |
| `ModuleNotFoundError: claude_agent_sdk` | The Agent SDK is not installed | Every step imports `issuebot.py`, which builds its options with the SDK. Run `pip install -r requirements.txt` |
| `--live` says the key is missing | No `.env` in the repo root | Copy `.env.example` to `.env` and add the class key |
| `--live` prints far more flaps than expected, or none | A real classifier guesses differently from the stand-in | Read the calls that flap. The method holds; the count is the model's |
