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
| `DESIGN.md` | Visual system (the `document` / new-work output) | **Proposed**, not applied to any page yet |
| `docs/IMPECCABLE.md` | This guide | |

`docs/UNIT-STANDARD.md` still governs content and structure (four parts, Level 1,
demo conventions). `DESIGN.md` governs how pages look. Where they disagree on
looks, `DESIGN.md` wins once it is approved.

## The proposed direction and the alternates

Impeccable asks you to derive several candidate "worlds" from the audience's own
culture, then pick one. These were the three strongest:

1. **The Line Map (proposed, written up in `DESIGN.md`).** A transit system: five
   colored lines (the layers), the model as the core they pass through, each unit
   a station. It turns the five-layer color code and the WD1 callout colors into
   something that reads as designed rather than added, and it gives Read pages
   strong wayfinding (a course line map in the masthead and a route rail in the
   margin). Risk: transit styling is familiar, so the craft has to be good.
2. **The Patent Plate.** Engraved technical plates and patent drawings: ivory
   paper, black line art, "Fig. 1" plates with lettered callouts, cutaway
   diagrams of each layer. It fits the Unit 1 Turk engraving. Risk: it is
   monochrome by nature, so it fights the "colorful" requirement and the
   five-color layer code.
3. **The Annotated Textbook.** A scholarly book page with wide margins and side
   notes beside the text, and small multiples for comparisons. Very calm to read.
   Risk: the least visual of the three; interactives feel bolted on.

## Rules that conflict with our current pages

Impeccable's floor and the WD1 standard mostly agree. Where they differ, the WD1
*meaning* is kept and the *form* follows Impeccable:

| WD1 / current Unit 1 | Impeccable rule | Resolution in `DESIGN.md` |
|---|---|---|
| Callouts with a thick colored left border | Side-stripe borders are refused | Tinted ground, full 1.5px edge, leading SVG icon; colors and meanings unchanged |
| "UNIT 1 · WEEK 1" and "PART 1 · THEORY" labels above headings | Kickers or eyebrows above headings are banned | Position shown by the masthead line map and the route rail |
| Emoji in labels (💡 🔮 🚀 ⏱ 🔑 💸 🎲) | Emoji as icons are refused | One set of inline SVG icons, 2px stroke |
| Four same-size cards in Connection; three in the assignment | Identical card grids as page structure are refused | A two-column table ("You know this → it becomes this") or plain prose |
| Georgia and system sans | System faces as a display voice are refused | Overpass, Atkinson Hyperlegible Next, IBM Plex Mono |
| Dark hero with nested boxes, soft shadows on panels | Flat-by-default; decoration must carry meaning | Signage navy masthead with the course line map; flat panels with rule edges |

## Week 1 audit against the craft floor

The current Unit 1 page was checked by hand against Impeccable's craft floor and
refuse list. These are the changes to make when the design system is applied:

1. Remove the kicker above the `h1` and the four "Part N" pills above the section
   headings.
2. Replace every left-stripe callout and the left-bordered Connection cards.
3. Replace all emoji with SVG icons.
4. Turn the Connection card grid and the assignment's three info cards into a
   table or prose.
5. Switch fonts to the `DESIGN.md` set and drop the serif headings.
6. Replace the hero's decorative nested boxes with the course line map.
7. Remove the shadow on panels; use rule edges.
8. Add the route rail and its station fill as the one motion.
9. Theme text selection, caret and scrollbar from the palette, and use tabular
   numbers in the cost playground.
10. Check: body text measure is already about 72ch; contrast passes; keyboard
    access and focus rings pass.

## What could not be done here

- **Impeccable's own tools were not run.** The build environment does not run
  downloaded third-party code, so `npx impeccable install`, the `context` and
  `concept-seed` scripts (the official direction roll and decision page) and the
  `detect` scanner did not run. The three directions above were derived by hand,
  following the steps in Impeccable's new-work guide.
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
