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

## Unit map (article section → unit)

| Unit | Article section | Topic |
|---|---|---|
| 00 | 00 Intro, 01 TL;DR | Course overview: five layers on one screen |
| 01 | 02 | The model is not the agent |
| 02 | 03 | Prompt: the words |
| 03 | 04 | Context: what the model sees |
| 04 | 05 | Harness: the space (the eight jobs) |
| 05 | 06 | Loop: the time (checks, feedback, stop rules) |
| 06 | 07 | Graph: the route |
| 07 | 08 | The 7-level ladder |
| 08 | 09 | Build-along: IssueBot in 5 stages |
| 09 | 10 | Which layer is broken? (debugging by layer) |
| 10 | 11 | Security: the lethal trifecta |
| 11 | 12 | Money: cost per finished task |
| 12 | 13 | Evals for the harness |
| 13 | 14 | Ship-first checklist (capstone) |

This mapping is a draft. Brent may merge or split units.

The article's running example (IssueBot: an agent that takes a bug report, fixes
it and opens a pull request a human can merge) should run through the demos, so
each unit adds one layer to the same project.

## Writing for students

- Brent uses a Level 0–4 depth system. **Default to Level 1** unless a unit or
  Brent says otherwise. Do not ask which level to use.
  - Level 0: answer only. Level 1: beginner, plain words, analogies, little code.
    Level 2: intermediate, fully commented code. Level 3: advanced, trade-offs and
    patterns, production-style code. Level 4: expert, theory first.
- Write in plain, direct language. Define every new term the first time it shows up.
- Procedures (setup steps, demo steps, assignment directions) are numbered steps,
  one action per step.
- Brent has skills for this work. Use them when they fit: `tutorial-writer` for
  lesson content, `ste-writer` for procedures and assignment directions,
  `brent-voice` for anything written as Brent, `interactive-lesson-page` for
  HTML lesson pages.

## Repo layout

```
CLAUDE.md
README.md
source/article/        reference article (read-only)
units/                 one folder per unit (planned, layout to be confirmed)
  NN-topic/
    theory.md
    connection.md
    demo/              live-demo code + DEMO.md run steps
    assignment.md
```

## Open decisions

These are not settled yet. Ask Brent before assuming:

- Programming language and agent framework or SDK for demos
- Which model provider and API keys students use, and the budget
- Student prerequisites
- Length of each unit (class sessions or weeks)
- Format of the delivered material (Markdown, HTML pages, LMS import)
- Assignment hand-in method and grading rubric format

When one of these is decided, update this file.
