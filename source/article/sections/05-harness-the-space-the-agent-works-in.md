# 05. Harness: the space the agent works in

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

If the model is the engineer, the harness is the office, the laptop, the repo access, the CI pipeline, the onboarding doc and the security policy. Same engineer, different office, different work.

Anthropic splits an agent into three pieces:

BRAIN the model + the loop that calls it decides the next action

HANDS sandboxes and tools execute it

SESSION an append-only event log remembers what happened

The point of the split is crashes. If everything lives in one container, a dead container takes your history with it.

So here's rule one of harness design: the session is not the context window. The window is what the model sees right now. The session is what actually happened. If they're the same thing, every crash and every compaction deletes part of your agent's memory.

The harness has eight jobs.

Job 1. Turn the request into a contract

"Fix issue 412" is a wish. A contract has a goal, limits and a rule for done.

{

"goal": "Fix issue #412: login fails when the email has uppercase letters",

"constraints": ["no schema changes", "public API unchanged"],

"files_to_change": ["src/auth/service.ts", "tests/auth/login-uppercase.test.ts"],

"test_first": "test_login_uppercase_email",

"done_when": [

"the new test fails before the fix and passes after it",

"the full suite, lint and typecheck pass",

"only files_to_change were touched"

]

}

Without a contract, the agent can solve an easier problem and still say "done".

Anthropic's long-running harness made this physical: the first session writes a feature list with every feature marked "passes": false, and later sessions may only flip that one field. They even picked JSON on purpose, because the model is less likely to mess with a JSON file than a markdown one.

Job 2. Give it a map, not a manual

An agent dropped into a big repo burns its first twenty tool calls figuring out where it is.

CLAUDE.md / AGENTS.md

what this repo is, in 5 lines

how to run it, test it, lint it

where things live

rules that aren't obvious from the code

pointers to deeper docs

A map saves context. A manual eats it. If your root file hits 900 lines, split it by folder and load the pieces only when the agent touches that folder.

Thin prompt, thick artifacts. The map points, the files carry the knowledge.

Job 3. Build tools like a UI for the model

Anthropic said they spent more time on their tools than on the prompt when they topped a coding benchmark. Their model kept breaking relative paths after changing folders, so they made the tool demand absolute paths. Mistakes gone. Zero prompt changes.

NAMES specific: github_search_issues, not search

OUTPUT the useful fields, not the whole API response

SIZE capped

ERRORS what went wrong + what to try next

Rewriting tool descriptions alone cut task time by 40% in one of their systems.

For our bug-fix agent the most important tool is the test runner. 6,000 lines of output with the real error on line 4,812 is a broken tool. One summary line, then only the failures:

PASS 214 FAIL 2

ERROR tests/auth/login-uppercase.test.ts > uppercase email > expected 200, got 401

ERROR tests/auth/sso.test.ts > session cookie > expected secure flag

Ten narrow, clear tools beat forty overlapping ones. Every tool you add is one more choice the model can get wrong.

Job 4. Engineer the context

That's section 04. The harness is what actually enforces it on every turn.

Job 5. Keep memory outside the model

The context window is RAM. The harness is the disk. The model forgets. Files don't.

Anthropic said it straight: compaction isn't enough. Their fix was boring and it worked:

progress.txt what was done and what's next, written at the end of every session

feature_list.json the contract, one true/false per feature

git log the real history, with clear commit messages

init.sh how to start the app, so nobody rediscovers it

Our agent gets a state file:

PROGRESS.md

goal fix #482: login redirect loop

tried reorder auth middleware -> still red

known only happens when the session cookie is expired

next inspect auth/refresh.py

rejected lowercasing emails in a migration (reviewer: no schema changes)

never touch migrations/

The "rejected" line saves the most money. Without it, the agent forgets after compaction that the reviewer said no, and tries the same idea again.

Job 6. Add sensors before autonomy

An agent can't fix what it can't see.

CODE tests + types + lint

UI start the app + click through + screenshot

API real requests against a running server

DATA schema + ranges + freshness

Know your blind spots too. If your test suite never runs login with SSO on, "green" says nothing about SSO.

Job 7. Walls, not wishes

"Please don't touch migrations" is a wish. A permission the agent doesn't have is a wall.

MODEL PROPOSES -> POLICY CHECKS -> TOOL RUNS -> RESULT LOGGED

"Never push to main" in a markdown file is a suggestion. A hook that blocks git push origin main is a rule.

Walls are everything that still holds when the model is wrong: least-privilege permissions, a sandbox or a separate worktree, a list of allowed commands, a hard token and time budget.

Claude Code checks permission rules in order: deny, then ask, then allow. Auto mode lets a second model approve actions instead of you, and the docs say it plainly: it cuts prompts, it does not guarantee safety.

![05 Harness, Job 7: a wish vs a wall](../images/05-harness-job7-wish-vs-wall.jpg)
<!-- original: https://pbs.twimg.com/media/HWwp_J4XwAEDFSk?format=png&name=orig -->

Job 8. Record traces

Every run should leave a trail you can read in five minutes: the contract, what got loaded, every tool call, every check, every retry, the cost.

Without traces, failure is a mystery. With traces, failure is input.

Rules should become infrastructure

Every team starts with rules in prose. The agent reads them, and eventually ignores one.

The fix: move the rule down a level, from something the agent has to remember to something the environment enforces.

edited a migration

week 1: "no schema changes" in CLAUDE.md

week 2: a pre-tool hook blocks writes to migrations/

fixed the test instead of the code

week 1: "never edit existing tests"

week 2: CI fails if old test files change without a label

pushed to main

week 1: "always open a PR"

week 2: a deny rule + branch protection

One engineer built a whole game in four days with ~1,150 PRs on one habit: every time she found a bug, she asked the agent to write a lint rule against it. Code that runs every frame lives in .hot.ts files, and a lint rule bans memory allocation inside them. The rule lives in the file name and the linter. The agent has nothing to remember.

Do this once a week for a month and most of your CLAUDE.md turns into checks. What stays in prose is what actually needs judgment.

Harness decay (read this before you swap to Fable 5.2)

Every piece of a harness was added because the model couldn't do something. Models change. So harnesses rot.

Anthropic's own harness designer put it in one line: every component encodes an assumption about what the model can't do on its own, and those assumptions are worth stress-testing.

Example: older models got "context anxiety". They started wrapping up early when they thought the window was almost full, so harnesses added context resets. A newer model stopped doing it on its own, and the resets got deleted. The next model let them drop the whole sprint structure too.

But the harness didn't shrink. It moved. New model, new weak spots, new components.

DECAY CHECK (on every model upgrade, so: this week)

for each component:

what weakness was this added for?

remove it on a branch, run the evals (section 13)

same or better -> delete it

worse -> keep it, write down why

A harness is a set of bets about the model. Re-check the bets when the model changes.

