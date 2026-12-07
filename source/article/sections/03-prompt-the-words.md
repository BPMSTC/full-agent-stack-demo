# 03. Prompt: the words

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

The innermost layer. Still matters, just less than you think.

The person who built Claude Code put it simply: talk to Claude the way you'd talk to a coworker. No secret phrasing. Give it a goal and it'll figure it out.

Prompt engineering is wording, format, examples, a role, a schema for the output. The unit is one message.

Before (vague):

Summarize this doc.

After:

You are a staff engineer writing release notes for developers.

Output: 3 bullets, each under 25 words, past tense, no marketing language.

If the doc has no version number, say "Version unclear". Don't invent one.

That's a real upgrade, for one call, when the right doc is already in front of the model.

Prompt is enough when:

the task is one shot: translate, classify, format

you're prototyping and don't know the workflow yet

the failure is clearly "it misread the instructions"

Prompt is NOT enough when:

the model doesn't know your codebase → context problem

the task needs 40 tool calls → loop problem

tool calls hang or write the same thing twice → harness problem

