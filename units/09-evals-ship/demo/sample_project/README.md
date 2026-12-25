# Sample project for Unit 9

A tiny cart library with no known bugs. It is the base for the eval cases
in `../evals/`: each case puts one bug back in to make its own repo.

The demo scripts never edit this folder. Each eval run copies the case's
repo to a workspace outside the repo, and IssueBot works on the copy.
`CLAUDE.md` is the map the agent reads; `.claude/settings.json` holds the
permission rules (allow and deny lists) that Claude Code loads.
