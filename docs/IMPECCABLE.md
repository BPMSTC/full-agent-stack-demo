# Using Impeccable in this course

**Source:** Paul Bakaus, *Impeccable*, a design engineering toolkit for AI coding
agents. Repository: <https://github.com/pbakaus/impeccable> (Apache 2.0). Docs:
<https://impeccable.style/docs>. Read at commit `aee6b15` (Dec 7, 2026).

## What Impeccable is

Impeccable is not a CSS framework or a component library. It is a set of skills,
rules and a command-line detector that you install into your coding agent
(Claude Code, Cursor, Codex and others). It gives the agent:

1. **Two context files** that every later command reads: `PRODUCT.md` (who the
   product is for and what must stay true) and `DESIGN.md` (the visual system:
   tokens in YAML frontmatter, then eight fixed sections).
2. **Commands** such as `critique` (scored UX review), `audit` (accessibility,
   performance, responsive), `polish`, `typeset`, `layout`, `colorize`,
   `quieter`, `bolder` and `distill`, each aimed at one target.
3. **A craft floor**: rules every UI edit must meet (contrast, measure, spacing,
   states) and a list of "AI slop" patterns to refuse (kickers above headings,
   side-stripe borders, emoji icons, identical card grids, gradient text,
   overused fonts).
4. **A detector** (`npx impeccable detect`) with deterministic rules that flags
   those patterns in files or a rendered page, with no model involved.

## What is in this repo

| File | Impeccable role | Status |
|---|---|---|
| `PRODUCT.md` | Product record (the `init` output) | Written from facts confirmed in the project thread; lines marked "(inferred)" need a check |
| `DESIGN.md` | Visual system (the `document` / new-work output) | **Chosen: "The Annotated Textbook"** (Dec 7, 2026). Applied to Unit 1 |
| `docs/IMPECCABLE.md` | This guide | |

`docs/UNIT-STANDARD.md` still governs content and structure (four parts, Level 1,
demo conventions). `DESIGN.md` governs how pages look. Where they disagree on
looks, `DESIGN.md` wins.

## The chosen direction and the alternates

Impeccable asks you to derive several candidate "worlds" from the audience's own
culture, then pick one. Three were written up, and the Annotated Textbook was
chosen:

1. **The Annotated Textbook (chosen, written up in `DESIGN.md`).** A chapter in a
   well-made technical textbook that someone has marked up for you: a calm
   reading column, a working margin of side notes and definitions, new terms
   highlighted in their layer's color, numbered sections and figures. The risk
   noted at proposal time was that it is the least visual of the three. The
   design answers that by giving color a job: highlighter glosses and layer chips
   in the five layer colors, the WD1 callout colors, and color-rich figures and
   interactive panels that may spread into the margin.
2. **The Line Map (not chosen).** A transit system: five colored lines, each unit a
   station, a route rail in the margin. Strong wayfinding, but transit styling is
   familiar.
3. **The Patent Plate (not chosen).** Engraved technical plates and patent
   drawings. Monochrome by nature, so it fights the "colorful" requirement.

**Design trials (Dec 7, 2026).** To compare the directions on real pages, Unit 3
was built in the Line Map and Unit 4 in the Patent Plate (hand-tinted, to answer
the color concern). Their records are in `docs/design-trials/`. Each page's CSS
is scoped (`.bb-shell.lm`, `.bb-shell.pp`), so the trials do not change
`DESIGN.md` or any other page. If a trial direction is not chosen, the unit
gets rebuilt in the chosen design.

## Rules that conflicted with the old pages

Impeccable's floor and the WD1 standard mostly agree. Where they differ, the WD1
*meaning* is kept and the *form* follows Impeccable:

| WD1 / old Unit 1 | Impeccable rule | Resolution in `DESIGN.md` |
|---|---|---|
| Callouts with a thick colored left border | Side-stripe borders are refused | Tinted ground, full 1.5px edge, leading SVG icon; colors and meanings unchanged |
| "UNIT 1 · WEEK 1" and "PART 1 · THEORY" labels above headings | Kickers or eyebrows above headings are banned | Numbered section headings (1.1 to 1.5), a contents list, and a meta line under the standfirst |
| Emoji in labels | Emoji as icons are refused | One sprite of inline SVG icons, 2px stroke |
| Four same-size cards in Connection; three in the assignment | Identical card grids are refused | A ruled table ("What you know / What it becomes") and an "At a glance" table |
| Big-number stat tiles in the cost playground | Hero-metric template is refused | A ruled results table with tabular figures |
| Georgia and system sans | System faces as a display voice are refused | Literata, Atkinson Hyperlegible Next, IBM Plex Mono |
| Dark hero, pulsing dot, shadows on panels | Flat by default; one authored motion | Chapter opener on paper; flat panels with hairline edges; the loop figure's flowing arrows are the one motion |

## What changed on the Week 1 page

The Unit 1 page was rebuilt on `DESIGN.md`. Every section, interactive and
link from the old page is still there. The changes:

1. Chapter opener: large numeral beside the title, italic standfirst, a meta
   line and a contents list. The kicker and the dark hero are gone.
2. Parts are numbered sections 1.1 Theory, 1.2 Connection, 1.3 Live demo, 1.4 Try
   it, 1.5 Assignment. The "Part N" pills are gone.
3. New terms (large language model, token, context window, AI agent,
   deterministic, non-deterministic, harness, IssueBot) are glosses with a side
   note in the margin.
4. Figures and interactive panels are numbered (Figure 1.1, Interactive 1.1) and
   the text refers to them.
5. Callouts use a full edge and an SVG icon. All emoji are gone.
6. The Connection card grid is a table; the assignment's info cards are an "At a
   glance" table; the calculator's stat tiles are a results table.
7. The Tailwind CDN is gone. The page uses its own scoped CSS built from the
   `DESIGN.md` tokens, so it no longer depends on a third-party script to look
   right.
8. highlight.js uses a light theme on paper-deep; the terminal is the one dark
   surface.
9. Text selection, caret and slider colors are themed, and changing numbers use
   tabular figures.
10. Checked: contrast passes AA, keyboard access and focus rings work, the
    reading column is under 70 characters.

## What could not be done here

- **Impeccable's own tools were not run.** The build environment does not run
  downloaded third-party code, so `npx impeccable install`, the `context` and
  `concept-seed` scripts (the official direction roll and decision page) and the
  `detect` scanner did not run. The three directions above were derived by hand,
  following the steps in Impeccable's new-work guide.
- **Impeccable's own critique and audit were not run on the rebuilt page.** The
  checks above were done by hand against its rules. Run the commands below to get
  its scored review.
- **Fonts are loaded from Google Fonts, not self-hosted.** Impeccable prefers
  self-hosted fonts; a single-file page would have to embed them as base64,
  which adds roughly 150 to 250 KB. Decide if that trade is worth it.
- The docs site (impeccable.style) was not read page by page; the repository's
  README, skill and reference files were.

## How to run Impeccable yourself

From the course folder on your computer, with Claude Code installed:

1. Run `npx impeccable install`.
2. Reload Claude Code.
3. Run `/impeccable` to see the commands. It reads `PRODUCT.md` and `DESIGN.md`
   from the repo root.
4. To choose a direction with its real decision page instead of the hand-derived
   one, run `/impeccable shape the unit lesson page`.
5. After a page is built, run `/impeccable critique units/01-agent-stack/index.html`
   and `/impeccable audit units/01-agent-stack/index.html`.
6. To scan for slop patterns with no model: `npx impeccable detect units/`.
