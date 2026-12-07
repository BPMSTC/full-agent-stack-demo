# 08. The 7-level ladder

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

![08 The ladder: which level are you on?](../images/08-ladder-which-level-are-you-on.jpg)
<!-- original: https://pbs.twimg.com/media/HWws_KnWYAA8lbq?format=png&name=orig -->

Here's the whole thing as one ladder. Each level adds one thing, fixes one thing, and breaks in a way that pushes you to the next.

LEVEL 0 chat you are everything

LEVEL 1 harness: hands it can act

LEVEL 2 harness: memory it can continue

LEVEL 3 loop: the check it can be wrong out loud

LEVEL 4 loop: feedback it can get un-wrong

LEVEL 5 graph: shape the work has the right form

LEVEL 6 graph: gates mistakes stay small

LEVEL 7 learning the same mistake never comes back

At Level 0 look who does what. Your hands run the code (harness). Your eyes decide if it worked (loop). Your head decides what's next (graph). The model is the only part of the system not doing the hard work. Fine for a one-off question. A disaster for anything you do twice.

Level 7 is where most people add one feedback arrow and stop. But every failure belongs to a layer, and a lesson only sticks on the layer that owns it:

FAILURE LESSON BECOMES LAYER

agent couldn't see production logs read-only log tool HARNESS

retried a dead approach from last week entry in the never list HARNESS (memory)

"fixed" with no reproducing test new required check LOOP

billing and admin audits overlapped new split rule GRAPH

Put a lesson on the wrong layer and it turns into advice. "Be careful not to duplicate work" in a prompt is a hope. A split rule in the splitter is structure.

And a lesson is a rule, not a transcript. You don't feed last week's logs into next week's run. You feed it the one rule those logs taught you.

Which level are you on?

SYMPTOM MISSING LEVEL

you copy-paste between chat and terminal 1 harness: hands

the agent retries things it already tried 2 harness: memory

"done" means nothing until you check it 3 loop: the check

retries burn budget on the same error 4 loop: feedback

every step is right, the whole thing is slow 5 graph: shape

one failure = rework, everything needs you 6 graph: gates

the same mistake shows up every week 7 learning

Find your first symptom from the top. That's your next level. Not the one after it.

How to climb:

You can't skip levels. Ten agents with no checks don't give you 10x output. They give you 10x cleanup. A perfect loop with no harness has nowhere to run its tests.

But you design from the middle. Before you build anything, write the Level 3 check on paper. If you can say what green means, you know which tools the harness needs to prove it, and where the graph should put its gates. If you can't say what green means, no layer will save you.

You don't need the top. Most tasks are done at Level 4. Climb only when the failure at your level costs more than building the next one.

