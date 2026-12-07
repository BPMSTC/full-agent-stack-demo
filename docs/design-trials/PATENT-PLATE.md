---
name: The Full Agent Stack (trial)
description: Engraved patent drawings and hand-tinted engineering plates. Ink line work on vellum, color as watercolor washes.
status: design trial, applied to Unit 4 only
---

# Design trial: The Patent Plate

<!-- Status: DESIGN TRIAL (2026-12-07). Not the chosen system: DESIGN.md
     ("The Annotated Textbook") is. Applied only to Unit 4
     (units/04-loop/index.html). All CSS is scoped under `.bb-shell.pp`. -->

## Overview

**Creative North Star: "The Patent Plate"**

Each unit reads like an inventor's specification: a title block, numbered
figures drawn in ink with reference numerals on leader lines, and a key that
explains each numeral. The world borrows from 19th-century patent drawings and
engineering plates, a tradition built to explain how a machine works, part by
part, which is what the course does for an agent.

When the direction was proposed, the risk was that patent drawings are
monochrome and the course asks for colorful pages. This trial answers it the
way old printed plates did: **hand tinting**. Line work stays ink; color is
laid on as flat watercolor washes in the five layer colors. A wash always has
an ink outline and a written label, so color is never the only signal.

## Colors

- **Vellum** `#f6f1e4` (page), **Sheet** `#fffdf7` (inside the plate border), **Wash** `#ece4d0` (inline code, quiet fills).
- **Ink** `#1b1a17` for headings, rules and line work; **Text** `#2a2723`; **Muted** `#5a544a` (7:1 on sheet).
- **Layer inks** are the course colors (prompt `#be123c`, context `#c2410c`, harness `#15803d`, loop `#0369a1`, graph `#6d28d9`, model `#1e293b`).
- **Layer washes**, used only as fills behind ink: prompt `#fbd5dc`, context `#fddcc4`, harness `#cdeed6`, loop `#cfe6f5`, graph `#e2d9fb`, model `#dde3ea`.
- **Callouts** keep the WD1 meanings and the full-edge, leading-icon form used in every design.

## Typography

- **Display:** Bodoni Moda (engraved, high contrast). Titles, `h2`, `h3` only.
- **Body:** Source Serif 4, 1.125rem, 1.65 line height, 68ch measure.
- **Lettering:** IBM Plex Sans Condensed for FIG. labels, table heads, buttons and the document line, like the hand lettering on a drawing.
- **Code:** IBM Plex Mono, also for reference numerals.

## Layout and components

1. **Plate border:** a hairline plus a double rule around the whole sheet.
2. **Title block:** title, italic standfirst, a document line (UNIT 4 OF 9 ...), and a ruled contents box, like a patent's front page.
3. **Figures** are "plates": a 1px ink frame, FIG. N.x in lettering, and a numbered key (10, 12, 14 ...) where the drawing has reference numerals.
4. **Interactives** are "specification sheets": an ink frame with a washed header strip that names the sheet and its number.
5. **Buttons** are square, ink-outlined; pressed buttons fill with ink and show a check.
6. **Results** use rubber-stamp labels (RED, GREEN, STALL) with a written word, tilted 2 degrees.
7. **Steps** are numbered circles in ink, like callouts on a drawing.
8. **Tables** use heavy top and bottom rules and hairlines between rows.
9. **Code** sits on vellum with an ink frame; the terminal is the one dark surface.
10. **Drop cap** in the loop color opens the first paragraph.

## Do's and Don'ts

- **Do** outline every wash in ink and label it in words.
- **Do** keep washes flat: no gradients, no shadows, no texture images.
- **Don't** use Bodoni Moda below about 1.3rem; its hairlines get too thin to read.
- **Don't** add rounded corners; plates are square.
- **Don't** put a kicker above a heading; the document line sits under the standfirst.

## Trial notes (Unit 4, 2026-12-07)

The image is a 1900 engraving of a centrifugal governor (public domain), which
gives the unit its analogy: a loop measures with a real sensor and corrects.
It also fits the plate world exactly. Known trade-offs: Bodoni's thin strokes
at heading sizes may tire some readers; the plate border costs a little width
on phones.
