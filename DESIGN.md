---
name: The Full Agent Stack
description: An annotated textbook. Calm reading column, a working margin of glosses and notes, color that marks meaning.
colors:
  paper: "#fbf8f1"
  paper-raised: "#ffffff"
  paper-deep: "#f2ede1"
  ink: "#1f1d1a"
  text: "#2b2925"
  text-muted: "#57534b"
  margin-ink: "#4a463f"
  rule: "#ddd5c4"
  rule-strong: "#1f1d1a"
  focus: "#1d4ed8"
  link: "#1d4ed8"
  selection: "#fde68a"
  layer-prompt: "#be123c"
  layer-context: "#c2410c"
  layer-harness: "#15803d"
  layer-loop: "#0369a1"
  layer-graph: "#6d28d9"
  layer-model: "#1e293b"
  gloss-prompt: "#ffe4e6"
  gloss-context: "#ffedd5"
  gloss-harness: "#dcfce7"
  gloss-loop: "#e0f2fe"
  gloss-graph: "#ede9fe"
  gloss-model: "#e2e8f0"
  gloss-plain: "#fde68a"
  callout-tip-bg: "#fff4dc"
  callout-tip-edge: "#b45309"
  callout-tip-ink: "#7c2d12"
  callout-dyk-bg: "#f3eefe"
  callout-dyk-edge: "#7c3aed"
  callout-dyk-ink: "#4c1d95"
  callout-info-bg: "#e9f8f0"
  callout-info-edge: "#047857"
  callout-info-ink: "#064e3b"
  callout-further-bg: "#e6f4f3"
  callout-further-edge: "#0f766e"
  callout-further-ink: "#134e4a"
  code-bg: "#f2ede1"
  terminal-bg: "#1f1d1a"
  terminal-text: "#ede8dc"
typography:
  display:
    fontFamily: '"Literata", "Iowan Old Style", Georgia, serif'
    fontSize: "clamp(2.1rem, 1.6rem + 2vw, 3.1rem)"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.01em"
  numeral:
    fontFamily: '"Literata", "Iowan Old Style", Georgia, serif'
    fontSize: "clamp(4rem, 3rem + 4vw, 6rem)"
    fontWeight: 400
    lineHeight: 0.9
  headline:
    fontFamily: '"Literata", "Iowan Old Style", Georgia, serif'
    fontSize: "clamp(1.6rem, 1.35rem + 1vw, 2rem)"
    fontWeight: 700
    lineHeight: 1.2
  title:
    fontFamily: '"Literata", "Iowan Old Style", Georgia, serif'
    fontSize: "1.3rem"
    fontWeight: 700
    lineHeight: 1.3
  body:
    fontFamily: '"Literata", "Iowan Old Style", Georgia, serif'
    fontSize: "1.125rem"
    fontWeight: 400
    lineHeight: 1.65
  standfirst:
    fontFamily: '"Literata", "Iowan Old Style", Georgia, serif'
    fontSize: "1.25rem"
    fontWeight: 400
    lineHeight: 1.55
  note:
    fontFamily: '"Atkinson Hyperlegible Next", "Segoe UI", system-ui, sans-serif'
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: '"Atkinson Hyperlegible Next", "Segoe UI", system-ui, sans-serif'
    fontSize: "0.875rem"
    fontWeight: 700
    lineHeight: 1.3
  code:
    fontFamily: '"IBM Plex Mono", ui-monospace, Consolas, monospace'
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  control: "4px"
  panel: "6px"
  chip: "3px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "40px"
  section: "80px"
  margin-column: "16rem"
  gutter: "3rem"
