# 09. Build-along: IssueBot in 5 stages

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

Time to build it. IssueBot takes a GitHub issue and turns it into a PR a human can merge.

INPUT a GitHub issue in a real repo

OUTPUT a reviewed pull request, merged by a human

DONE acceptance criteria pass, CI is green, the reviewer approved

Each stage adds one layer and is useful on its own. Stop after stage 2 and you already run a better agent than most people.

STAGE 1 one agent + a contract + a map harness basics

STAGE 2 sensors + a verify loop L1

STAGE 3 permissions + state + traces harness walls

STAGE 4 the graph plan, implement, verify, review, gate

STAGE 5 triggers + a weekly improvement loop L4 + L5

Stage 1: a contract and a map

# CLAUDE.md

Web app: TypeScript, Node 22, Postgres.

Run: `npm run dev`. Test: `npm test`. One test: `npm test -- -t "<name>"`.

Lint: `npm run lint`. Types: `npm run typecheck`.

Layout: src/api (routes), src/auth (login, sessions, SSO), src/ui, migrations/ (do not edit).

Definition of done for any issue:

1. A new test file reproduces the bug and fails before the fix

2. The same test passes after the fix

3. npm test, lint and typecheck pass

4. Only files listed in the contract changed

More: docs/architecture.md, docs/testing.md

Then one call writes the contract, and a second one does the work:

gh issue view 412 --json title,body > .issuebot/issue.json

claude -p "Read .issuebot/issue.json and CLAUDE.md. Write .issuebot/contract-current.json \

with goal, constraints, files_to_change, test_first and done_when. Do not change code." \

--allowedTools "Read,Write" --permission-mode acceptEdits

claude -p "Implement .issuebot/contract-current.json. Follow its done_when exactly. \

Report which done_when items you verified and how." \

--allowedTools "Read,Edit,Write,Bash,Grep,Glob" --permission-mode acceptEdits

You get: the agent knows where things are and what done means. You don't get: any proof it checked.

Stage 2: take "done" away from the model

Lint + types after every edit, so errors show up on the next turn, not at the end:

#!/bin/bash

# .claude/hooks/lint-check.sh (PostToolUse, matcher "Edit|Write")

out=$(npm run --silent lint 2>&1 && npm run --silent typecheck 2>&1)

if [ $? -ne 0 ]; then

echo "$out" | grep -E "error" | head -20 >&2

exit 2

fi

exit 0

A Stop hook that sends Claude back when it tries to finish on red tests:

#!/bin/bash

# .claude/hooks/require-green.sh (Stop)

input=$(cat)

# if this stop was already forced by a hook, let it end: no infinite loop

if [ "$(echo "$input" | jq -r '.stop_hook_active')" = "true" ]; then exit 0; fi

out=$(npm test --silent 2>&1)

if [ $? -ne 0 ]; then

echo "Tests are failing. Fix the code, not the tests. First failures:" >&2

echo "$out" | grep -E "FAIL|ERROR|expected" | head -15 >&2

exit 2

fi

exit 0

Exit code 2 is the one to know. On PreToolUse it blocks the call. On Stop it keeps Claude working and feeds your error text back as the reason.

The stop_hook_active line matters. Without it, a Stop hook that keeps failing is a loop with no exit. With it, every stop on red gets sent back once. That's a nudge, not a guarantee. Stage 4 replaces it with a check the model can't get past.

Stage 3: walls, state, traces

{

"permissions": {

"allow": ["Bash(npm test *)", "Bash(npm run *)", "Bash(git diff *)", "Bash(git status)"],

"deny": [

"Edit(./migrations/**)",

"Read(./.env)",

"Bash(git push --force *)",

"Bash(git push origin main *)"

]

}

}

Then protect the tests that define done. This hook blocks edits to any test that already exists on main. The agent can add its own new test, but can't rewrite an old one:

#!/bin/bash

# .claude/hooks/protect-tests.sh (PreToolUse, matcher "Edit|Write")

path=$(jq -r '.tool_input.file_path')

rel=$(realpath --relative-to="$CLAUDE_PROJECT_DIR" "$path")

