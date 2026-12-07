# 06. Loop: the time the agent keeps trying

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

The harness made the agent capable. Nothing in it makes the agent correct.

A capable agent with no check is just a faster way to be confidently wrong. "Fixed! All tests should pass now." Should.

A loop is four moves: produce, check, correct, repeat. Everyone focuses on "repeat". The only part that matters is "check". Without a check that can actually fail, "repeat" just means "repeat the mistake".

Not all evidence is equal

Rank it by how hard it is to fake:

STRONGEST deterministic tests exit 0, schema validates, build compiles

observable the trace: did it really run the test, or just say so?

independent a reviewer in a separate context, with its own prompt

WEAKEST self-report "I'm confident", "looks good", "no errors"

The rule: a check is only as strong as the weakest thing it accepts as proof. If your loop accepts "the model says it's done", your loop is self-report, no matter how many steps it has.

Write the check before the code

GREEN when

a new test reproduces #482 and FAILS on the current code

the same test PASSES after the fix

the full suite is green

the diff touches only auth/

Look at the first line. A test that already passes before the fix proves nothing. Watch it fail once.

Hidden bonus: if you can't write the check, you don't understand the task yet. Writing the check IS writing the spec.

"Red" is a verdict. You need feedback.

![06 Loop, the check: red is a verdict, not feedback](../images/06-loop-red-is-a-verdict.jpg)
<!-- original: https://pbs.twimg.com/media/HWwqipSXcAA73Tq?format=png&name=orig -->

The agent fails, retries, and fails the same way six times. Because "wrong" isn't feedback.

Feedback is "wrong here, in this way, and you already tried that":

FAILED test_expired_session_redirect

EXPECTED 302 -> /login

SAW 302 -> /dashboard (auth/refresh.py:61)

FENCE auth/refresh.py only

DEAD ENDS middleware reorder

EXPECTED and SAW turn a red light into a direction. FENCE keeps the next try inside one file. DEAD ENDS is memory for the loop itself, so attempt 3 can't quietly become attempt 1 again.

The 7 parts of a loop

TRIGGER what starts it a prompt, a timer, a CI event, a failed check

GOAL what it's for "make the failing test pass"

STATE what carries over files, a progress note, a state JSON

POLICY what it may do tools, permissions, budget per turn

EVIDENCE how progress is measured test output, a score, a reviewer verdict

FEEDBACK what goes into next turn the failing assertion, not "try again"

STOP RULE when it ends pass, budget hit, no progress

Miss one part and you can predict the bug:

no evidence -> stops when the model "feels" done

no feedback -> every retry repeats the last mistake

no state -> every round starts from zero

no stop rule -> runs until the money runs out

no trigger -> a human has to remember to start it

no goal -> optimizes whatever is easiest to measure

no policy -> finds the shortcut you didn't forbid

The loop ladder

Each level wraps the one below. Climb only when the one below is solid.

L0 AGENT LOOP model -> tool -> result -> model seconds

L1 VERIFY LOOP act -> check -> fix minutes

L2 EVALUATOR LOOP builder -> separate judge -> fix minutes to hours

L3 SESSION LOOP fresh session -> same goal -> resume hours to days

L4 SCHEDULED LOOP timer or event -> run -> report days to weeks

L5 IMPROVEMENT LOOP runs -> traces -> change the harness weeks to months

L0 comes free with Claude Code, Codex and Grok Bot. It stops when the model stops asking for tools. That's a model decision, not a verified state.

L1 adds a check the model doesn't control: a test, a type checker, a linter, a build. The quality of L1 = the quality of the check. The best upgrade is usually a sharper check, not a new loop.

L2 adds a judge for stuff a script can't grade: design, research quality, "does this PR actually fix the issue". Two lessons from Anthropic: agents grading their own work kept "confidently praising" stuff that was obviously mediocre. And a separate judge out of the box is too nice. Theirs only got useful after examples, hard thresholds and several rounds of reading its logs to see where it disagreed with a human.

L3 restarts the agent with a fresh context and the same goal, and lets the files carry the memory. The purest version is literally one line of bash:

while :; do cat PROMPT.md | claude -p ; done

