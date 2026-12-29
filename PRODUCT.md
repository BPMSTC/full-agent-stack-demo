# Product

<!-- impeccable:product-schema 1 -->

<!-- Written for Impeccable (https://github.com/pbakaus/impeccable) from facts the
     instructor confirmed in the project thread on 2026-12-07. Lines marked
     (inferred) were not asked directly; confirm or correct them. -->

## Platform

web

## Stack

Static HTML/CSS/JS. One self-contained `index.html` per unit, no build step.
highlight.js 11.9.0 from cdnjs and fonts from Google Fonts are the only shared
resources; page CSS is hand-written and scoped from the `DESIGN.md` tokens. Live demos are Python 3.10+ on the plain Anthropic Python SDK.

## Users

Software developer students at Mid-State Technical College (Wisconsin). They
know Git, pull requests, unit tests and the basics of AI, and this is their first
course that digs into how AI agents work. They read each lesson page on a laptop
or lab computer, before class and while doing the weekly assignment (inferred:
some read on phones). The instructor uses the same page in class to frame the
live demo.

## Product Purpose

A nine-week course, one unit per week, that teaches how a working AI agent
system is built, layer by layer: prompt, context, harness, loop, graph. Each
unit page has four parts in a fixed order: theory, connection to what students
already know, a live-demo walkthrough, and an assignment. Success: a student can
look at a failing agent and name which layer is broken and what to fix first.

## Positioning

The course follows one running example, IssueBot (an agent that takes a bug
report, fixes it, and opens a pull request a human can merge), and adds exactly
one layer to it each week. Students watch the same model fail alone and succeed
inside the layers built around it. It teaches the split between non-deterministic
model work and deterministic code work as an architecture decision.

## Operating Context

Pages are opened in a browser as standalone files and are also pasted into
Blackboard Ultra, which can render them as a fragment inside a light LMS shell
and may strip the document head. Students hand in assignments on Blackboard.
In class, the instructor projects the page and runs the Python demo scripts.

## Capabilities and Constraints

- Every unit page is one standalone HTML file with no build step.
- All page CSS is scoped under one `.bb-shell` wrapper. No `position: fixed`,
  no `100vh`, no viewport-level backgrounds.
- Level 1 writing by default (plain words, every term defined, prose over bullet
  lists); procedures are numbered steps, one action per step.
- No quizzes, tests or knowledge checks on the page. No rubrics anywhere.
- No personal names in student-facing material ("in class we will...").
- Prices and model names are checked on the web before they appear, and dated.
- The source article (seeco, "Prompt, Context, Harness, Loop, Graph", Nov 2026)
  is reference only: original explanations, examples, code and diagrams.

## Brand Commitments

- The WD1 page standard is binding: every page has real imagery (a credited
  photo or engraving, plus original inline SVG diagrams), a hands-on practice
  playground with free input and live output, and an optional Go Further panel.
- Pages must be interactive, colorful and visual.
- Callout meanings are fixed: amber = best practice, purple = Did You Know,
  blue/emerald = info and success, indigo/teal = Go Further.
- The five layers each keep one color in every unit (prompt, context, harness,
  loop, graph), and the model has its own neutral color. Color always appears
  with the layer's name.
- Required sections on every page: main content, an aside callout, Did You Know,
  For More Information (3 or more described links), and a visual.

## Evidence on Hand

- The source article: linked and credited in `README.md`, not kept in this repo.
  Do not reuse its text or diagrams on student pages.
- `units/01-agent-stack/`: the first finished unit (page, demo, assignment).
- Public-domain engraving of the Turk (Racknitz, 1789) via Wikimedia Commons,
  used in Unit 1.
- No student work, testimonials or outcome data yet. Do not invent any.

## Product Principles

1. The model is not the agent: every page keeps the layers around the model visible.
2. Show, then explain: a real run or a hands-on control comes before the abstraction.
3. Code does what has one right answer; the model does what needs judgment.
4. One running project, one new layer per week.
5. Plain words first; depth is optional and clearly marked.

## Accessibility & Inclusion

WCAG 2.1 AA: text contrast at least 4.5:1, keyboard access for every control,
visible focus, a skip link, one `h1` with no skipped heading levels, `aria-live`
on panels that update, `title` and `desc` on every SVG, real `alt` text on every
image, `prefers-reduced-motion` respected, and color never the only signal.
