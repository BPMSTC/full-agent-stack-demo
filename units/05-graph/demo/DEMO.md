# Unit 5 live demo: the graph

**Time:** about 30 minutes. **Cost:** a few cents on the default model
(estimate, not measured yet: step 1 makes 1 model call and step 4 makes about
5; steps 2 and 3 and `--resume` are free).

The class sees the five parts of a graph one at a time, then all together:
a node and the edge that checks its output (Parts 1 and 2), the shape of the
work and the router (Parts 2 to 4), the gate with join rules and a pause
drill (Part 5), and the whole graph running Issue #3, which prints every
part by name.

| Script | What the class sees |
|---|---|
| `step1_node_edge.py` (Parts 1 and 2) | The scope node's exact model input, the plan it returns, and `check_plan()` accepting it. Two broken plans are rejected with no model |
| `step2_shape_router.py` (Parts 2, 3 and 4) | The early-start test on every arrow (two are habits), the waves, one state on one screen, and `route()` on five made-up states. Free |
| `step3_join_gate.py` (Part 5, join, pause) | Four join rules on the same branches, four changes through `gate_tier()`, and the pause drill: two PRs with `open_pr()`, one with `open_pr_if_missing()`. Free |
| `step4_issuebot_graph.py` (all five parts) | The full graph: scope, a fan-out to fix, audit and docs, a fix cycle, the join, the gate (it asks the class), and `PR-1.md`. `--resume` carries on from `state.json` |

`graph.py` holds the parts in page order, each under a "Part N" banner:
Part 1 `NODES` and the four model nodes, Part 2 `dependencies()`,
`edge_test()`, `waves()` and the `check_*()` edge checks, Part 3
`new_state()` and `freeze()`, Part 4 `route()`, Part 5 `GATE_RULES`,
`PATH_LABELS` and `gate()`, then `join()` and the pause-safe
`open_pr_if_missing()`. `sample_project/README.md` explains Issue #3. The
model never sees that file or `test_cart.py`.

## Before class: set up (once)

1. Install Python 3.10 or newer.
2. Clone the repo:
   `git clone https://github.com/BPMSTC/full-agent-stack-demo.git`
3. Go to the demo folder:
   `cd full-agent-stack-demo/units/05-graph/demo`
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

### Step 1: Part 1 NODE and Part 2 EDGE (about 6 minutes)

1. Open `sample_project/ISSUE.md`. Say: "Three kinds of work in one ticket: a fix, an audit and a docs line."
2. Ask the class to predict: "What must the plan say before anyone writes code?"
3. Run `python step1_node_edge.py`.
4. Point at the node card: one job, what it reads, what it writes.
5. Point at the system prompt and the message. Say: "This is everything the model reads. It sees the test names, not the tests."
6. Point at the plan. Compare it with the predictions.
7. Point at `EDGE: OK`, then at the two `REJECTED` lines. Say: "A broken plan stops here, before any other node spends a token."

### Step 2: Parts 2, 3 and 4, shape, state and router (about 6 minutes)

1. Ask the class to predict: "In the order scope, fix, audit, docs, which arrows are real?"
2. Run `python step2_shape_router.py`.
3. Point at the two `habit` lines. Say: "Nothing breaks if the audit starts before the fix. That arrow was only the order we thought of it."
4. Point at wave 2. Say: "Fix, audit and docs can run at the same time."
5. Point at the state. Say: "If you can't write the state on one screen, you don't understand the task yet."
6. Point at each router block: read, chose, why. Say: "Same state in, same choice out. The router is code, and it writes down every choice."

### Step 3: Part 5 GATE, join rules and pauses (about 6 minutes)

1. Ask the class to predict: "Fix passed, audit failed, docs timed out. Which join rules pass?"
2. Run `python step3_join_gate.py`.
3. Point at the four join lines. Say: "The rule decides, and it is written before the run."
4. Point at "a fix the model labeled docs". Say: "The model said docs. The file says pricing. Code takes the higher tier."
5. Point at the pause lines. Ask: "Which one would you want on a real repo?"

### Step 4: the whole graph, all five parts (about 10 minutes)

1. Ask the class to predict: "How many model calls will this take? Which nodes run at the same time?"
2. Run `python step4_issuebot_graph.py`.
3. Point at the fan-out line. Fix, audit and docs started together.
4. Point at the fix cycle, if there is one: the router sent fix back with the FAILED lines.
5. At the gate prompt, type `n`. Point at `VERDICT: STOPPED`.
6. Ask the class to predict: "If we resume, how many model calls will it make?"
7. Run `python step4_issuebot_graph.py --resume`. Type `y` at the gate.
8. Point at `Model calls: 0`. Say: "Every frozen node was kept. Only the gate ran again."
9. Show the model's fix next to the original code:
   `git diff --no-index sample_project/cart.py workspace/cart.py`
10. Show the docs line:
    `git diff --no-index sample_project/CHANGELOG.md workspace/CHANGELOG.md`
11. Open `workspace/PR-1.md`. Point at the audit section: the finding is reported, and `shipping.py` did not change.

### Wrap up (about 2 minutes)

1. Ask: "Where is each of the five parts in our graph?" Point at the "Part N" banners in `graph.py`.
2. Say: "Next week we build IssueBot from start to finish, one layer at a time."

## If something goes wrong

| What you see | What to do |
|---|---|
| `No ANTHROPIC_API_KEY found.` | Check that `.env` is in the repo root, not in the demo folder |
| `authentication_error` | The key is wrong or was revoked. Get a new key from the Console |
| An error that says the spend limit was reached | The class workspace hit its cap. Raise the limit in the Console, or wait for the next month |
| Step 1: `EDGE: REJECTED` on the model's plan | Use it. Read the problem aloud. Ask: "What would the fix node have done with this plan?" Run the step again for a new plan |
| Step 4: no fix cycle (the tests pass on try 1) | Normal: the model often fixes this bug on the first try. Show step 2's "fix failed once" router block for the cycle |
| Step 4: `VERDICT: STOPPED - scope failed its edge check twice` | The model's plan broke the edge check two times. Run step 1 to see why, then run step 4 again |
| Step 4: audit `REJECTED - the evidence line is not in shipping.py` | The model quoted a line that is not in the file. That is the edge check working. Run step 4 again |
| Step 4: `--resume` says "Nothing to resume" | Run step 4 without `--resume` first. `--resume` needs `workspace/state.json` |
| Step 4: the gate does not ask | The plan's labels and the changed files were all ONE-CLICK UNDO. Check `PATH_LABELS` in `graph.py`: `cart.py` should give `pricing` |

## Reset

Delete the `workspace` folder. Git ignores it. Step 4 makes a fresh copy when
it starts without `--resume`.
