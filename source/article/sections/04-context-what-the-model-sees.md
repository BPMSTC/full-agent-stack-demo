# 04. Context: what the model sees

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

Context engineering = designing the whole package the model reads on each call. Not just your message. Everything.

COMPONENT THE CONTEXT DECISION

system prompt what goes at the top

history keep, summarize or drop old turns

retrieved docs which chunks, how many tokens

tool list expose 3 tools or 30?

tool outputs full log or a short summary?

CLAUDE.md always-loaded project rules

skills loaded only when the task needs them

MCP results live data pulled in at call time

Four levers:

Selection: does this token earn its place?

Order: rules first, docs before the user's message

Budget: save room for the stuff that changes

Cache: keep the stable part (system + tools) identical at the top, so it caches and costs way less

Anthropic calls the context window an "attention budget". Every extra token makes the model a little worse at noticing the rest. A 1M window full of junk logs is still a junk window. Bigger windows help. They don't remove the job.

The sorting rule I use:

ALWAYS the contract, the map, the current step

ON DEMAND files, docs, skills, search results, loaded by path

COMPACTED old turns, summarized when the window fills

ISOLATED subagent work, explored in its own window, returned as 1-2K tokens

NEVER secrets, raw logs, whole folders "just in case"

"Load by path" is the move most people skip. Don't paste the file. Give the agent the path and let it read what it needs when it needs it.

Here's a context-level fix. Same boring user message, much better result:

[SYSTEM, always loaded]

Package manager: pnpm. Tests: pnpm test --filter web.

Never edit apps/mobile unless asked.

[RETRIEVED, grep hit: apps/web/lib/progress.ts lines 40-95]

{only the relevant snippet}

[TOOLS, this task only]

Read, Edit, Bash(pnpm test:*)

[USER]

Fix the failing progress test.

The user message is boring on purpose. The quality comes from what surrounds it.

Context starts to dominate when the session goes past ~10 turns, when the agent picks the wrong tool (too many tools), and when a 200K context should really be 40K.

