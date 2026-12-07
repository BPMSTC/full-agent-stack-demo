# 12. Money: cost per finished task

> Source: seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course", X, Nov 10, 2026. Text captured as plain text; see ../README.md for capture notes.

Every graph shape is a cost model. You pick your bill when you pick your graph.

List prices per million tokens, input / output:

Fable 5.2 $8 / $40 (1M context, out Nov 9)

Sonnet 5.5 $2 / $10

Haiku 5.5 $0.10 / $0.50

Cached input is many times cheaper than fresh input, which is why a stable prompt prefix matters. Check the pricing page before you budget, these change often.

The multipliers:

agent vs chat ~4x tokens

multi-agent vs chat ~15x tokens

workers' share in a swarm 69% to 90%+ of all tokens

The third line is where the money is. If workers burn most of the tokens, the worker model sets most of the bill. In Cursor's swarm runs, the same task cost anywhere from ~$400 to over $10,000 depending on the model mix, with similar quality. Their line: few moments in a big task actually need frontier intelligence.

Smart model for decisions, cheap model for volume. For IssueBot: Fable 5.2 for plan and review, Sonnet 5.5 for implement, Haiku 5.5 for triage. That's my split, test it on your own evals.

And the rate card is the wrong number to look at:

cost per finished task = total spend across all attempts / tasks that actually passed

The clearest public example, a retro game maker from Anthropic:

SOLO one agent, 20 minutes, $9 the core game was broken

HARNESS planner + builder + judge, 6 hours, $200 a working game

$9 for a broken game isn't cheaper than $200 for a working one. It's $9 for nothing.

IssueBot's money levers, biggest first:

1. a fast path for small issues most issues are small

2. a cheaper model for implement, a stronger one for plan and review

3. caps and stall exits on every loop stop paying for spinning

4. a stable prefix: map, skills and contract identical every turn, so they cache

5. subagents only where a clean context pays for itself

And the lever that isn't about tokens at all: every failure you turn into a lint rule stops costing tokens forever.

