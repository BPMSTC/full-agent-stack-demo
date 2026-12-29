# The Full Agent Stack in One Course

Course materials for teaching the five layers of an AI agent system:
prompt, context, harness, loop and graph. One unit per week, nine weeks.

| Week | Unit | Status |
|---|---|---|
| 1 | [01 The agent stack, and why the model is not the agent](units/01-agent-stack/) | Approved |
| 2 | [02 Prompt and context: what the model reads on one call](units/02-prompt-context/) | Draft for review |
| 3 | [03 Harness: the space the agent works in](units/03-harness/) | Draft for review (design trial: The Line Map) |
| 4 | [04 Loop: checks, feedback and stop rules](units/04-loop/) | Draft for review (design trial: The Patent Plate) |
| 5 | [05 Graph: the route, and the 7-level ladder](units/05-graph/) | Approved |
| 6 | [06 Build-along: IssueBot from issue to pull request](units/06-build-along/) | Draft for review (first unit on the Claude Agent SDK) |
| 7 | [07 Which layer is broken? Debugging by layer](units/07-which-layer/) | Draft for review |
| 8 | [08 Security and money: the lethal trifecta and cost per finished task](units/08-security-money/) | Draft for review |
| 9 | [09 Evals for the harness and the ship-first checklist (capstone)](units/09-evals-ship/) | Draft for review |

- `stack/index.html` is the companion site: every component of the finished IssueBot, what is
  deterministic, where a model is used and why. It is for reading only, with no exercises.
- `tools/build_site.py` builds the public website: the companion site as the front page, plus the
  unit pages, and nothing else from the repo. `.github/workflows/pages.yml` publishes it to
  GitHub Pages after each merge that changes a page.
- `units/NN-topic/index.html` is the lesson page. Open it in a browser.
- `units/NN-topic/demo/DEMO.md` is the live-demo run sheet.
- `docs/UNIT-STANDARD.md` is the standard every unit follows.
- `DESIGN.md` is the chosen page design. `docs/design-trials/` holds two alternates, tried on Units 3 and 4 for comparison.

## Credit

This course was inspired by seeco ([@seeconvm](https://x.com/seeconvm)), who wrote
["Prompt, Context, Harness, Loop, Graph: The Full Agent Stack in One Course"](https://x.com/seeconvm/status/2120230075496853684)
(X, November 10, 2026). The five-layer stack, the order of the units and the IssueBot
example come from that article. Tables and ideas adapted from it are credited on the
pages where they appear. Thank you to the author. Please read the original.

## Running a demo

To run a demo, copy `.env.example` to `.env`, add the class key, and follow the
unit's `DEMO.md`.