components:
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "9px 16px"
  button-secondary:
    backgroundColor: "{colors.paper-raised}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "9px 16px"
  toggle-on:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    rounded: "{rounded.control}"
  layer-chip:
    textColor: "{colors.paper-raised}"
    typography: "{typography.label}"
    rounded: "{rounded.chip}"
    padding: "1px 7px"
  gloss:
    rounded: "{rounded.chip}"
  sidenote:
    textColor: "{colors.margin-ink}"
    typography: "{typography.note}"
    width: "16rem"
  panel:
    backgroundColor: "{colors.paper-raised}"
    rounded: "{rounded.panel}"
    padding: "24px"
  callout-tip:
    backgroundColor: "{colors.callout-tip-bg}"
    textColor: "{colors.text}"
    rounded: "{rounded.panel}"
    padding: "18px 22px"
  callout-dyk:
    backgroundColor: "{colors.callout-dyk-bg}"
    textColor: "{colors.text}"
    rounded: "{rounded.panel}"
    padding: "18px 22px"
  callout-info:
    backgroundColor: "{colors.callout-info-bg}"
    textColor: "{colors.text}"
    rounded: "{rounded.panel}"
    padding: "18px 22px"
  callout-further:
    backgroundColor: "{colors.callout-further-bg}"
    textColor: "{colors.text}"
    rounded: "{rounded.panel}"
    padding: "18px 22px"
  code-block:
    backgroundColor: "{colors.code-bg}"
    textColor: "{colors.ink}"
    typography: "{typography.code}"
    rounded: "{rounded.panel}"
    padding: "16px 20px"
  terminal:
    backgroundColor: "{colors.terminal-bg}"
    textColor: "{colors.terminal-text}"
    typography: "{typography.code}"
    rounded: "{rounded.panel}"
    padding: "16px 20px"
---

# Design System: The Full Agent Stack

<!-- Status: CHOSEN (2026-12-07). Brent picked "The Annotated Textbook" over
     "The Line Map" and "The Patent Plate". Written to the DESIGN.md format
     Impeccable uses. Applied first to units/01-agent-stack/index.html, the
     reference build. Impeccable's own direction roll (concept-seed) was not
     run; see docs/IMPECCABLE.md. -->

## Overview

**Creative North Star: "The Annotated Textbook"**

Each unit page is a chapter in a well-made technical textbook that someone has already read closely and marked up for you. The main text runs down a calm reading column. Beside it, a working margin holds the things a good teacher writes in the margin: the definition of a new word, a short aside, a pointer back to an earlier unit, a figure caption. New terms are highlighted in the color of the layer they belong to, the way a student marks a textbook with a set of highlighters. Figures and interactive panels are numbered plates the text refers to, and they may spread into the margin when they need room.

The world borrows from the long tradition of scholarly and technical books students have used all their lives: chapter openers with a large numeral, an italic standfirst, numbered sections and figures, side notes, ruled tables, summaries and an annotated reading list. That tradition is calm on purpose, which suits a Read surface: a student came here to understand something hard.

The design keeps the course's color requirements by giving color a job. The five layer colors appear as highlighter marks, layer chips and diagram strokes. The WD1 callout colors keep their meanings. Interactive panels, figures, tokens and code carry most of the color on a page; the reading column itself stays ink on warm paper.

**Key Characteristics:**
- Warm paper, near-black ink, hairline rules. Flat, like print.
- A reading column of about 66 characters with a 16rem working margin to its right on wide screens.
- Margin glosses define new terms; the term in the text gets a highlighter band in its layer's color.
- Numbered sections (1.1 to 1.5) and numbered figures (Figure 1.1, 1.2) because the text refers to them.
- A textbook serif (Literata) for reading, a hyperlegible sans (Atkinson Hyperlegible Next) for notes and controls, and a mono (IBM Plex Mono) for code only.

## Colors

Ink on warm paper, with a box of highlighters held back for meaning.

### Primary
- **Ink** (ink): headings, the chapter numeral, primary and pressed buttons, table rules at the top and bottom of a table. The page's one strong dark.

### Secondary
- **The Five Layer Colors** (layer-prompt rose, layer-context orange, layer-harness green, layer-loop sky, layer-graph violet): each layer's color, identical in every unit. Used for layer chips, diagram strokes and the edge of a gloss. Each passes 4.5:1 with white text.
- **Model Slate** (layer-model): the model in every diagram and chip. It is not a layer; the layers wrap around it.
- **Highlighter tints** (gloss-prompt, gloss-context, gloss-harness, gloss-loop, gloss-graph, gloss-model): the band behind a defined term. Body text on every tint passes AA. A term that belongs to no layer (AI agent, IssueBot) uses gloss-plain, the highlighter yellow.

