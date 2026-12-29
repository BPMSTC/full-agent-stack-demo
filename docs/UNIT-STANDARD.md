# Unit standard

Every unit in this course follows this standard. Unit 1
(`units/01-agent-stack/`) is the reference build: when this file and Unit 1
disagree, fix one of them so they match.

## 1. Folder layout

```
units/NN-topic/
  index.html                 the lesson page (one file, no build step)
  demo/
    DEMO.md                  run sheet for the instructor: setup, in-class steps, troubleshooting, reset
    requirements.txt         pinned ranges, e.g. anthropic>=2.17,<3
    common.py                shared plumbing: key, client, call_model, run_tests, workspace copy
    stepN_*.py               one script per idea, run in order in class
    sample_project/          the code the agent works on (IssueBot's target); never edited by a demo
    workspace/               scratch copy made at run time; git-ignored
    tests/test_offline.py    offline checks with a fake client: no key, no cost
    assignment/              starter files for students, e.g. REPORT-TEMPLATE.md
```

`NN` is the two-digit unit number. `topic` is a short kebab-case name.

## 2. The four parts, in this order

| Part | Page section id | What it must do |
|---|---|---|
| 1. Theory | `#theory` | What the layer is, what problem it solves, how it fails when missing |
| 2. Connection | `#connection` | Name the earlier unit(s) it builds on (Unit 1: prior courses), and the next unit |
| 3. Live demo | `#demo` | Short walkthrough of the scripts, one simplified code excerpt, a sample terminal run; points to `demo/DEMO.md` |
| 4. Assignment | `#assignment` | Overview, an "at a glance" table (time, needs, cost), numbered steps by part, hand-in list, how it's graded, key safety line, Go Further panel |

Between Part 3 and Part 4 sits the **practice playground** (`#practice`):
an ungraded "try it" area with free input and live output.

After Part 4, in this order: **Did You Know?**, **The Key Takeaway**,
**For More Information** (3 to 5 links, each with a description), footer
with the source-article credit.

The page opens with a chapter opener (the unit numeral beside one `h1`, a
meta line, an italic standfirst and a contents list) and then an unnumbered
opening section with the unit's main image. Parts are numbered sections
(`N.1` Theory to `N.5` Assignment); figures, tables and interactives are
numbered `N.x` and the text refers to them. See `DESIGN.md`.

## 3. Writing

