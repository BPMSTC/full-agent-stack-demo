# Unit 3 live demo: the harness

**Time:** about 30 minutes. **Cost:** about 10 to 30 cents on the default model (estimate, not measured yet; steps 2, 3 and 5 are free).

The class sees the same model and the same loop as Unit 1 work inside a real
harness that does all eight jobs: a contract, a map, tools with short output,
context built by code, memory in a file, sensors, walls in code, and a trace.

| Script | Harness jobs | What the class sees |
|---|---|---|
| `step1_contract.py` | 1. Contract | The model turns the bug report into a JSON contract. Code checks it: keys, real files, a real test, nothing off limits |
| `step2_tool_output.py` | 3. Tools, 6. Sensors | The same tests reported two ways. The raw log is about 80 times the size of the summary. Free |
| `step3_walls.py` | 7. Walls | Five actions through `check_policy()` and one path through `safe_path()`, with no model. Free |
| `step4_harness_agent.py` | 2, 4, 5, 6 (and 1, 3, 7, 8 at work) | The exact turn-1 request (map and contract inside), then the agent run with ALLOW, ASK or DENY on every tool call, the contract check, and `PROGRESS.md`. Run it twice |
| `step5_read_trace.py` | 8. Traces | The run, read back from `trace.jsonl` in one screen. Free |

`harness.py` holds the harness itself, one labeled section per job (Job 4,
context, is built in `build_request()` in step 4). The labels and definitions match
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
9. Make sure the result says `17 passed`.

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

### Step 2: tools and sensors (about 5 minutes)

1. Ask the class: "The test tool runs on many turns. What should it send back?"
2. Run `python step2_tool_output.py`.
3. Point at the first 25 lines of tool A. Ask: "Where is the error?"
4. Point at tool B. The error is on line 2.
5. Point at the size line. Say: "Tool A's output stays in the history, so we pay for it again on every later turn."
6. Say: "Tool B is also the agent's sensor. It is how the agent sees whether its fix worked."

### Step 3: the walls, with no model (about 4 minutes)

1. Open `harness.py` and scroll to `POLICY`. Read the three deny rules aloud.
2. Run `python step3_walls.py`.
3. Point at the five `check_policy()` lines. Three are DENY, one is ASK, one is ALLOW.
4. Point at the `safe_path()` line. The agent cannot reach `../contract.json`, so it cannot change its own finish line.
5. Say: "No model was called. These are `if` checks. In step 4 every tool call goes through them first."

### Step 4: the agent inside the harness (about 10 minutes)

1. Open `sample_project/AGENTS.md`. Say: "Five lines. It says where things are and points to the files."
2. Open `step4_harness_agent.py` and show `SYSTEM_PROMPT`. Ask: "What is missing?"
   (Answer: there is no "do not edit the tests". That rule is enforced in code by check_policy(), not written in the prompt.)
3. Run `python step4_harness_agent.py`.
4. Point at "Job 4 CONTEXT". Scroll through it: the job description, the PROJECT MAP (Job 2), the CONTRACT (Job 1), the tool names (Job 3), then message 1. Say: "This is everything the model reads on turn 1."
5. Watch the agent run. If an ASK line stops the run, ask the class to vote, then type `y` or `n`.
6. Point at "Job 6 SENSORS". Each line is a `done_when` item that code tested.
7. Point at `PROGRESS.md`. Say: "The harness wrote this from the trace, not from the model's memory."
8. Run `python step4_harness_agent.py` again.
9. Point at "Job 5 MEMORY: notes from the last run". Then scroll to message 1 in "Job 4 CONTEXT": the notes are now inside it.

### Step 5: read the trace (about 4 minutes)

1. Run `python step5_read_trace.py`.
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
| Step 1: `CHECK: FAIL` | Use it. Read the problems aloud: the check caught a bad contract. Run it again, or go on: steps 3 and 4 use the sample contract if there is no `workspace/contract.json` |
| Step 4: no DENY or ASK during the agent run | Normal. A well-behaved run never touches a wall. Step 3 already showed the walls work |
| Step 4: the run waits for no reason | It is an ASK prompt. Type `y` or `n`, then press Enter. Use `--no` to skip all prompts |
| Step 4: `VERDICT: FAIL` | Use it: run step 5 and find the turn that went wrong |

## Reset

Delete the `workspace` folder. Git ignores it. Step 1 also deletes it when it starts.
