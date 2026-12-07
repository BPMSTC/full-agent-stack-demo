# 07. Graph: the route the work follows

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

Now the work is excellent, one piece at a time.

But the real ticket said: fix the login loop, check whether the billing and admin services use the same refresh helper, and update the docs.

So the agent does it in a line, in one context. Fix, then audit billing, then audit admin, then docs. The admin audit reads the billing audit's conclusions and repeats them. Every step is correct. The whole thing is slow, serial and holds exactly one opinion.

No loop tuning helps, because the problem isn't inside any step. It's between them.

Loop answers "how many times". Graph answers "in what order, and who decides".

Once a task has more than one kind of step, you have a graph whether you draw it or not. If the model picks what comes after a failed check on every run, your graph is invisible and changes every time.

The 5 parts

NODE one bounded job, one input in, one output out plan, implement, verify

EDGE a real dependency that carries data plan -> implement, with the plan object

STATE what survives between nodes issue, plan, attempts, verdicts

ROUTER picks the next edge code or model, reading state

GATE an edge that needs proof or a yes tests pass, a human approves

Most graph bugs are routing bugs or gate bugs. So make both visible: a router logs what it read and what it chose, a gate logs the evidence it accepted.

4 shapes

CHAIN A -> B -> C each step needs the previous output

ROUTER A -> (B | C | D) different states need different paths

FAN-OUT/JOIN A -> (B, C, D) -> E independent work in parallel, merged after

CYCLE A -> B -> check -> A repeat until a condition holds

That's it. Every public agent system I read for this is built from these four.

Cut fake dependencies

![07 Graph, the route: four shapes, one gate rule](../images/07-graph-four-shapes-one-gate-rule.jpg)
<!-- original: https://pbs.twimg.com/media/HWwsF5EX0AA-8VU?format=png&name=orig -->

Most arrows in a workflow aren't dependencies. They're habits: the order someone happened to think of the steps.

Run the early-start test on every arrow: what would break if B started before A finished?

If the answer is "nothing", the arrow is a habit, and every second spent waiting on it is waste. Start billing's audit before the fix lands? Nothing breaks. Start the PR before the fix lands? Yes, that arrow is real.

Second question for every edge: what exactly does the next node read from the previous one? "Nothing" = run them in parallel. "The whole conversation" = the edge is too wide and the next node pays for context it doesn't need.

Our ticket, reshaped:

-> FIX auth/refresh.py ------\

ISSUE #482 -> SCOPE -> -> AUDIT billing -------------> MERGE -> GATE -> PR

-> AUDIT admin --------------/

-> UPDATE docs --------------/

A few choices decide whether the graph helps or just looks impressive:

Cut where things fail separately. If two pieces can break for different reasons, they're two nodes. If they always break together, they're one.

Give every worker its own room. Four agents in one shared context aren't a team. They're one agent wearing four hats, and the first opinion written becomes everyone's opinion.

Same input, same output? That's code. Merging, sorting, deduping, counting. Models are for steps where a different answer could also be right.

Edges are typed objects, not free text. If implement gets a plan without test_first, the edge fails in code before a single token is spent.

Code for plumbing, model for judgment.

A loop asks "is this piece right?" A graph asks "are these the right pieces?" You need both: every FIX and AUDIT node above runs its own loop.

Every fan-out needs a join rule

Fan-out is easy. The join is where systems break. Three branches go out, two come back, one times out. Decide before it happens:

ALL every branch must succeed tests AND lint AND types

ANY first good result wins try 3 approaches, keep the first green one

QUORUM K of N must agree 3 reviewers, 2 must approve

SETTLED keep every result, good or bad research: keep what came back, note the gaps

In JavaScript that's the difference between Promise.all (dies on the first failure) and Promise.allSettled (hands you everything and lets the join decide).

Gates: freeze what passed, gate on the price of undo

Freeze what passed. Once a node's output gets through its gate, it's read-only. When something fails, only the failed node runs again. Every rerun of good work is a fresh chance to break it, for nothing in return.

Gate on the price of undo. Confidence is the model grading its own exam. Better question: if this is wrong, what does it cost to take it back?

ONE-CLICK UNDO revert a commit docs, tests, one function ships on green

CLEANUP UNDO fix what it touched shared helpers, schemas, auth flow green + trace + second opinion

NO UNDO it already happened migrations, deletes, sent emails, $ a person signs

The last tier has no score at all. Not 0.95, not 0.99. There's no number for the model to beat, so there's nothing to argue with.

The model labels the change. Code decides what the label unlocks. The model may say "this touches auth". Whether "auth" means one approval or two is written in code, before the run starts.

You're the most expensive and slowest node in the graph. Put yourself where a mistake can't be taken back, and nowhere else. In our example: the docs change ships itself, the auth fix waits for one approval on the PR, and you never read the audits unless they disagree.

Pauses run things twice

A graph that runs for an hour will get interrupted: a crash, a rate limit, a human who has to approve something. It needs to stop and resume without starting over.

The gotcha that bites everyone once (LangGraph docs say it plainly): when a run resumes, the paused node starts again from the top. So anything that happened before the pause happens twice.

WRONG open_pr() -> interrupt("approve?") two PRs after the resume

RIGHT interrupt("approve?") -> open_pr()

OR open_pr_if_missing() -> interrupt("approve?")

Anything with side effects before a pause has to be safe to run twice.

Multi-agent: when it pays and when it doesn't

The shape everyone reaches for is one lead agent splitting work across parallel helpers. It's also the one that costs the most. Anthropic's research system numbers, on their own evals:

+90% multi-agent vs single agent on their research eval

80% of the difference in results explained by token spend alone

~4x tokens an agent uses vs a chat

~15x tokens a multi-agent system uses vs a chat

Read lines two and four together. Parallel helpers are a way to spend more tokens usefully, because each one gets a clean context. So the shape pays off only when the task is worth ~15x a chat.

And the line every coding team should read twice: most coding tasks have fewer truly parallel parts than research does.

At a hundred agents on one codebase, the problem changes again. Cursor tried locks (twenty agents slowed to the speed of two or three), then no locks (agents got scared and timid), then planners + workers + a judge, then a swarm: smart planners, cheap workers. Their summary is the best description of graph engineering out there: too little structure and agents conflict, duplicate work and drift. Too much structure makes it fragile.

And the twist: the swarm won mostly because a planner never writes code, so its context never fills with low-level junk. Clean context beat parallelism.

The opposite path also works. One researcher built a 100,000-line C compiler with 16 agents in their own containers, each running Claude in a bash loop, no orchestrator. Coordination was a folder: an agent "locks" a task by writing a text file. It cost just under $20,000 over two weeks, and it compiled Linux. It worked because there was a perfect oracle: GCC compiles the same code, so any difference is a bug.

With a perfect oracle, a flat swarm can converge. Without one, you need planners and judges.

Dynamic workflows

The newest shape is a graph the model writes itself. In Claude Code, mention "workflow" and Claude writes an orchestration plan, then the plan runs as a script: fixed order, fixed fan-out, fixed joins. "A workflow moves the plan into code."

It's token-heavy. Save it for migrations, refactors and batch fixes:

use a workflow to fix every issue labeled bot-batch, one agent per issue, verify each, open one PR per issue

When a graph is the wrong answer

one step with one check use L1 inside a single agent

you can't name the nodes yet explore with one agent first, draw the graph after

every step needs all the context splitting loses info at every edge

the route changes every run that's an agent: let the model route

Test: if you can't write the state on one screen, you don't understand the task well enough to draw its graph.