if [[ "$rel" == tests/* ]] && git cat-file -e "main:$rel" 2>/dev/null; then

echo "Blocked: $rel is an existing test. Add a new test file instead." >&2

exit 2

fi

exit 0

If a fix really needs an old test changed, that's a human's call.

Add the state file from Job 5, read at the start of every step, and one trace line per step:

{"ts":"2026-11-10T14:02:11Z","issue":412,"step":"verify","attempt":2,"passed":false,"fail":"login-uppercase: expected 200, got 401","tokens":18234,"usd":0.41}

Catch: a hook on Edit|Write doesn't see sed -i inside Bash. So stage 4 checks the actual diff.

Stage 4: the graph

Now steps get names, and routing moves from the model into code. Code for plumbing, model for judgment. The graph runs the checks itself, and the model never reports its own test results.

Here's the skeleton in LangGraph (checkpoints and pauses are explicit there, but the same graph works as a dynamic workflow or a plain script):

MAX_FIX, MAX_REVIEW = 5, 2

def plan(s):

claude("Write .issuebot/contract-current.json from .issuebot/issue.json. "

"Copy the acceptance criteria into done_when. Do not change code.", "Read,Write")

files = check_contract() # the model wrote it, code checks it

os.remove(".issuebot/issue.json") # later nodes never see the raw issue

return {"files": files, "attempts": 0, "fail_counts": [], "rejected": []}

def verify(s): # plain code, no model

results = run_parallel(["npm test", "npm run lint", "npm run typecheck"]) # join = ALL

fails = error_lines(results)

for f in changed_files(): # the real diff, so Bash can't sneak around it

if f not in s["files"]:

fails.append(f"ERROR changed a file outside the contract: {f}")

elif f.startswith("tests/") and on_main(f):

fails.append(f"ERROR rewrote an existing test: {f}")

trace("verify", attempt=s["attempts"] + 1, passed=not fails)

return {"passed": not fails, "failures": "\n".join(fails)[:2000],

"attempts": s["attempts"] + 1, "fail_counts": s["fail_counts"] + [len(fails)]}

def stalled(c): # no fewer failures two rounds in a row

return len(c) >= 3 and c[-1] >= c[-2] >= c[-3]

def after_verify(s):

if s["passed"]:

return "review"

if s["attempts"] >= MAX_FIX or stalled(s["fail_counts"]):

return "escalate"

return "implement"

def open_pr(s): # runs before the human gate: must be safe twice

if pr_exists(s["branch"]):

return {}

push_and_create_pr(s["branch"])

return {}

def human_gate(s): # nothing before interrupt(): it reruns on resume

return {"approved": interrupt({"issue": s["issue"], "review": s["review"]}) == "approve"}

# plan -> implement -> verify -> (review | implement | escalate)

# review -> (open_pr | implement | escalate) -> ci -> human_gate -> END

What to notice:

verify is plain code. It runs tests, lint and types at once, then checks the real diff. A file outside the contract or a rewritten old test fails the round even if the agent did it through Bash.

The fix loop has all three exits: green moves on, five rounds is the budget, two rounds without fewer failures is a stall. Both of the last two end in escalate.

The model writes the contract, code checks it before anything else runs.

open_pr checks for an existing PR first, so a crash + resume never opens a second one.

CI has to be green before a human is even asked, and the merge stays with the human.

Every call leaves a trace line with its cost, and the checkpoint lives in SQLite, so a crashed run resumes where it stopped.

The reviewer is a subagent with exactly one narrow job:

---

name: issue-reviewer

description: Reviews an IssueBot diff against its contract. Use after verify passes.

tools: Read, Grep, Glob, Bash

---

You review one diff against .issuebot/contract-current.json. You never edit files.

1. Does the diff meet each done_when item? Quote the item.

2. Which done_when item has no test?

3. Which changed line could break another caller? Name the caller.

Start with BLOCKING or APPROVE, then at most 5 bullets. No style comments.

Add isolation: worktree to the frontmatter and each subagent gets its own git checkout, so parallel workers never step on each other.

Stage 5: it starts itself and improves itself

The trigger is L4: a routine on the GitHub event "issue labeled issuebot", or a CI job that runs the graph.

Review comments are untrusted text, same as issues. So they go through a gate too: only collaborators count, a model call with no tools turns each comment into a typed list of requested changes, and code drops anything that names a file outside the contract.

The improvement loop is L5, once a week:

Read the last 7 days of .issuebot/traces.jsonl and the review comments on IssueBot PRs.

1. Group failed and escalated runs by cause and count each cause.

2. For the top cause, propose ONE harness change: a lint rule, a hook, a skill edit,

a CLAUDE.md line or a tool change. Prefer a check over a sentence.

3. Show the evidence: which runs, which trace lines.

4. Replay the 5 most recent failed issues with the change on a branch and report

whether they now pass. Do not merge anything.

A human reads the proposal and the replay, then merges. The weekly loop is the only part of IssueBot that edits IssueBot, which is exactly why a human sits on its exit.

Same jobs, other tools

The names differ, the jobs don't:

MAP

Claude Code CLAUDE.md + rules that load by path

Codex AGENTS.md chain, capped at 32 KiB by default

Grok Bot the bot's job, its memory

CHECKS

Claude Code hooks, exit 2 blocks

Codex hooks

Grok Bot routines + connected apps

PERMISSIONS

Claude Code deny > ask > allow, auto mode, sandbox

Codex sandbox_mode + approval_policy

Grok Bot the vault, which apps you connect

LOOPS (L3/L4)

Claude Code /goal, ralph-loop, claude -p, /loop, routines, Monitor

Codex codex exec, exec resume, cloud tasks

Grok Bot long-running bot work, routines

GRAPH

Claude Code subagents, dynamic workflows, agent teams

Codex subagents, custom agents

Grok Bot several bots, handoffs, group chats

One Grok Bot warning: all your bots share one computer, and it's not a security boundary. If one bot has production logins in the vault, assume every bot can reach them. Grok Bot gives you a strong harness and an easy graph. The loop discipline is on you.