- Level 1 by default (the course's 0 to 4 scale): plain words, define every term
  and acronym the first time, prose paragraphs instead of bullet lists. Don't
  show level labels to students.
- **Definition first.** Lead every concept with what it is and what it does,
  in one or two plain sentences, then show it with a diagram and real demo
  code. An analogy may follow a definition if it helps; it never replaces one.
  Section 6 has the full teaching pattern.
- **Say what a thing is, not what it isn't.** No "X, not Y" headings, no
  "wish vs. wall" framing, no lists of what not to do. Rewrite a warning as a
  direct statement of the rule and the reason.
- Headings say something ("Why the Model Is Not the Agent"), never "Overview".
- Procedures are numbered steps, one action per step, in simplified technical
  English (`ste-writer`). This applies to `DEMO.md` and assignment directions.
- **No personal names** in anything students or demos see (pages, `DEMO.md`,
  code, comments, `.env.example`, assignment files). Say "in class we will run
  the demo", "your instructor", "the class key from your instructor".
- No quizzes or knowledge checks on the page. No rubrics anywhere. The
  assignment still says what to build, what to hand in, and how it's graded
  (the instructor grades in Blackboard on completeness).
- Quote the source article only briefly, with credit to seeco. Write our own
  explanations, examples and code. Make our own diagrams.
- Check prices, model names and features on the web before they go in a unit,
  and print the check date next to any price.

## 4. Page mechanics

> **Visual design lives in `DESIGN.md`** ("The Annotated Textbook", chosen
> Dec 7, 2026; see `docs/IMPECCABLE.md`). It is the source of truth for colors,
> type, layout and components. The mechanics here (single file, `.bb-shell`,
> accessibility, required engagement) stay. `units/01-agent-stack/index.html` is
> the reference build of the design.

- One self-contained `index.html`: highlight.js 11.9.0 (light `github` theme),
  fonts by `@import` from Google Fonts, inline `<style>` and `<script>`. No
  Tailwind and no other CSS files: write scoped CSS from the `DESIGN.md` tokens.
- All content sits inside one `<div class="bb-shell">` and all custom CSS is
  scoped under `.bb-shell`, so the page also works when pasted into
  Blackboard. No `position: fixed`, no `z-index: -1`, no `100vh`, no body
  background tricks inside the shell.
- Accessibility: skip link, one `h1`, no skipped heading levels, visible
  `:focus-visible`, `aria-live` on panels that update, `<title>` and `<desc>`
  on every SVG, real `alt` text and a credit on every image, keyboard access
  for every interactive, `prefers-reduced-motion` respected, color never the
  only signal.
- Links: every link to an outside site opens in a new tab, with
  `target="_blank" rel="noopener noreferrer"`. Links between course pages (other
  units, the companion site) open in the same tab.
- Course navigation: a `<nav class="unit-nav" aria-label="Course pages">`
  right under the page's meta line links to the previous unit, the companion
  site (`../../stack/index.html`, "Inside the Agent Stack") and the next unit.

### Required engagement (at least these)

1. One real image (photo or engraving from a reputable source, credited),
   plus our own inline SVG diagrams. Add an `onerror` text fallback on
   external images.
2. A practice playground with free input and live output.
3. At least two more interactives: toggles, a before/after comparison,
   click-to-explore diagrams, collapsible deep dives.
4. A Go Further panel (optional, ungraded) inside Part 4.

### Colors

The five layers keep the same color in every unit. Always print the layer's
name next to its color.

| Layer | Color | CSS variable |
|---|---|---|
| Prompt | rose `#be123c` | `--prompt` |
| Context | orange `#c2410c` | `--context` |
| Harness | green `#15803d` | `--harness` |
| Loop | sky `#0369a1` | `--loop` |
| Graph | violet `#6d28d9` | `--graph` |
| Model | slate `#1e293b` | `--model` |

Callouts use the WD1 colors: amber = best practice (`<aside>`), purple = Did
You Know, emerald = info, teal = Go Further. Each has a full edge and an SVG
icon, never a side stripe. Everything else about color (paper, ink, highlighter
tints for glosses) is in `DESIGN.md`.

## 5. Demo code

- Python 3.10+, plain Anthropic Python SDK. Students write the agent loop
  themselves; later units move to the Claude Agent SDK. Claude Code is the tool
  the instructor uses to build and run the work.
- From Unit 6 on (proposed switch point, not yet confirmed), demos run the
  model through the **Claude Agent SDK** (`claude-agent-sdk`): one
  `common.run_agent(prompt, options)` call per model step, with a
  `ClaudeAgentOptions` object as that step's harness (tools, permission mode,
  hooks, `max_turns`, `max_budget_usd`). Hooks are plain async functions, so
  offline tests and free drills call them directly. Agent SDK workspaces live
  in the system temp folder, not `demo/workspace/`, because Claude Code loads
  every `CLAUDE.md` above its working folder and would read the course's own.
  A scripted stand-in model (`standin.py`) lets the instructor rehearse with
  `--stand-in` and backs the offline tests.
- The key comes from `ANTHROPIC_API_KEY`, read from the repo-root `.env`
  (`python-dotenv`). Ship `.env.example`, never a key. The class key's
  workspace has a spend limit in the Anthropic Console.
- The model comes from `CLAUDE_MODEL` (default `claude-opus-5-5`). Every model
  call goes through `common.call_model()`, which also turns on the server-side
  refusal fallback for models that support it.
- Each script prints section banners and ends with `print_usage()` (calls,
  tokens in, tokens out), so cost is always visible.
- Loops always have a stop rule (`MAX_TURNS`). Tools that touch files are
  walled into `workspace/`. After the loop, the script runs the check itself and
  prints a `VERDICT` line; the model's word is never the verdict.
- Demos never edit `sample_project/`. They copy it to `workspace/` first, so a
  clean checkout always starts from the same state and the demo can be rerun.
