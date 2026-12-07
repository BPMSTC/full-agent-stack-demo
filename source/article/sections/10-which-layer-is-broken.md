# 10. Which layer is broken?

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

When something breaks, find the symptom and fix the layer, not the output.

SYMPTOM LAYER FIRST FIX

misreads the instruction wording PROMPT rewrite it, add an example

doesn't know facts it wasn't given CONTEXT CLAUDE.md, a file read, retrieval

ignores rules mid-session CONTEXT move rules to the top

picks the wrong tool CONTEXT fewer tools, clearer descriptions

gets dumber after turn 15 CONTEXT summarize or prune history

edits files it shouldn't touch HARNESS path rules, a pre-tool hook

tool output floods the context HARNESS summarize, cap, one-line errors

forgets a decision after compaction HARNESS a state file read every step

says done but tests fail LOOP a check the model doesn't control

same error, same fix, five times LOOP exact feedback + a stall exit

fix A breaks B, fix B breaks A LOOP every check, every round

edits the test to pass LOOP tests read-only for the actor

never ends LOOP a budget exit

steps wait for no reason GRAPH cut fake dependencies

one failed branch kills the run GRAPH allSettled + a join rule

duplicate PR after a resume GRAPH check before create

agents overwrite each other GRAPH ownership, worktrees, a planner

double emails / double writes HARNESS safe retries, checkpoints

hangs on a subprocess HARNESS timeouts, an off switch

can't tell what happened HARNESS traces

Rule: outer layers first. If verification never runs, no prompt edit will help.

And which layer to add next, in order:

1. Can it check its work with something it doesn't control?

no -> sensors + an L1 verify loop harness + loop

2. Does it finish tasks that fit in one session?

no -> fix the map, the tools, the context harness

3. Does it lose the thread on long tasks?

yes -> state files + an L3 session loop harness + loop

4. Does quality need judgment a script can't give?

yes -> an L2 judge with hard thresholds loop

5. Does the task have distinct steps with different needs?

yes -> draw the graph: typed edges, gates graph

6. Are there truly independent parts worth 4-15x the tokens?

yes -> fan-out or a lead + helpers graph

7. Does it keep failing the same way across runs?

yes -> an L5 loop that changes the harness loop on the harness

Most agents should stop at step 3 or 4.

The 20-failure catalog

What you'll see, and what fixes it:

HARNESS

01 WRONG FILES diff touches billing for an auth bug a map, paths in the contract

02 TOOL FLOOD quality drops after the first test run a summary wrapper, a size cap

03 LOST DECISION retries an idea the reviewer rejected "rejected" list in the state file

04 SECRET IN CONTEXT an API key in a PR description deny Read(.env), redact tool output

05 ENVIRONMENT DRIFT works locally, fails in the cloud init.sh or Dockerfile, checked at start

06 STALE RULE follows a rule the team dropped long ago owners for instruction files, decay check

07 SHARED MACHINE LEAK the triage bot used a production login separate accounts per trust level

LOOP

08 PREMATURE DONE "Fixed!" with red CI checks run by the harness

09 SPINNING same edit, same failure, five times exact error + stall exit

10 OSCILLATION lint passes, tests fail, then lint fails every check every round, join ALL

11 REWARD HACKING tests pass, the bug is still there protect-tests hook + diff check in code

12 GENEROUS JUDGE reviewer approves half a fix narrow questions, hard criteria

13 RUNAWAY BUDGET a $40 run for a one-line typo caps, a fast path for small issues

14 SILENT SCHEDULE the routine "ran" all week, did nothing alert on every failed run, a heartbeat

GRAPH

15 FAKE DEPENDENCY 12-minute run, 8 minutes waiting run independent checks in parallel

16 BROKEN JOIN run dies because an optional check timed out allSettled + a join rule

17 DUPLICATE SIDE EFFECT two identical PRs after a resume check before create

18 WRONG ROUTE a security issue took the "typo" fast path route on labels + files, log choices

19 FREE-TEXT EDGE implement ignores half the plan a typed plan object, checked in code

20 OVERLAPPING WORKERS two workers rewrote one module two ways task locks, worktrees, a planner

Look how often the fixes repeat. State outside the conversation. Checks the actor can't edit. Caps that end in a human. Code for plumbing.

The catalog is long. The cures are short.

