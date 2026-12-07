---
name: The Full Agent Stack
description: A transit line map for a nine-week course. Five colored lines, one per layer; every page is a station.
colors:
  paper: "#f7f5ef"
  paper-raised: "#ffffff"
  paper-deep: "#ece8dd"
  ink: "#16191f"
  text: "#262b35"
  text-muted: "#4a5160"
  rule: "#d9d4c7"
  signage: "#13213a"
  signage-text: "#f7f5ef"
  focus: "#f59e0b"
  link: "#1d4ed8"
  line-prompt: "#be123c"
  line-context: "#c2410c"
  line-harness: "#15803d"
  line-loop: "#0369a1"
  line-graph: "#6d28d9"
  line-model: "#1e293b"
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
  code-bg: "#13213a"
typography:
  display:
    fontFamily: '"Overpass", "Segoe UI", system-ui, sans-serif'
    fontSize: "clamp(2.25rem, 1.6rem + 2.6vw, 3.5rem)"
    fontWeight: 800
    lineHeight: 1.05
    letterSpacing: "-0.02em"
  headline:
    fontFamily: '"Overpass", "Segoe UI", system-ui, sans-serif'
    fontSize: "clamp(1.6rem, 1.3rem + 1.2vw, 2.1rem)"
    fontWeight: 800
    lineHeight: 1.15
    letterSpacing: "-0.015em"
  title:
    fontFamily: '"Overpass", "Segoe UI", system-ui, sans-serif'
    fontSize: "1.25rem"
    fontWeight: 700
    lineHeight: 1.3
  body:
    fontFamily: '"Atkinson Hyperlegible Next", "Segoe UI", system-ui, sans-serif'
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.65
  small:
    fontFamily: '"Atkinson Hyperlegible Next", "Segoe UI", system-ui, sans-serif'
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: '"Overpass", "Segoe UI", system-ui, sans-serif'
    fontSize: "0.8125rem"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0.04em"
  code:
    fontFamily: '"IBM Plex Mono", ui-monospace, Consolas, monospace'
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  sign: "6px"
  panel: "10px"
  station: "999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "40px"
  section: "72px"
components:
  button-primary:
    backgroundColor: "{colors.signage}"
    textColor: "{colors.signage-text}"
    typography: "{typography.label}"
    rounded: "{rounded.sign}"
    padding: "10px 16px"
  button-secondary:
    backgroundColor: "{colors.paper-raised}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.sign}"
    padding: "10px 16px"
  toggle-on:
    backgroundColor: "{colors.signage}"
    textColor: "{colors.signage-text}"
    rounded: "{rounded.sign}"
  layer-chip:
    textColor: "{colors.paper-raised}"
    typography: "{typography.label}"
    rounded: "{rounded.sign}"
    padding: "2px 8px"
  panel:
    backgroundColor: "{colors.paper-raised}"
    rounded: "{rounded.panel}"
    padding: "24px"
  callout-tip:
    backgroundColor: "{colors.callout-tip-bg}"
    textColor: "{colors.text}"
    rounded: "{rounded.panel}"
    padding: "20px 24px"
  callout-dyk:
    backgroundColor: "{colors.callout-dyk-bg}"
    textColor: "{colors.text}"
    rounded: "{rounded.panel}"
    padding: "20px 24px"
  callout-further:
    backgroundColor: "{colors.callout-further-bg}"
    textColor: "{colors.text}"
    rounded: "{rounded.panel}"
    padding: "20px 24px"
  code-block:
    backgroundColor: "{colors.code-bg}"
    textColor: "{colors.signage-text}"
    typography: "{typography.code}"
    rounded: "{rounded.panel}"
    padding: "16px 20px"
  masthead:
    backgroundColor: "{colors.signage}"
    textColor: "{colors.signage-text}"
    padding: "40px 48px"
---

# Design System: The Full Agent Stack

