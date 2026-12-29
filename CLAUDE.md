# CLAUDE.md

## What this repo is

A course module that teaches software developer students at Mid-State Technical
College how a working AI agent system is built, layer by layer:
**prompt → context → harness → loop → graph**.

The guide for the course is one source article (not kept in this repo):
seeco (@seeconvm), "Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in
One Course", X, Nov 10, 2026, https://x.com/seeconvm/status/2120230075496853684. Each course unit maps to one section of that article.

The instructor is Brent. Students are the audience for everything under `units/`.
Never name Brent (or anyone) in student-facing files, demo files or code: say
"in class we will..." or "your instructor" instead.

## Source material rules

- This repo is public. Never add the article's text or images to it. The README
  credits the author and links to the original post.
- The article is someone else's work. Write our own explanations, examples and
  code. Do not paste long passages from it into student materials. Short quotes
  are fine with credit to the author.
- Do not reuse the article's diagrams. Make our own visuals for student-facing pages.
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
article sections are merged. Brent approved this plan on 2026-12-07.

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

- Demos are in **Python**, and **all Python is thoroughly commented** as a rule:
  a docstring on every file and function, and a plain-words comment on every
  meaningful line or block that says what it does and why. See
  `docs/UNIT-STANDARD.md`, section 5.
- Teach the split between **model work** (judgment over messy input) and
  **code work** (deterministic jobs with one right answer, such as running
  tests, arithmetic, path checks, stop rules and the final verdict).
- Students use a **class Anthropic API key**. Its spend is capped with an
  Anthropic Console workspace spend limit (not OpenRouter). Never put a key in
  the repo: read `ANTHROPIC_API_KEY` from the environment (repo-root `.env`),
  and ship `.env.example` instead.
- SDK path (decided 2026-12-07): start with the **plain Anthropic Python SDK**,
  so students write the agent loop themselves. Later units move to the
  **Claude Agent SDK**. **Claude Code** is the tool Brent uses for demos and
  course work.
- The model name comes from `CLAUDE_MODEL` (default `claude-opus-5-5`).
- Demo conventions (common.py, workspace copy, stop rules, offline tests) are in
  `docs/UNIT-STANDARD.md`.

## Repo layout

```
CLAUDE.md
README.md
.env.example           copy to .env (git-ignored) and add the class key
docs/UNIT-STANDARD.md  the standard every unit follows (Unit 1 is the reference build)
docs/IMPECCABLE.md     how the course uses Paul Bakaus's Impeccable design toolkit
PRODUCT.md             Impeccable product record (who the pages are for, constraints)
DESIGN.md              Impeccable design system for the pages ("The Annotated Textbook")
tools/build_site.py    builds the public website (GitHub Pages) from the pages only
stack/index.html       companion site: the finished stack, component by component (reading only)
units/
  NN-topic/
    index.html         standalone lesson page: theory, connection, demo walkthrough, assignment
    demo/              Python live-demo code + DEMO.md run steps + offline tests
```

## Unit standard

Read `docs/UNIT-STANDARD.md` before building or changing a unit. It sets the
folder layout, page section order, layer colors, accessibility rules, demo
code conventions and the ship checklist. `units/01-agent-stack/` is the
reference build.

## Page design (Impeccable)

Page visuals follow Paul Bakaus's Impeccable toolkit
(https://github.com/pbakaus/impeccable). `PRODUCT.md` and `DESIGN.md` at the
repo root are its context files; read both before changing a page's look.
`DESIGN.md` ("The Annotated Textbook", chosen by Brent) is the source of truth
for how pages look. Unit 1 is its reference build.

## Decisions log

- 2026-12-07: Plain Anthropic Python SDK first, then the Claude Agent SDK;
  Claude Code as the working tool.
- 2026-12-07: Class key budget enforced with an Anthropic Console workspace
  spend limit.
- 2026-12-07: Nine-unit weekly plan approved.
- 2026-12-07: All Python code is thoroughly commented (standing rule).
- 2026-12-07: No personal names in student-facing material.
- 2026-12-07: Page design will use Paul Bakaus's Impeccable toolkit.
- 2026-12-28: The companion site (`stack/index.html`) informs and shows only, like a
  textbook: no exercises, playground or Go Further panel. When a demo's code, tools,
  limits or costs change, update its component entry there too.
- 2026-12-07: Design direction is "The Annotated Textbook" (not The Line Map
  or The Patent Plate). Pages drop the Tailwind CDN for scoped CSS.
- 2026-12-29: The site is public on GitHub Pages. `tools/build_site.py` publishes only
  `stack/index.html` (as the front page) and `units/*/index.html`. The site never
  includes demo files or notes. Everything in a page's HTML is public, comments too.
- 2026-12-29: The repo goes public so GitHub Pages can run. The source article's folder was
  removed from the current files (it stays in the Git history), and the README credits the author.

## Open decisions

Ask Brent before assuming. When one is decided, move it to the log above.

- Which unit switches the demos from the plain SDK to the Claude Agent SDK
  (proposed: Week 6, the IssueBot build-along).
- Default demo model: `claude-opus-5-5`, or a cheaper model such as
  `claude-haiku-5-5` for student runs.
