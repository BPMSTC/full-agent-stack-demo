# CLAUDE.md

## What this repo is

A course module that teaches software developer students at Mid-State Technical
College how a working AI agent system is built, layer by layer:
**prompt → context → harness → loop → graph**.

The guide for the course is one source article, saved in `source/article/`:
seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in
One Course", X, Nov 10, 2026. Each course unit maps to one section of that article.

The instructor is Brent. Students are the audience for everything under `units/`.

## Source material rules

- `source/article/` is reference material. Do not edit it. Read
  `source/article/README.md` first for the outline map and known capture gaps.
- The article is someone else's work. Write our own explanations, examples and
  code. Do not paste long passages from it into student materials. Short quotes
  are fine with credit to the author.
- The article's diagrams in `source/article/images/` are for instructor
  reference. Make our own visuals for student-facing pages unless Brent says otherwise.
- Prices, model names and product features in the article change fast. Check
  current facts on the web before you put them in a unit.

## Unit structure

Every unit has exactly four parts, in this order:

1. **Theory** — the idea behind the layer: what it is, what problem it solves, and
   how it fails when it is missing.
2. **Connection** — how this unit builds on earlier units and on what students
   already know (from prior courses or everyday programming). Name the earlier unit.
3. **Live demo** — code Brent runs in front of the class. It must run start to
   finish from a clean checkout, with steps written out. Keep it small enough to
   explain in one sitting.
4. **Assignment** — something the students build or change themselves. Include
   instructions, what they hand in, and how it is graded.

## Unit plan (one unit = one week)

Each unit is one week of class. Units should be roughly equal in size, so short
article sections are merged. This plan is a proposal waiting for Brent's OK.

| Week | Unit | Article sections | Topic |
|---|---|---|---|
| 1 | 01 | 00, 01, 02 | The agent stack and why the model is not the agent (plus a short refresher: tokens, how an LLM produces text) |
| 2 | 02 | 03, 04 | Prompt and context: what the model reads on one call |
| 3 | 03 | 05 | Harness: the space the agent works in (the eight jobs) |
| 4 | 04 | 06 | Loop: checks, feedback and stop rules |
| 5 | 05 | 07, 08 | Graph: the route, and the 7-level ladder |
| 6 | 06 | 09 | Build-along: IssueBot from start to finish |
| 7 | 07 | 10 | Which layer is broken? Debugging by layer |
| 8 | 08 | 11, 12 | Security (the lethal trifecta) and money (cost per finished task) |
| 9 | 09 | 13, 14 | Evals for the harness and the ship-first checklist (capstone) |

The article's running example, IssueBot (an agent that takes a bug report, fixes
it and opens a pull request a human can merge), runs through the demos. Each
unit adds one layer to the same project, and week 6 puts the stages together.

## Writing for students

- Brent uses a Level 0–4 depth system. **Default to Level 1** unless a unit or
  Brent says otherwise. Do not ask which level to use.
  - Level 0: answer only. Level 1: beginner, plain words, analogies, little code.
    Level 2: intermediate, fully commented code. Level 3: advanced, trade-offs and
    patterns, production-style code. Level 4: expert, theory first.
- Write in plain, direct language. Define every new term the first time it shows up.
- Procedures (setup steps, demo steps, assignment directions) are numbered steps,
  one action per step.
- Students know Git, pull requests and unit tests, and have a foundational
  knowledge of AI. This is their first course that digs into how agents work.
- Brent has skills for this work. Use them when they fit: `tutorial-writer` for
  lesson content, `ste-writer` for procedures and assignment directions,
  `brent-voice` for anything written as Brent, `interactive-lesson-page` for
  HTML lesson pages.

## Delivery format

- Each unit's lesson is one **standalone HTML page** (single file, no build step).
  Pages must be interactive, colorful and visual. Follow the
  `interactive-lesson-page` skill (the WD1 page standard): real imagery, a
  hands-on practice area, and optional challenge content.
- Supporting files (demo steps, notes) can be Markdown in the repo.
- Students hand in assignments through **Blackboard**.
- **No rubrics** in any unit. Brent grades elsewhere. Assignments still say what
  to build and what to hand in.

## Demo stack

- Demos are in **Python**.
- Students use a **class API key** with a spending budget. The budget mechanism
  is not decided yet (OpenRouter is one option). Never put a key in the repo:
  read it from an environment variable, and ship a `.env.example` instead.
- Not decided yet: plain Anthropic SDK, the Claude Agent SDK, or Claude Code.
  Do not lock demos to one of these until Brent picks.

## Repo layout

```
CLAUDE.md
README.md
source/article/        reference article (read-only)
units/
  NN-topic/
    index.html         standalone lesson page: theory, connection, demo walkthrough, assignment
    demo/              Python live-demo code + DEMO.md run steps
```

## Open decisions

Ask Brent before assuming:

- Agent SDK choice for demos: Anthropic SDK, Claude Agent SDK, or Claude Code
- How the class key's budget is enforced (OpenRouter or another way)
- Final OK on the weekly unit plan above

When one of these is decided, update this file.
