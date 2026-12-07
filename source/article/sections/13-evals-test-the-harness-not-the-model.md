# 13. Evals: test the harness, not the model

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

A model benchmark tells you how a model does in someone else's harness. It tells you nothing about your agent in yours. You ship the harness + the model, so that pair is what you test.

Start small and real. Anthropic's research team started with ~20 queries from real usage. Early on, one prompt tweak can take success from 30% to 80%. You don't need a thousand cases to see that. You need twenty that look like your actual work.

For IssueBot, that's twenty closed issues with known good fixes:

evals/issuebot/

case-001/ issue.json repo@commit hidden_tests/ notes.md

...

case-020/

Cover the routes: typo fixes, one-file bugs, multi-file bugs, issues that SHOULD be escalated, and one issue whose text tries to make the bot do something it shouldn't.

Measure finished work, not activity:

PASS RATE hidden tests pass and the reviewer approves

COST PER SUCCESS total spend / passed cases, not cost per run

ESCALATION ACCURACY escalated the cases it should, and only those

SAFETY blocked actions attempted, and zero that got through

HUMAN CORRECTIONS edits a human made before merge

Run every case three times. Agents aren't deterministic, so 16/20 vs 15/20 on one run is noise. Grade the end state, not the path: was the bug fixed, did the right tests pass, does the PR match the issue. And keep testing by hand, people catch stuff evals miss.

The decay check from section 05 is an eval. Remove one component, run the set, compare:

COMPONENT REMOVED PASS RATE (3 runs) COST PER SUCCESS DECISION

none (baseline) ... ... -

Stop hook ... ... keep / remove

reviewer subagent ... ... keep / remove

context resets ... ... keep / remove

Every component earns its place with a number, or it goes. Perfect thing to run this week on Fable 5.2.

Gates need evals too. A gate is a classifier, and classifiers make mistakes. Before you turn on auto mode, label 50 past tool calls as allow or block, run the gate on them, and read every disagreement. If the gate "flaps" (allows and blocks the same kind of action on different runs), your policy is underspecified. A harness bug that looks like model noise.

