# Unit 7 live demo: which layer is broken?

**Time:** about 30 minutes. **Cost:** about $0.02 (measured in a live run:
3,535 tokens in, 239 out). Steps 1, 2 and 3 are free: the broken cases run with the scripted
stand-in model. Step 4 makes one Agent SDK run with no tools and one turn,
capped at $0.20.

This week we break IssueBot on purpose and fix it by layer. Unit 6's
IssueBot is back with one change: a `HARNESS` object in `issuebot.py`
whose switches turn single checks on and off. Each broken case turns some
switches off, and the class finds the damage from the evidence alone.

| Script | Part | What the class sees |
|---|---|---|
| `step1_symptoms.py` | Part 1 SYMPTOM | Case A runs: the agent says "Fixed!" six times and gives up. Then the trace lines, the real diff, and three symptoms, each with the line that proves it. Free |
| `step2_triage.py` | Parts 2 and 3 LAYER, OUTER FIRST | All six cases, each symptom with its layer and first fix. Then case F's two symptoms sorted graph first. Free |
| `step3_fix_replay.py` | Parts 4 and 5 FIX, REPLAY | Case A cleared by one fix. Case F fixed one layer at a time until nothing is left. Free |
| `step4_ask_the_model.py` | the model as a second opinion | The model reads an unlabeled transcript and names the symptom. Code checks its answer four ways. One run, about $0.05 |

`layers.py` holds the five parts in page order, each under a "Part N" banner.
`standin.py` is the scripted stand-in model, with one scenario per broken case.

| Case | What you see | Switches turned off |
|---|---|---|
| A | Same failure, six rounds | `stop_hook`, `exact_feedback`, `stall_exit`; `max_fix` = 6 |
| B | Green tests, bug still there | `test_first_proof` |
| C | A PR that also changes README.md | `diff_check` |
| D | Two PRs after a crash | `pr_check` (and a pretend crash after `open_pr`) |
| E | Lowercase fixed, spaces still broken | none: `contract_matches_issue` is a new check, off by default |
| F | Two PRs, and both change README.md | `diff_check`, `pr_check` (and the crash) |

**Where the workspace is:** as in Unit 6, the scripts copy `sample_project/`
to a folder in your system's temp folder (for example `/tmp/unit7-issuebot`
or `%TEMP%\unit7-issuebot`).

## Before class: set up (once)

1. Go to the demo folder:
   `cd full-agent-stack-demo/units/07-which-layer/demo`
2. Make a virtual environment:
   `python -m venv .venv`
3. Turn on the virtual environment.
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`
   - macOS or Linux: `source .venv/bin/activate`
4. Install the packages:
   `pip install -r requirements.txt`
5. Make sure the file `.env` is in the repo root and has the class key. (Unit 1, setup steps 7 and 8.)
6. Run the offline checks. They use no key and cost nothing:
   `python -m pytest tests -q`
7. Make sure the result says `23 passed`. (It takes about 40 seconds: each test runs IssueBot.)
8. Rehearse step 4 with no key:
   `python step4_ask_the_model.py --stand-in`

> **Key safety.** `.env` is in `.gitignore`. Do not paste the key into any
> file that Git tracks, a slide, or the chat.

## In class: run the demo

### Step 1: Part 1, SYMPTOM (about 8 minutes)

1. Say: "IssueBot from last week, with three loop checks switched off. Watch what it says, then watch what it did."
2. Ask the class to predict: "If nothing checks the agent's claim of done, what will the trace show?"
3. Run `python step1_symptoms.py`.
4. Point at the six `implement run ended` blocks. Say: "Six rounds. The same edit each time."
5. Point at the `"said": "Fixed! Lowercase codes work now."` trace lines. Then point at the `"passed": false` line under each one.
6. Say: "The claim is not evidence. The trace line from verify is."
7. Point at the three symptoms. Read the evidence after each name.
8. Run `python step1_symptoms.py C`. Point at `README.md` in the real diff and the `scope_creep` line.

**Watch for:** `HARNESS switches now back to Unit 6's defaults: True` at the end. Each case changes the switches only while it runs.

### Step 2: Parts 2 and 3, LAYER and OUTER FIRST (about 7 minutes)

1. Ask the class to predict: "Case F made two PRs, and both change README.md. Which do you fix first?"
2. Run `python step2_triage.py`.
3. Point at the table. Read one row aloud: symptom, layer, first fix.
4. Point at row E. Say: "The only PROMPT row. The contract lost a criterion, and nothing compared it with the issue."
5. Point at case F's two lines. Say: "Graph first. The duplicate PR comes from the route, so a fix to the files inside one PR can't remove it."

**Watch for:** the order line `GRAPH > LOOP > HARNESS > CONTEXT > PROMPT`. It is the article's rule, written as a list.

### Step 3: Parts 4 and 5, FIX and REPLAY (about 7 minutes)

1. Ask the class to predict: "Case A had three symptoms. How many fixes will it need?"
2. Run `python step3_fix_replay.py`.
3. Point at `Triage says fix first: premature_done` and at `after: []`. Say: "One check. All three symptoms are gone, and the cost went from $0.83 to $0.28."
4. Point at the case F rounds. Say: "One fix, replay, look again. The second symptom was still there after the first fix."
5. Open `tests/test_offline.py` and scroll to `test_replay_clears_the_case`. Say: "Every fixed case stays a test. If the symptom comes back, the build fails."

**Watch for:** `new=[]` on every replay. A fix that adds a new symptom is not done.

### Step 4: the model as a second opinion (about 8 minutes)

1. Say: "Reading a long, messy transcript is judgment. A model can help. Checking what it says is not judgment."
2. Ask the class to predict: "What could a model get wrong when it diagnoses a run?"
3. Run `python step4_ask_the_model.py`.
4. Point at the printed input. Say: "This is everything it reads: the symptom list, the format we want, the raw output. No tools, one turn."
5. Point at the model's JSON answer.
6. Point at the four check lines. Say: "Code checks that the symptom is in our table, the layer matches it, the quote is really in the output, and our own detectors agree."
7. If there is time, run `python step4_ask_the_model.py B`. Case B is harder: the transcript never says the test is weak.

**Watch for:** the `evidence line is in the output` check. A made-up quote fails it.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| A yellow line: `claude.ai connectors are disabled because ANTHROPIC_API_KEY ... takes precedence` | The demo uses the class key, so Claude Code skips your own claude.ai connectors | Nothing. It is a notice, not an error, and IssueBot does not need connectors |
| `23 passed` is lower, or tests fail with `ModuleNotFoundError: claude_agent_sdk` | The packages are not installed in this virtual environment | Turn on `.venv` and run `pip install -r requirements.txt` again |
| The tests take more than 2 minutes | Each test runs IssueBot and pytest inside it | This is normal on a slow laptop. Run one test with `python -m pytest tests -q -k triage` |
| Step 4 stops with `No ANTHROPIC_API_KEY found` | `.env` is missing or not in the repo root | Fix `.env`, or run `--stand-in` |
| Step 4 shows `[FAIL] evidence line is in the output` | The model reworded the line instead of copying it | This is the check working. Show it to the class, then run it again |
| Step 4 shows `[FAIL] layer matches the table` | The model picked another layer | Ask the class who is right. The table is the course's rule; the model's view is a second opinion |
| `PermissionError` on the workspace folder (Windows) | A file in `%TEMP%\unit7-issuebot` is open in an editor | Close the file and run the step again |
