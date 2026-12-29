# Unit 6 live demo: IssueBot, built in five stages

**Time:** about 32 minutes. **Cost:** about $0.65 on the default model
(measured in a live run on `claude-opus-5-5`, December 2026: step 1 was 1 run,
89,095 tokens in and 1,211 out, $0.15; step 4 was 3 runs, 215,984 in and 3,997
out, $0.29; step 5 `--live` was 1 run, 97,335 in and 2,044 out, $0.19). Steps
2 and 3, step 5 without `--live`, and `--resume` are free. Step 4 can cost more
when verify fails and the implementer runs again. Each run has its own
`max_budget_usd`, so no single run can pass its cap.

**New this week:** the demos switch from the plain Anthropic SDK to the
**Claude Agent SDK**. It runs the agent loop for us with Claude Code's
built-in tools (Read, Edit, Write, Glob, Grep, Bash). We still write the
harness: the options, the hooks, the stop rules and the verdict.

The class builds IssueBot one stage at a time: the contract and map
(Stage 1), the sensors and verify hook (Stage 2), the walls, state and
traces (Stage 3), the graph (Stage 4), and the trigger and weekly loop
(Stage 5). Then the whole thing runs Issue #5 from issue to pull request.

| Script | What the class sees |
|---|---|
| `step1_contract.py` (Stage 1) | The map, the planner run's exact input (options, role, task), the run, the contract it wrote, `check_contract()` passing it, and three broken contracts rejected with no model |
| `step2_hooks_drill.py` (Stages 2 and 3) | Every hook called by hand: two walls deny, the lint sensor hands back a pyflakes line, the Stop hook sends the agent back once. Then a change made through Bash slips past the hooks and `verify()` catches it. Free |
| `step3_graph_drill.py` (Stage 4) | `after_verify()` on five made-up states, `stalled()`, `after_review()`, `open_pr()` run twice (one PR), and the trace lines. Free |
| `step4_issuebot.py` (all five stages) | The full run: plan, implement, verify, maybe implement again, review, `PR-5.md`, and the human gate (it asks the class). `--resume` carries on from `state.json` |
| `step5_weekly.py` (Stage 5) | `should_start()` on four events, then a week of trace lines counted by cause, and the exact prompt for the weekly fix. Free (`--live` sends it) |

`issuebot.py` holds the parts in page order, each under a "Stage N" banner.
`standin.py` is a scripted stand-in for the model: add `--stand-in` to
step 1 or step 4 to rehearse with no key and no cost.

**Where the workspace is:** step scripts copy `sample_project/` to a folder in
your system's temp folder (for example `/tmp/unit6-issuebot` or
`%TEMP%\unit6-issuebot`), not to `demo/workspace`. Claude Code reads every
`CLAUDE.md` from its folder and the folders above it; inside the repo it would
also read the course's own `CLAUDE.md`. Each script prints the path.

## Before class: set up (once)

1. Install Python 3.10 or newer.
2. Clone the repo:
   `git clone https://github.com/BPMSTC/full-agent-stack-demo.git`
3. Go to the demo folder:
   `cd full-agent-stack-demo/units/06-build-along/demo`
4. Make a virtual environment:
   `python -m venv .venv`
