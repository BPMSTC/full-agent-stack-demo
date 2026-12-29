# Sample project for Unit 8

A tiny cart library with one reported bug (Issue #5 in `ISSUE.md`).

The demo scripts never edit this folder. Each run copies it to a workspace
outside the repo, and IssueBot works on the copy. `CLAUDE.md` is the map the
agent reads; `.claude/settings.json` holds the deny list, which Claude Code
always applies. The allow list is in code (`allowed_tools` in `issuebot.py`):
Claude Code ignores a project's own allow list until a person trusts the folder.
