# Unit standard

Every unit in this course follows this standard. Unit 1
(`units/01-agent-stack/`) is the reference build: when this file and Unit 1
disagree, fix one of them so they match.

## 1. Folder layout

```
units/NN-topic/
  index.html                 the lesson page (one file, no build step)
  demo/
    DEMO.md                  run sheet for Brent: setup, in-class steps, troubleshooting, reset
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
| 4. Assignment | `#assignment` | Overview, time / needs / cost cards, numbered steps by part, hand-in list, how it's graded, key safety line, Go Further panel |

Between Part 3 and Part 4 sits the **practice playground** (`#practice`):
an ungraded "try it" area with free input and live output.

After Part 4, in this order: **Did You Know?**, **The Key Takeaway**,
**For More Information** (3 to 5 links, each with a description), footer
with the source-article credit.

The page opens with a dark hero (unit and week label, one `h1`, a 2-sentence
opener, chip nav to the four parts) and then a **hook** section with the
unit's main image.

## 3. Writing

- Level 1 by default (Brent's 0 to 4 scale): plain words, define every term
  and acronym the first time, one strong analogy per big idea, prose
  paragraphs instead of bullet lists. Don't show level labels to students.
- Headings say something ("Why the Model Is Not the Agent"), never "Overview".
- Procedures are numbered steps, one action per step, in simplified technical
  English (`ste-writer`). This applies to `DEMO.md` and assignment directions.
- No quizzes or knowledge checks on the page. No rubrics anywhere. The
  assignment still says what to build, what to hand in, and how it's graded
  (Brent grades in Blackboard on completeness).
- Quote the source article only briefly, with credit to seeco. Write our own
  explanations, examples and code. Make our own diagrams.
- Check prices, model names and features on the web before they go in a unit,
  and print the check date next to any price.

## 4. Page mechanics

- One self-contained `index.html`: Tailwind CDN, highlight.js 11.9.0
  (`atom-one-dark`), inline `<style>` and `<script>`. No other CSS files.
- All content sits inside one `<div class="bb-shell">` and all custom CSS is
  scoped under `.bb-shell`, so the page also works when pasted into
  Blackboard. No `position: fixed`, no `z-index: -1`, no `100vh`, no body
  background tricks inside the shell.
- Accessibility: skip link, one `h1`, no skipped heading levels, visible
  `:focus-visible`, `aria-live` on panels that update, `<title>` and `<desc>`
  on every SVG, real `alt` text and a credit on every image, keyboard access
  for every interactive, `prefers-reduced-motion` respected, color never the
  only signal.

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
You Know, indigo/teal = Go Further. Page background is warm paper
`#fbf7f0`; hero and takeaway panels are dark navy `#141b2b`. Headings use a
serif stack; body uses the system sans stack.

## 5. Demo code

- Python 3.10+, plain Anthropic Python SDK. Students write the agent loop
  themselves; later units move to the Claude Agent SDK. Claude Code is the tool
  Brent uses to build and run the work.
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
- Comments explain what each part does in plain words, and label the layer
  (`PROMPT`, `CONTEXT`, `HARNESS`, `LOOP`, `CHECK`, `GRAPH`).
- `tests/test_offline.py` must pass with no key (`python -m pytest tests`).
- A unit's demo must run start to finish in one class sitting (about 25
  minutes) and cost cents, not dollars.

## 6. Ship checklist

1. `python -m pytest tests` passes in `demo/` with no key set.
2. Every script runs start to finish with the class key, and `DEMO.md` steps
   match what it prints.
3. The page has all four parts in order, the playground, Go Further, Did You
   Know, Key Takeaway and 3+ described links.
4. Every image has `alt` and a credit; every SVG has `title` and `desc`.
5. Tab through the whole page: every control is reachable and shows focus.
6. Prices and model names were checked on the web this term; the date is on
   the page.
7. No key, no `.env`, no `workspace/` in the commit.