<!-- Status: DESIGN TRIAL (2026-12-07). Not the chosen system: DESIGN.md
     ("The Annotated Textbook") is. Applied only to Unit 3
     (units/03-harness/index.html) so Brent can compare directions on a real
     page. The page's CSS is scoped under `.bb-shell.lm` and touches no other
     page. Trial notes are at the end of this file. -->

## Overview

**Creative North Star: "The Line Map"**

The course is a transit system. Each of the five layers is a line with its own color (prompt, context, harness, loop, graph), the model is the neutral core every line passes through, and each week is a station on the route from Unit 1 to the capstone. The world borrows from the graphic tradition students already read without thinking: subway diagrams, enamel station signs, platform wayfinding and printed timetables. That tradition was built to make many colors carry meaning at a glance, which is exactly what the course's five-layer color code and the WD1 callout colors need.

These are Read surfaces: a student came to understand something. The world owns the frame (masthead, route rail, section openers, figures, tables and code) and stays out of the reading column. The column is calm: a hyperlegible reading face at a real measure, real contrast, nothing performing behind the text. Color appears where it carries information (a line, a layer, a callout's meaning) and almost nowhere else. Surfaces are flat and printed, like signage, not floating cards.

**Key Characteristics:**
- Flat, warm paper ground with ink text; one deep signage navy for the masthead, primary controls and code.
- Five line colors used only to name a layer, always beside its written name.
- A route rail in the margin that shows where the reader is in the unit.
- Signage-grade headings (Overpass, descended from US highway lettering) over a hyperlegible reading face.
- Figures, tables and steps set like a transit authority's printed material: numbered, ruled, plain.

## Colors

A printed transit palette: warm paper, ink and navy enamel, with five saturated line colors held back for meaning.

### Primary
- **Signage Navy** (signage): the enamel of a station sign. The masthead, primary and pressed buttons, the code ground and the terminal. The page's one large dark mass.

### Secondary
- **The Five Lines** (line-prompt rose, line-context orange, line-harness green, line-loop sky, line-graph violet): each layer's color, identical in every unit. Used for route lines, layer chips, diagram strokes and the current unit's rail. Each passes 4.5:1 with white text.
- **Model Core** (line-model): the neutral slate of the model in every diagram. It is not a line; lines pass through it.

### Tertiary
- **Callout grounds** (callout-tip, callout-dyk, callout-info, callout-further, each with a bg, edge and ink value): the WD1 meanings, kept exactly. Amber is best practice, purple is Did You Know, emerald is info or success, teal is Go Further. Each callout is a tinted ground with a full 1.5px edge in its edge color and its label in its ink color.

### Neutral
- **Paper** (paper): the page ground. **Paper Raised** (paper-raised): interactive panels, tables and inputs. **Paper Deep** (paper-deep): inline code and quiet fills.
- **Ink** (ink) for headings, **Text** (text) for body, **Text Muted** (text-muted) for captions and secondary lines (at least 7:1 on paper).
- **Rule** (rule): 1px dividers, table rules, panel edges.
- **Focus Amber** (focus): the focus ring, always 3px with a 3px offset.

### Named Rules
**The Line Means a Layer Rule.** A line color appears only where that layer is meant, and always next to the layer's name. Never use a line color as decoration, a button fill, or a section background.

**The Callout Meaning Rule.** Callout colors keep their WD1 meanings on every page. A new kind of note does not get a new color; it uses the closest existing meaning or stays a plain paragraph.

## Typography

**Display Font:** Overpass (with Segoe UI, system-ui)
**Body Font:** Atkinson Hyperlegible Next (with Segoe UI, system-ui)
**Code Font:** IBM Plex Mono (with ui-monospace, Consolas)

**Character:** Station-sign headings over a reading face designed for low-vision legibility. The pairing says "public information, meant to be read by everyone," which suits a first course in a hard subject.

Load all three from Google Fonts with `display=swap`. Put the `@import` inside the page's `<style>` block (not only a `<link>` in `<head>`), so the fonts still load when Blackboard strips the head. The fallbacks are acceptable if the import fails.

### Hierarchy
- **Display** (800, clamp to 3.5rem max, 1.05): the unit title in the masthead only. One per page.
- **Headline** (800, about 2rem, 1.15): section headings (`h2`). The station name for each of the four parts says what the section is about, not "Overview".
- **Title** (700, 1.25rem, 1.3): sub-headings (`h3`) and panel titles.
- **Body** (400, 1.0625rem, 1.65): all running text. Measure 62 to 72 characters (max-width 70ch).
- **Small** (400, 0.9375rem): captions, credits, notes under a panel.
- **Label** (700, 0.8125rem, 0.04em tracking): station labels on the rail, chip text, table headers, button text. Sentence case; uppercase only for the one-word station labels on the route rail.
- **Code** (400, 0.875rem): code blocks, inline code, terminal output, file names. Never for headings, labels or decoration.

### Named Rules
**The No Kicker Rule.** No eyebrow or kicker line above a heading ("UNIT 1 · WEEK 1", "PART 1 · THEORY"). Where you are is shown by the masthead line map and the route rail, not by a label stacked over the title.

**The Mono Is for Code Rule.** IBM Plex Mono appears only for code, commands, file names and terminal output.

## Layout

A single reading column (max 70ch of body text) set inside a wider frame (max 72rem). On screens 1024px and wider, a route rail sits in the left margin of the frame, sticky within the page (`position: sticky`, never `fixed`), with one station per part: Theory, Connection, Live demo, Try it, Assignment. Interactive panels, figures, tables and code may break wider than the column, up to the frame. Below 1024px the rail becomes a horizontal station strip under the masthead, and everything stacks in one column.

Spacing follows the scale in the frontmatter. Sections are separated by the section space (72px) with more space above each heading than below it. Related items sit in tight groups (8 to 16px). Do not lay out page structure as grids of same-size cards; use the column, a table, or a figure.

## Elevation & Depth

Flat by default, like print. Depth comes from tone (paper, paper-raised, paper-deep, signage) and 1px rule edges, not shadows. Interactive panels are paper-raised with a 1px rule edge. The only shadow allowed is a soft focus or drag feedback on a control while it is in use.

### Named Rules
**The Printed Sign Rule.** If it would not be printed on a station sign or a timetable, it does not get a shadow, glow, blur or gradient.

## Shapes

Signage corners: small controls and chips are slightly rounded (6px); panels, callouts and code blocks use 10px. Stations are circles. Lines are 6px strokes with round caps and 45 or 90 degree turns only, as on a line map. Diagrams use the same stroke widths and station circles, so a diagram in Unit 3 looks drawn by the same hand as the masthead in Unit 1.

## Components

### Buttons
- **Shape:** slightly rounded sign (6px).
- **Primary:** signage navy fill, paper text, label type, 10px by 16px padding. One primary action per panel.
- **Secondary:** paper-raised fill, ink text, 1.5px ink edge.
- **Toggle (aria-pressed):** secondary when off, signage navy when on. The pressed state must also change the label or show a check icon, never color alone.
- **Hover / Focus:** hover darkens the edge and underlines the label; focus is the 3px amber ring with a 3px offset.

### Chips
- **Layer chip:** filled with the layer's line color, white label text, 6px corners, the layer's name always written inside. The model chip uses model core.

### Cards / Containers
- **Panel (interactive area):** paper-raised, 10px corners, 1px rule edge, 24px padding, no shadow. The panel title is a Title heading inside the panel, never a label above it.
- **Callout:** tinted ground with a full 1.5px edge in its meaning color (never a stripe down one side), a leading 20px SVG icon in the same color, and a short label in label type (for example "Best practice", "Did you know?", "Go further, optional").

### Inputs / Fields
- **Style:** paper-raised ground, 1.5px rule edge darkening to ink on hover, 6px corners, body type (code type for code inputs).
- **Focus:** 3px amber ring with offset. **Disabled:** text-muted on paper-deep.

### Navigation
- **Masthead:** signage navy band with the course line map across it: nine stations, one per unit, in line colors; the current unit is a large interchange ring with its number and name beside it. The unit title (Display) sits under the map. No kicker line.
- **Route rail:** a vertical line in the current unit's color with five station circles. The station for the section in view fills solid (the page's one authored motion: a 200ms ease-out fill; instant under reduced motion). Each station is a link with its written label.

