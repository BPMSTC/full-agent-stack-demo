# 02. The model is not the agent

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

Most people still debug at the wrong layer.

The agent fails, so they rewrite the prompt. It fails again, so they switch the model. It fails a third time, so they buy a bigger context window.

Sometimes that works. Usually it just moves the failure somewhere else.

Three years in three ideas:

2023: the AutoGPT moment. People strung model calls together, gave them a goal and a terminal, and watched them run in circles, forget what they'd done and declare victory on half-finished work. The idea was right. The program around the calls didn't exist yet.

2025: "context engineering" replaced "prompt engineering". The job moved from the instruction to everything the model reads.

2026: the layer around the model became the product. Anthropic shipped hosted agents, OpenAI opened its Codex harness, Grok Bot put bots on their own cloud computers.

Anthropic's shortest definition of an agent is still the best one: "LLMs autonomously using tools in a loop".

The cleanest definition of a harness: remove the model from your architecture diagram. Everything still on the page is the harness.

And the three new words in one block:

HARNESS = space what the agent can do -> environment

LOOP = time what is actually true -> evidence

GRAPH = structure what happens next -> authority

The goal of this course is one sentence. When something fails, you can say "harness problem", "this loop has no stop rule" or "this graph has a fake dependency", and know what to fix first.