- **All Python is thoroughly commented** (standing rule, 2026-12-07).
  This covers demo scripts, `common.py`, sample projects, tests and student
  starter code. Every file opens with a docstring that says what it shows and
  how to run it. Every function has a docstring. Every meaningful line or
  small block has a comment in plain words that says what it does *and why*,
  including what each argument of a library call means (e.g. each
  `subprocess.run` option). Write for a student who knows Python syntax but is
  new to agents. Label the layer (`PROMPT`, `CONTEXT`, `HARNESS`, `LOOP`,
  `CHECK`, `GRAPH`) and mark the split between `MODEL WORK` (the line that calls
  the model) and `CODE WORK` (deterministic code: tools, walls, counting, the
  verdict).
- Model work vs code work: the model gets judgment over messy input; any job
  with one right answer (running tests, arithmetic, path checks, stop rules,
  the final verdict) is deterministic code. Every unit's page and demo keep
  that split visible.
- `tests/test_offline.py` must pass with no key (`python -m pytest tests`).
- A unit's demo must run start to finish in one class sitting (about 25
  minutes) and cost cents, not dollars.

## 6. Teaching pattern for a layer (from Units 3 and 4, Dec 8, 2026)

Units 3 and 4 were rebuilt to this pattern after review. Build every new
unit to it the first time.

### Theory

1. Open with a plain definition of the layer: what it is and what it does.
2. Follow with **one overview figure** that shows every part of the layer in
   this unit's IssueBot demo and how the parts connect. Number the parts in
   the figure and in its key.
3. Give **every part its own numbered section** ("Part 1: Node"), in the
   order of the key. Each section has:
   - a definition in its first sentence (`<dfn>`),
   - a diagram of that part in the IssueBot demo (with real file names,
     values and output, not placeholders),
   - the real function, constant or file in the demo that does the job, by
     name (`run_judge()` in `loop.py`), and what it prints.
4. After the parts: a recap table (part, what it is, where in the demo code,
   what goes wrong if it is missing), then any ladder or pattern tables, a
   "problems and the part behind each" table, and the model-vs-code table.
5. Framing notes: when the source article's terms or counts are the author's
   own (the five layers, the eight jobs, the loop ladder, the 7-level ladder),
   label them as the author's scale and say how vendors (Anthropic, OpenAI,
   LangChain) name the same idea. Put contested ideas in a callout that gives
   both sides with sources and dates.

### Demo code

- One module holds the layer's parts (`harness.py`, `loop.py`, `graph.py`),
  grouped under banners that use the page's names and numbers
  (`# Part 3: STATE ...  Page: Fig. 4.5`). Docstrings and comments use the
  page's definitions word for word.
- Script output names the part too (`Part 5 EVIDENCE: PASS 3  FAIL 2`), so
  the class can match every line on screen to a section of the page.
- Print the exact input the model reads (system prompt and messages) at
  least once in the demo.
- Prefer free drills with no model for the deterministic parts (stop rules,
  routers, walls, join rules). Save model calls for the step that needs
  judgment, then run the whole layer live in the last step.

### Demo steps (page and `DEMO.md`)

- About 30 minutes in total; each step names the part(s) it shows.
- For each step: a **Watch for** line on the page; in `DEMO.md`, a
  **predict before you run** question for the class, a step that shows the
  result (the output, or `git diff --no-index` of what the model changed),
  and troubleshooting rows for the likely surprises.
- The page terminal (Interactive N.x) holds one transcript per step. Free
  steps show real output; model steps say they come from the scripted
  stand-in model used by the offline tests.

## 7. Ship checklist

1. `python -m pytest tests` passes in `demo/` with no key set.
2. Every Python file meets the commenting rule in section 5.
3. Every script runs start to finish with the class key, and `DEMO.md` steps
   match what it prints.
4. The page has all four parts in order, the playground, Go Further, Did You
   Know, Key Takeaway and 3+ described links.
5. Every image has `alt` and a credit; every SVG has `title` and `desc`.
6. Every outside link has `target="_blank" rel="noopener noreferrer"`, and
   the course nav links to the previous unit, the companion site and the next unit.
7. Tab through the whole page: every control is reachable and shows focus.
8. Prices and model names were checked on the web this term; the date is on
   the page.
9. No key, no `.env`, no `workspace/` in the commit.
10. Section 6 holds: definition first, overview figure, one section per part
   with a diagram and real code, code banners match the page, every demo step
   has watch-for, predict, show-the-result and troubleshooting.