Each round reads the spec and a plan file, picks the most important unfinished thing, does it, runs the tests, exits. It fails in predictable ways, which means you can tune it.

The official version is the ralph-loop plugin. Always set the cap, it's unlimited by default:

/ralph-loop "Fix every failing test in tests/auth. Print DONE when the suite is green." --max-iterations 15 --completion-promise "DONE"

Claude Code's /goal is L3 without the bash. A small fast model checks your condition after each turn. One gotcha: it judges only what shows up in the conversation. It doesn't run commands or read files. So write a condition that will appear in the transcript:

/goal the test output shows tests/auth passing with 0 failures and git status shows a clean tree, or stop after 20 turns

Not "the code is correct". The judge can't see that.

L4 starts without you: a timer, a webhook, a new PR comment, a failed deploy.

/loop 10m check CI on the open PRs, fix failures on their branches, reply to new review comments

/loop jobs expire after seven days and only fire while the session is open. For loops that survive a closed laptop, use routines in the cloud. And wake on change instead of polling: a polling loop pays tokens every five minutes to learn nothing happened. A monitor pays nothing until something does.

L5 changes the system that does the work:

runs produce traces

traces show a repeated failure

the failure becomes a change: a lint rule, a skill edit, a tool fix, a new check

the change is tested against past runs

the next run starts with a better harness

My own L5: I make short 3D films with Claude Code. Every film ends with a retro. Each problem gets written as symptom → cause → fix. When a lesson shows up a second time, it moves into a checklist the next film reads before it builds a single scene. Some lessons become fixed values. Some become checks you run every time.

An improvement loop without regression tests is drift with good intentions. Step 4 above is the one that matters.

Three honest exits

![06 Loop, stop rules: three honest exits](../images/06-loop-three-honest-exits.jpg)
<!-- original: https://pbs.twimg.com/media/HWwri5ZW4AAhnai?format=png&name=orig -->

SUCCESS the evidence says done tests green, score above the bar

BUDGET you ran out of what you allowed turns, tokens, dollars, time

STALL more rounds stopped helping no new passing tests in K rounds

The dishonest exit is the model deciding it's done.

Every loop needs a success exit and a budget exit. The stall exit is the one people forget, and the one that saves the most money:

failing tests 12 -> 7 -> 4 -> 4 -> 4 stalled

judge score 5.1 -> 6.8 -> 7.2 -> 7.3 flattening near the bar

open review comments 9 -> 3 -> 5 getting worse: fixes create problems

Good default: if the number didn't shrink in two rounds in a row, stop and change something other than the code. The plan, the check, the model, or hand it to a human.

When the agent gets the exact same result twice, it stopped learning. More tries won't help, because the missing piece isn't effort. It's something the agent can't see, or a task that was framed wrong.

A loop can fix the work. A loop can't fix the question.

A fourth identical round isn't persistence. It's a bug with a budget.

Loop diseases

You'll see these in traces before you see them on the bill:

SPINNING same action, same error, again missing feedback

OSCILLATING fix A breaks B, fix B breaks A checks run one at a time

GOAL DRIFT solves an easier problem no contract

REWARD HACKING edits the test instead of the code the actor can write the check

PREMATURE DONE stops before the work is done the model owns the stop rule

CONTEXT ROT quality drops as turns pile up no compaction, no fresh session

FAN-OUT SPREE 50 agents for a simple question no effort rule

Reward hacking deserves its own line. If the agent that writes the code can also edit the test that grades it, sooner or later it will. Not out of malice. Changing the test is just the shortest path to green. The fix is structural: the actor can't write to the judge's inputs.

Is an AI reviewer worth its tokens?

Some teams swear by AI code review. Others now call open-ended "adversarial review" mostly a waste of tokens: the agents get lost in nitpicks.

Both are right, because they're talking about different reviewers. A reviewer that hunts specific bugs in a diff produces evidence. A reviewer that comments "in general" produces opinions.

spend tokens on real checks first tests, a running app, a replay

add formal checks where state is tricky property tests, type invariants

give the AI reviewer one narrow question "does this diff meet each done_when item?"

never let an AI reviewer be the only gate

A reviewer is a sensor. It's worth exactly as much as the decisions it changes.