### Figures and diagrams
- Numbered "Figure 1", "Figure 2" in label type, with a caption in small type and a credit for any outside image. Original SVG diagrams use the line colors, 6px round-capped strokes, and station circles. Every SVG has `title` and `desc`.

### Tables
- Set like a timetable: label-type header row on paper-deep, 1px rule lines between rows, no zebra stripes, numbers in tabular figures, a visible caption.

### Steps
- Numbered procedures use station circles (signage navy, paper numerals) joined by a thin rule, because the number carries real sequence.

### Code and terminal
- Code blocks on signage navy with highlight.js (atom-one-dark tones are acceptable), 10px corners, code type. Inline code on paper-deep. Terminal output shares the code ground with muted, success (emerald) and failure (rose) text colors, plus a written word (PASS, FAIL) so color is never the only signal.

## Do's and Don'ts

### Do:
- **Do** name the layer in words every time a line color appears.
- **Do** keep the reading column at 70ch or less, in Atkinson Hyperlegible Next at 1.0625rem.
- **Do** show position with the masthead line map and the route rail.
- **Do** draw icons as inline SVG in one stroke width (2px), in the color of their context.
- **Do** keep every WD1 requirement: a credited real image, original SVG diagrams, a free-input practice playground, a Go Further callout, Did You Know, and described links.
- **Do** scope all CSS under `.bb-shell` and keep the page working as a Blackboard fragment.