### Tertiary
- **Callout grounds** (callout-tip, callout-dyk, callout-info, callout-further, each with a bg, edge and ink value): the WD1 meanings, kept exactly. Amber is best practice, purple is Did You Know, emerald is info or success, teal is Go Further. Each callout is a tinted ground with a full 1.5px edge in its edge color, a leading SVG icon and a label in its ink color.

### Neutral
- **Paper** (paper): the page ground. **Paper Raised** (paper-raised): interactive panels, tables, inputs. **Paper Deep** (paper-deep): code blocks, inline code, quiet fills.
- **Text** (text) for body, **Text Muted** (text-muted) for captions and credits, **Margin Ink** (margin-ink) for side notes. All at least 7:1 on paper.
- **Rule** (rule): hairlines between table rows and around panels.
- **Focus Blue** (focus): the focus ring, 3px with a 3px offset. **Selection** (selection): highlighter yellow behind selected text.

### Named Rules
**The Highlighter Rule.** A layer color appears only where that layer is meant, and always beside the layer's written name. Never use a layer color as decoration, a button fill or a section background.

**The Callout Meaning Rule.** Callout colors keep their WD1 meanings on every page. A new kind of note does not get a new color; it becomes a side note or a plain paragraph.

## Typography

**Reading and Display Font:** Literata (with Iowan Old Style, Georgia)
**Note and Interface Font:** Atkinson Hyperlegible Next (with Segoe UI, system-ui)
**Code Font:** IBM Plex Mono (with ui-monospace, Consolas)

**Character:** A contemporary book serif designed for long reading on screens, set beside a sans designed for low-vision legibility. The pairing says "a serious book that wants you to finish it."

Load all three from Google Fonts with `display=swap`. Put the `@import` inside the page's `<style>` block, so the fonts still load when Blackboard strips the head.

### Hierarchy
- **Numeral** (Literata 400, up to 6rem): the unit number in the chapter opener, beside the title, never above it.
- **Display** (Literata 700, up to 3.1rem): the unit title (`h1`). One per page.
- **Standfirst** (Literata italic, 1.25rem): the two or three sentences under the title that say what the chapter teaches.
- **Headline** (Literata 700, about 2rem): the five numbered parts (`h2`), for example "1.1 Theory: What a Large Language Model Really Does".
- **Title** (Literata 700, 1.3rem): sub-sections (`h3`). Panel titles are `h4` in the label face.
- **Body** (Literata 400, 1.125rem, 1.65): all running text. Measure 60 to 70 characters (max-width 66ch).
- **Note** (Atkinson 400, 0.9375rem): side notes, captions, credits, help text under a control.
- **Label** (Atkinson 700, 0.875rem): buttons, chips, table headers, figure numbers, callout labels. Sentence case.
- **Code** (Plex Mono 400, 0.875rem): code, commands, file names, terminal output.

### Named Rules
**The No Kicker Rule.** No eyebrow line above any heading. Position lives in the section numbers, the contents list in the opener and the line under the standfirst.

**The Mono Is for Code Rule.** IBM Plex Mono appears only for code, commands, file names and terminal output.

## Layout

On screens 1100px and wider the page is a reading column (max 66ch) with a 16rem margin column to its right, separated by a 3rem gutter, inside a frame of about 68rem. Side notes float into the margin beside the sentence they belong to. Figures, interactive panels and wide tables may break across the gutter into the margin (`.wide`). Below 1100px the margin folds away: side notes become small indented notes directly under their paragraph, and everything stacks in one column.

The chapter opener sets the large numeral beside the title, the standfirst under it, then a short contents list of the five parts. The end matter follows the assignment in book order: Did You Know, the chapter summary, then Further Reading.

Spacing follows the scale in the frontmatter, with more space above each heading than below it. Never lay out page structure as grids of same-size cards; use the column, a table or a figure.

## Elevation & Depth

Flat, like print. Depth comes from tone (paper, paper-raised, paper-deep) and hairline rules, never shadows. Tables use a strong rule at top and bottom and hairlines between rows, as in a book.

### Named Rules
**The Printed Page Rule.** If it would not be printed in a textbook, it does not get a shadow, glow, blur or gradient. The highlighter band behind a gloss is the one exception, because it imitates a pen on paper.

## Shapes

