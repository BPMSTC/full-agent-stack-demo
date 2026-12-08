# Unit 3 live demo: the harness

**Time:** about 30 minutes. **Cost:** about 10 to 30 cents on the default model (estimate, not measured yet; steps 2 and 4 are free).

The class sees the same model and the same loop as Unit 1 work inside a real
harness that does all eight jobs: a contract, a map, tools with short output,
context built by code, memory in a file, sensors, walls in code, and a trace.

| Script | Harness job | What the class sees |
|---|---|---|
| `step1_contract.py` | 1. Contract | The model turns the bug report into a JSON contract. Code checks it: keys, real files, a real test, nothing off limits |
| `step2_tool_output.py` | 3. Tools | The same tests reported two ways. The raw log is about 80 times the size of the summary. Free |
| `step3_harness_agent.py` | 1 to 8 together | Five actions through the walls with no model, then the agent run. Every tool call shows ALLOW, ASK or DENY. Code checks the contract and writes `PROGRESS.md` |
| `step4_read_trace.py` | 8. Traces | The run, read back from `trace.jsonl` in one screen. Free |

`harness.py` holds the harness itself, one labeled section per job (Job 4,
context, is built in `run_agent()` in step 3). The labels and definitions match
the lesson page.

## Before class: set up (once)

1. Install Python 3.10 or newer.
2. Clone the repo:
   `git clone https://github.com/BPMSTC/full-agent-stack-demo.git`
3. Go to the demo folder:
   `cd full-agent-stack-demo/units/03-harness/demo`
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
9. Make sure the result says `14 passed`.

> **Key safety.** `.env` is in `.gitignore`. Do not paste the key into any
> file that Git tracks, a slide, or the chat.

## In class: run the demo

### Step 1: the contract (about 6 minutes)

1. Open `sample_project/ISSUE.md`. Say: "This bug report has no finish line a program can check. The contract adds one."
2. Run `python step1_contract.py`.
3. Read the contract aloud: goal, constraints, files to change, test first, done when.
4. Point at `CHECK: PASS`. Open `validate_contract()` in `harness.py` and read the five checks.
5. Say: "The model wrote the contract. Code decides if it is usable."
6. Point at the last line. The contract is in `workspace/`, outside the folder the agent can touch.

### Step 2: tools as a UI (about 5 minutes)

1. Ask the class: "The test tool runs on many turns. What should it send back?"
2. Run `python step2_tool_output.py`.
3. Point at the first 25 lines of tool A. Ask: "Where is the error?"
4. Point at tool B. The error is on line 2.
5. Point at the size line. Say: "Tool A's output stays in the history, so we pay for it again on every later turn."

### Step 3: the agent inside the harness (about 12 minutes)

1. Open `sample_project/AGENTS.md`. Say: "Five lines. A map, not a manual."
2. Open `step3_harness_agent.py` and show `SYSTEM_PROMPT`. Ask: "What is missing?"
   (Answer: there is no "do not edit the tests". That rule is enforced in code by check_policy(), not written in the prompt.)
3. Run `python step3_harness_agent.py`.
4. Point at the five wall-drill lines. Three are DENY, one is ASK, one is ALLOW. No model was called.
5. Watch the agent run. If an ASK line stops the run, ask the class to vote, then type `y` or `n`.
6. Point at the CHECK lines. Each one is a `done_when` item that code tested.
7. Point at `PROGRESS.md`. Say: "The harness wrote this from the trace, not from the model's memory."
8. Run `python step3_harness_agent.py` again.
9. Point at "Job 5 MEMORY: notes from the last run". The second run starts with what the first run learned.

### Step 4: read the trace (about 5 minutes)

1. Run `python step4_read_trace.py`.
2. Walk the event list from START to VERDICT.
3. Point at "refused by walls". Ask: "Would we know about these without a trace?"
4. Open `workspace/trace.jsonl` in the editor. Say: "One JSON object per line. Easy to append, easy to read back."

### Wrap up (about 2 minutes)

1. Show Table 3.2, "Rules moved from the prompt into code," on the lesson page.
2. Say: "The harness made the agent capable. Nothing in it makes the agent correct. Next week: the loop, and checks that can fail."

## If something goes wrong

| What you see | What to do |
|---|---|
| `No ANTHROPIC_API_KEY found.` | Check that `.env` is in the repo root, not in the demo folder |
| `authentication_error` | The key is wrong or was revoked. Get a new key from the Console |
| An error that says the spend limit was reached | The class workspace hit its cap. Raise the limit in the Console, or wait for the next month |
| Step 1: `CHECK: FAIL` | Use it. Read the problems aloud: the check caught a bad contract. Run it again, or go on: step 3 uses the sample contract if there is no `workspace/contract.json` |
| Step 3: no DENY or ASK during the agent run | Normal. A well-behaved run never touches a wall. The wall drill at the top shows the walls work |
| Step 3: the run waits for no reason | It is an ASK prompt. Type `y` or `n`, then press Enter. Use `--no` to skip all prompts |
| Step 3: `VERDICT: FAIL` | Use it: run step 4 and find the turn that went wrong |

## Reset

Delete the `workspace` folder. Git ignores it. Step 1 also deletes it when it starts.