### Don't:
- **Don't** put an eyebrow or kicker label above any heading.
- **Don't** draw a colored stripe down one side of a box; use a full edge, a tint, or a leading icon.
- **Don't** use emoji or Unicode symbols as icons.
- **Don't** build page structure from grids of same-size cards, and never nest cards.
- **Don't** use gradient text, glass or blur effects, glows, or hard offset shadows.
- **Don't** fade every section in on scroll; the rail's station fill is the one motion.
- **Don't** use Inter, Roboto, Open Sans, Lato, Montserrat, Arial, Helvetica, Fraunces, Geist or Space Grotesk (Impeccable's overused-font list).
- **Don't** use `position: fixed`, `100vh` or viewport backgrounds (Blackboard).

## Trial notes (Unit 3, 2026-12-07)

What was built on `units/03-harness/index.html`, and where the page differs
from the write-up above:

1. **Masthead:** the navy band holds the nine-unit course map as an inline
   SVG. Segment colors follow each unit's layer; units 1 and 6 to 9 use a
   light slate line, because they cover the whole stack. Unit 3 is the large
   interchange ring. On phones only the current station keeps its label.
2. **Route rail:** sticky on screens 1024px and wider, a horizontal strip
   below. The station for the section in view fills (IntersectionObserver).
3. **Section numbers** sit in a green station pill before each `h2`.
4. **Glosses:** this direction has no margin glosses. New terms use `<dfn>`
   with a thick underline in the layer's color.
5. **Interactive 3.1** is the eight harness jobs drawn as an HTML line map
   (real buttons on a CSS track), so it stays keyboard accessible.
6. **Code chip vs model chip:** the model chip is slate; the code chip is an
   outlined navy chip, because navy and slate fills looked the same.
7. **Image:** the 1907 Waterloo "A" signal box (public domain), which also
   gives the unit its interlocking analogy for walls.

Known trade-offs: the course map is small on phones; transit styling is
familiar, as noted when the direction was proposed.
