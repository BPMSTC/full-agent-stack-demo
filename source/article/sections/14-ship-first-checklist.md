# 14. Ship-first checklist

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

Run this before you trust an agent with real work:

CONTEXT

[ ] the map fits on one screen and points at the rest

[ ] rules at the top, stable prefix that caches

[ ] tool output is short, structured and grep-able

HARNESS

[ ] every run has a contract with a done_when the model doesn't own

[ ] decisions live in a state file, not only in the chat

[ ] the agent can run the app and check its work end to end

[ ] destructive actions are blocked by the harness, not by a sentence

[ ] secrets are unreadable and redacted

[ ] every run leaves a trace you can read in five minutes

LOOP

[ ] a check the actor can't skip or edit

[ ] feedback is the exact failure, not "try again"

[ ] every loop has a success exit, a budget exit and a stall exit

[ ] the judge is separate from the actor and calibrated on human calls

[ ] scheduled runs alert on failure

[ ] harness changes are proposed by agents and approved by people

GRAPH

[ ] each node has one job and a typed output

[ ] no edge waits for data it doesn't read

[ ] every fan-out has a join rule

[ ] side effects are safe to repeat and come after pauses

[ ] routing choices are logged

[ ] untrusted input and dangerous tools never meet in one node

EVERY MODEL UPGRADE (yes, Fable 5.2 counts)

[ ] rerun the eval set, three runs per case

[ ] remove one component at a time, keep only what holds weight

If several boxes are empty, a stronger model won't save you. It'll just make the failure more expensive.

TL;DR

Prompt makes the message clear.

Context makes the model see the right stuff.

Harness makes the agent capable.

Loop makes it honest.

Graph makes it organized.

Learning makes it better than yesterday.

The model is rarely the bottleneck anymore. The bottleneck is the space it works in, the time it gets, and the route it follows.

Build the harness first. Close the loops second. Draw the graph only when the work has real structure. And every time the model changes, check which parts you still need.

Skip a layer and you become the missing piece.

The goal was never an agent that doesn't need you. It's a system that needs you once, in the right place.

Bookmark this for the day your agent says "should pass now".

Follow @seeconvm for more.

1:00 PM · Nov 10, 2026