Crisp, bookish corners: 3px on chips and glosses, 4px on controls, 6px on panels, callouts and code. Diagrams use 3px strokes, plain arrowheads and the layer colors, and each one is a numbered figure with a caption.

## Components

### Buttons
- **Primary:** ink fill, paper text, label type, 9px by 16px padding. One per panel.
- **Secondary:** paper-raised fill, ink text, 1.5px ink edge.
- **Toggle (aria-pressed):** secondary when off, ink when on. The pressed state also shows a check mark icon, so color is never the only signal.
- **Hover / Focus:** hover underlines the label and darkens the ground slightly; focus is the 3px blue ring with a 3px offset.

### Glosses and side notes
- **Gloss:** a `<dfn>` with a highlighter band (the lower 60% of the line) in its layer's tint. It appears the first time a term is defined.
- **Side note:** Atkinson note type in margin ink, 16rem wide, in the margin beside the gloss. It starts with the term in bold, then a one-sentence definition or aside. On narrow screens it sits under the paragraph on a paper-deep ground with a full hairline edge.

### Chips
- **Layer chip:** filled with the layer's color, white label text, 3px corners, the layer's name always written inside.

### Cards / Containers
- **Panel (interactive area):** paper-raised, 6px corners, 1px rule edge, 24px padding, no shadow. Its title is an `h4` in label type with an "Interactive 1.x" number, because the text refers to it.
- **Callout:** tinted ground, full 1.5px edge in its meaning color (never a stripe down one side), a leading 20px SVG icon and a label in its ink color ("Best practice", "Did you know?", "Go further, optional").

### Inputs / Fields
- **Style:** paper-raised ground, 1.5px rule edge darkening to ink on hover, 4px corners. Code inputs use code type. Range sliders and checkboxes use `accent-color: ink`.

### Navigation
- **Chapter opener:** large numeral beside the `h1`, italic standfirst, a meta line ("Unit 1 of 9 · Week 1") under it, and a contents list linking the five parts.

### Figures and diagrams
- Numbered "Figure 1.1" in label type, then a caption in note type and a credit for any outside image. Original SVG diagrams use the layer colors. Every SVG has `title` and `desc`.

### Tables
- A strong ink rule above the header and below the last row, hairlines between rows, no zebra stripes, a visible caption with a table number, tabular figures for numbers.

### Steps
- Numbered procedures use small ink-outlined numerals in the margin of the list, because the number is a real sequence.

### Code and terminal
- Code blocks on paper-deep with a hairline edge and a light highlight.js theme. Inline code on paper-deep. Terminal output is the one dark surface (terminal-bg), with muted, success and failure colors plus a written word (PASS, FAIL, FIXED) so color is never the only signal.

### Motion
- One authored motion: the dashed arrows in the loop figure flow in the direction of the data. Off under `prefers-reduced-motion`. No scroll-triggered fades.

## Do's and Don'ts

### Do:
- **Do** define every new term with a gloss in its layer's color and a side note in the margin.
- **Do** number sections, figures, tables and interactive panels, and refer to them by number in the text.
- **Do** keep the reading column at 66ch or less, in Literata at 1.125rem.
- **Do** draw icons as inline SVG in one stroke width (2px), in the color of their context.
- **Do** keep every WD1 requirement: a credited real image, original SVG diagrams, a free-input practice playground, a Go Further callout, Did You Know and described links.
- **Do** theme `::selection`, `caret-color` and `accent-color`, and use tabular figures for numbers that change.
- **Do** scope all CSS under `.bb-shell` and keep the page working as a Blackboard fragment.

### Don't:
- **Don't** put an eyebrow or kicker label above any heading.
- **Don't** draw a colored stripe down one side of a box; use a full edge, a tint or a leading icon.
- **Don't** use emoji or Unicode symbols as icons.
- **Don't** build page structure from grids of same-size cards, and never nest cards.
- **Don't** show results as big numbers in tiles; use a ruled results table.
- **Don't** use gradient text, glass or blur, glows, or shadows of any kind.
- **Don't** fade sections in on scroll.
- **Don't** use Inter, Roboto, Open Sans, Lato, Montserrat, Arial, Helvetica, Fraunces, Geist or Space Grotesk (Impeccable's overused-font list).
- **Don't** use `position: fixed`, `100vh` or viewport backgrounds (Blackboard).
