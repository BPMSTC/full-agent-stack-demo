"""Assignment Part A starter: a wall that keeps IssueBot away from its own harness.

IssueBot's harness lives in files inside the workspace: CLAUDE.md (the
map) and .claude/settings.json (the allow and deny lists). An agent that
could edit those could change its own rules. Your wall stops that.

Your job:
  1. Finish protect_harness() below (the TODOs).
  2. Write tests in test_wall_mine.py: at least one call it must deny and
     one it must allow, for each protected file.
  3. Register it in issuebot.implement_options() next to protect_tests.

Run your tests:   python -m pytest assignment -q     (from units/06-build-along/demo)
"""

from pathlib import Path   # file paths that work on every system

# The harness files, as paths relative to the workspace.
PROTECTED = ("CLAUDE.md", ".claude/settings.json")


async def protect_harness(input_data, tool_use_id, context):
    """PreToolUse wall: deny any Edit or Write to a file in PROTECTED.

    WALL, CODE WORK. Use the same steps as protect_tests() in issuebot.py:
      - read input_data["tool_input"]["file_path"] and input_data["cwd"]
      - resolve the path (it may be relative, or use "../")
      - turn it into a path relative to the workspace, with "/" separators
      - if it is in PROTECTED, return the deny answer with a reason the
        model can act on; otherwise return {} (no opinion)
    """
    raw = input_data["tool_input"].get("file_path", "")
    cwd = Path(input_data["cwd"]).resolve()
    # TODO 1: build `target`, the resolved absolute path of `raw` (see protect_tests).
    # TODO 2: if target is inside cwd, compute `rel` = target relative to cwd, as_posix().
    # TODO 3: if rel is in PROTECTED, return a deny answer:
    #   {"hookSpecificOutput": {"hookEventName": "PreToolUse",
    #                           "permissionDecision": "deny",
    #                           "permissionDecisionReason": "..."}}
    del raw, cwd  # remove this line when you use them
    return {}
