# Source article: The Full Agent Stack in One Course

- **Title:** Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course
- **Author:** seeco (@seeconvm)
- **Published:** X article, Nov 10, 2026, 1:00 PM
- **URL:** https://x.com/seeconvm/status/2120230075496853684
- **Captured:** Dec 7, 2026, from a signed-in browser session

This folder holds the article's content as source material for building the course.
The article is someone else's work. Use it as reference for our own course content,
and credit the author where we draw on it.

## Layout

| Path | What it is |
|---|---|
| `full-article.md` | The whole article in one file, images placed where they appear |
| `sections/` | The article split by its own outline, one file per section |
| `images/` | The 8 diagrams from the article |

## Article outline → files

| # | Outline item | Section file | Images |
|---|---|---|---|
| 00 | Intro and "What's inside" outline | `sections/00-introduction-and-outline.md` | cover |
| 01 | TL;DR: five layers on one screen | `sections/01-tl-dr-five-layers-on-one-screen.md` | five layers, one inside another |
| 02 | The model is not the agent | `sections/02-the-model-is-not-the-agent.md` | |
| 03 | Prompt: the words | `sections/03-prompt-the-words.md` | |
| 04 | Context: what the model sees | `sections/04-context-what-the-model-sees.md` | |
| 05 | Harness: the space (8 jobs) | `sections/05-harness-the-space-the-agent-works-in.md` | a wish vs a wall |
| 06 | Loop: the time | `sections/06-loop-the-time-the-agent-keeps-trying.md` | red is a verdict; three honest exits |
| 07 | Graph: the route | `sections/07-graph-the-route-the-work-follows.md` | four shapes, one gate rule |
| 08 | The 7-level ladder | `sections/08-the-7-level-ladder.md` | which level are you on? |
| 09 | Build-along: IssueBot in 5 stages | `sections/09-build-along-issuebot-in-5-stages.md` | |
| 10 | Which layer is broken? (symptom map + 20 failures) | `sections/10-which-layer-is-broken.md` | |
| 11 | Security: the lethal trifecta | `sections/11-security-the-lethal-trifecta.md` | the lethal trifecta |
| 12 | Money: cost per finished task | `sections/12-money-cost-per-finished-task.md` | |
| 13 | Evals for the harness | `sections/13-evals-test-the-harness-not-the-model.md` | |
| 14 | Ship-first checklist (+ closing TL;DR) | `sections/14-ship-first-checklist.md` | |

## Capture notes (known gaps)

1. **Images are screenshots, not the original PNGs.** X's image server was not
   reachable from the build environment, so each diagram was opened at full size
   in the browser and screenshotted. Originals are 2400×1350 (cover 3000×1200);
   the copies here are about half that (1218×685, cover 1526×610), JPEG.
   The cover screenshot has the mouse pointer visible over the diagram.
   Each image tag has an HTML comment with the original image URL.
2. **Code and table formatting is flattened.** The article has about 73
   preformatted blocks (JSON contracts, file trees, tables, hook configs). The
   text is all here, but indentation and column alignment were lost, and each
   line is its own paragraph. Exact formatting would need a copy-paste from the
   article or an export.
3. **Image placement is approximate** to within a paragraph.
4. Links inside the article text were not captured as URLs.
