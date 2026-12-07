# Introduction and outline

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

![Cover: Prompt, Context, Harness, Loop, Graph](../images/00-cover-full-agent-stack.jpg)
<!-- original: https://pbs.twimg.com/media/HWyER8WXQAElJx8?format=png&name=orig -->

Real talk: you're not using your agent.

You ARE its loop.

It writes, you read. It says "done", you check. It breaks something, you explain what broke. Then you type again.

Almost every "autonomous" setup is a person quietly doing three jobs the system was supposed to do:

giving the model a place to work

telling it whether it was right

deciding what happens next

Here's the other version of the same story. Your agent opens a pull request. The tests are green. The issue is still open.

Nobody lied. The agent ran the tests it was given, in the repo it was given, with the rule for "done" it was given. The model did its job. Everything around the model didn't.

That "everything around" got names this year. Five of them, actually: prompt, context, harness, loop, graph.

Most write-ups put them side by side like tools on a shelf, and that's exactly why they feel confusing.

They're not a menu. They're a stack. And they're a ladder: each layer exists because the one below it breaks in a specific, predictable way.

Plot twist: Fable 5.2 dropped on November 9. Smarter, faster, 1M tokens of context. And the most common move this week will be swapping the model name and hoping. This course is what to do instead.

What's inside:

01 TL;DR: five layers on one screen

02 The model is not the agent

03 Prompt: the words

04 Context: what the model sees

05 Harness: the space

06 Loop: the time

07 Graph: the route

08 The 7-level ladder (which level are you on?)

09 Build-along: IssueBot in 5 stages

10 Which layer is broken? (symptom map + 20 failures)

11 Security: the lethal trifecta

12 Money: cost per finished task

13 Evals for the harness

14 Ship-first checklist

One example runs through all of it: a bug report comes in, and an agent has to fix it and open a PR a human can merge.

