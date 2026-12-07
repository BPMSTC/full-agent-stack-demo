# 01. TL;DR: five layers on one screen

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

![01 The map: five layers, one inside another](../images/01-five-layers-one-inside-another.jpg)
<!-- original: https://pbs.twimg.com/media/HWwospLWAAAuYo6?format=png&name=orig -->

Each layer answers a different question:

Prompt: how do I word this message?

Context: what does the model see on this call?

Harness: what can the agent see, touch, remember and prove?

Loop: how does it try, check, retry and stop?

Graph: which steps exist, and who picks the next one?

LAYER UNIT OF WORK YOU DESIGN WHEN IT MATTERS

Prompt one message wording, format, examples one-shot tasks, prototypes

Context one model call the whole package it reads multi-turn agents, cost

Harness the runtime tools, walls, memory, logs anything with real access

Loop the whole run check, feedback, exits autonomy measured in hours

Graph the workflow steps, routes, gates multi-step work with stakes

They nest like boxes. The harness holds the graph. Every node of the graph runs a loop. Every turn of the loop assembles context. Context contains the prompt.

Think of it like a website. The prompt is the text on one button. Context is the page and the data loaded for it. The loop is the checkout flow. The graph is the map of all the flows. The harness is the browser, the server, the database and the login.

Confusing the layers is expensive. A team that rewrites prompts when nothing verifies the work will never fix silent failures. A team that builds a fancy harness with a vague goal burns tokens forever.