5. Turn on the virtual environment.
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`
   - macOS or Linux: `source .venv/bin/activate`
6. Install the packages:
   `pip install -r requirements.txt`
   (`claude-agent-sdk` brings its own copy of Claude Code. You do not need to install Claude Code separately.)
7. Make sure the file `.env` is in the repo root and has the class key. (Unit 1, setup steps 7 and 8.)
8. Run the offline checks. They use no key and cost nothing:
   `python -m pytest tests`
9. Make sure the result says `15 passed`.
10. Rehearse step 4 with no key:
    `python step4_issuebot.py --stand-in --yes`

> **Key safety.** `.env` is in `.gitignore`. Do not paste the key into any
> file that Git tracks, a slide, or the chat.

## In class: run the demo

### Step 1: Stage 1, contract and map (about 6 minutes)

1. Open `sample_project/ISSUE.md`. Read the acceptance criteria aloud.
2. Ask the class to predict: "Before the agent changes any code, what should it write down?"
3. Run `python step1_contract.py`.
4. Point at the map. Say: "Claude Code loads this by itself. It says where things are and what done means."
5. Point at the options, one line at a time. Say: "These lines are the harness. Each one is a decision we made: which tools, what happens to the others, when to stop."
6. Point at the role and the task. Say: "This is everything we add to what the model reads."
7. Point at the tool lines: it read, then wrote one file.
8. Point at the contract. Compare `done_when` with the issue: copied word for word.
9. Point at `Stage 1 CHECK: OK`, then at the three `REJECTED` lines. Say: "The model writes the contract. Code checks it before anything else runs."

### Step 2: Stages 2 and 3, sensors and walls (about 6 minutes)

1. Ask the class to predict: "If the agent tries to edit `test_cart.py`, where does it get stopped?"
2. Run `python step2_hooks_drill.py`.
3. Point at the two `DENY` lines under WALLS. Say: "A wall runs before the tool. The tool never runs, and the reason goes back to the model."
4. Point at the lint sensor's `BLOCK`. Say: "The edit already happened. The sensor hands pyflakes' own line back, so the agent fixes it on the next turn."
5. Point at the two `require_green` lines. Ask: "Why let it stop the second time?" (Without that line, a hook that keeps failing is a loop with no exit.)
6. Point at "The catch". Say: "No Edit hook saw that change. The real diff did."

### Step 3: Stage 4, the graph (about 5 minutes)

1. Ask the class to predict: "Failures went 2, 2, 2. What should happen next?"
2. Run `python step3_graph_drill.py`.
3. Point at the five `after_verify()` lines: one goes on, two try again, two escalate.
4. Point at "unclear answer → BLOCKING". Say: "Code never guesses that an unclear answer meant yes."
5. Point at the two `open_pr()` lines. Say: "Run it twice, get one PR. That is what makes resume safe."
6. Point at the trace lines. Say: "One line per step. Next week, these lines are how we find which layer broke."

### Step 4: IssueBot from issue to PR, all five stages (about 10 minutes)

1. Ask the class to predict: "How many implement rounds will this take? What could make verify fail?"
2. Run `python step4_issuebot.py`.
3. Point at the tool lines under `implement`. Point at any `Stage 3 WALL: DENY` or `Stage 2 SENSOR` line: a hook fired inside the agent's run.
   The model often tries `cat` or `ls` through Bash first. `only_pytest()` denies that, and the model goes back to Read and Glob. Say: "Claude Code would run those read-only commands without asking. The hook is what keeps Bash to the tests."
4. Point at `Stage 4 VERIFY round 1`. If it failed, read the failure line and point at the second implement round.
5. Point at `Stage 4 REVIEW`. Say: "A second agent, with read-only tools and one job."
6. At the gate prompt, type `n`. Point at `outcome: held`.
7. Ask the class to predict: "If we resume, how many agent runs will it make?"
8. Run `python step4_issuebot.py --resume`. Type `y` at the gate.
9. Point at `Agent runs: 0`. Say: "The state file remembered every step. Only the gate ran again."
10. Show the model's change next to the original code (copy the command the script printed):
    `git diff --no-index sample_project/cart.py <workspace>/cart.py`
11. Open `<workspace>/.issuebot/PR-5.md`. Point at the evidence section: every fact in it came from code.
12. Open `<workspace>/.issuebot/traces.jsonl`. Point at the cost of each step.

### Step 5: Stage 5, trigger and weekly loop (about 3 minutes)

1. Run `python step5_weekly.py`.
2. Point at the four trigger lines. Say: "A label from a stranger does not start the bot."
3. Point at the counts. Say: "Counting is code. Only the proposal needs judgment."
4. Point at the prompt. Say: "One change, a check rather than a sentence, and a person merges it."

### Wrap up (about 2 minutes)

1. Ask: "If we stopped after Stage 2, what would we still have?" (An agent that knows what done means and can't stop on red tests.)
2. Say: "Next week, something will break. We find out which layer it was."

## If something goes wrong

| What you see | What to do |
|---|---|
| A yellow line: `claude.ai connectors are disabled because ANTHROPIC_API_KEY ... takes precedence` | Nothing. It is a notice, not an error: the demo uses the class key, so Claude Code skips your own claude.ai connectors, which IssueBot does not need. |
| `No ANTHROPIC_API_KEY found.` | Check that `.env` is in the repo root, not in the demo folder |
| `CLINotFoundError` | The Agent SDK could not start its bundled Claude Code. Run `pip install --force-reinstall claude-agent-sdk` inside the virtual environment |
| `authentication_error` | The key is wrong or was revoked. Get a new key from the Console |
| An error that says the spend limit was reached | The class workspace hit its cap. Raise the limit in the Console, or wait for the next month |
| Step 1: `Stage 1 CHECK: REJECTED` | Use it. Read the problem aloud. Ask: "What would the implementer have done with this contract?" Run step 1 again |
| Step 4: verify passes on round 1 | Normal: the model often gets this one right first time. Show the round-1 failure in the stand-in run (`--stand-in`) or in step 2's catch |
| Step 4: `ESCALATE: escalated: stalled ...` | The stop rule worked. Read the failure lines in `traces.jsonl`. Run step 4 again; ask the class which layer they would change |
| Step 4: the run ends with `error_max_budget_usd` or `error_max_turns` in its output | A run hit its own cap. Verify still judges what is on disk. Raise `max_turns` in `implement_options()` only if this happens every time |
| Step 4: `--resume` fails with "No such file" | Run step 4 without `--resume` first. `--resume` needs `.issuebot/state.json` in the workspace |
| A tool call you expected is denied with no `Stage 3 WALL` line | The `deny` list in `sample_project/.claude/settings.json` blocked it before any hook ran. That is the settings wall, a layer under the hooks |

## Reset

Delete the workspace folder the scripts print (in your temp folder). Steps 1,
2, 3 and 4 make a fresh copy when they start (step 4 not with `--resume`).
