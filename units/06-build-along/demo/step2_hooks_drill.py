"""Demo step 2 (free, no model): Stages 2 and 3, every hook called by hand.

Hooks are plain Python functions. The Agent SDK calls them inside its
loop, but nothing stops us from calling them ourselves with made-up
inputs, exactly as the SDK would. That is how this step shows every
wall and sensor in a few seconds, at no cost.

What it shows:
  Stage 3 WALLS    stay_inside() and protect_tests() deny bad paths before a tool runs
  Stage 2 SENSOR   lint_sensor() hands pyflakes' lines back after a bad edit
  Stage 2 VERIFY   require_green() sends the agent back on red tests, once
  The catch        a change made through Bash slips past every Edit hook;
                   verify() in Stage 4 still finds it in the real diff

Run it:   python step2_hooks_drill.py
"""

import asyncio   # hooks are async functions; asyncio.run() calls one and waits for it

import common
import issuebot


def call(hook, workspace, event, tool, **tool_input):
    """Call one hook the way the SDK does: (input_data, tool_use_id, context)."""
    data = {"hook_event_name": event, "cwd": str(workspace), "tool_name": tool,
            "tool_input": tool_input}
    return asyncio.run(hook(data, "toolu_demo", None))


def show(label, answer):
    """Print a hook's answer on one line: DENY, BLOCK, or allow."""
    out = answer.get("hookSpecificOutput", {})
    if out.get("permissionDecision") == "deny":
        print(f"{label:44} -> DENY: {out['permissionDecisionReason']}")
    elif answer.get("decision") == "block":
        reason = answer["reason"].splitlines()
        print(f"{label:44} -> BLOCK, back to the model:")
        for line in reason[:4]:
            print(f"{'':48}{line}")
    else:
        print(f"{label:44} -> allow (no opinion: {answer})")


def main():
    """Call each wall and sensor with good and bad inputs."""
    ws = common.fresh_workspace()
    issuebot.HOOK_LOG = lambda *args: None   # show() prints each answer, so mute the hooks' own log
    print(f"workspace: {ws}")

    common.banner("Stage 3 WALLS: PreToolUse hooks run BEFORE the tool")
    show("stay_inside   Read cart.py", call(issuebot.stay_inside, ws, "PreToolUse", "Read",
                                            file_path=str(ws / "cart.py")))
    show("stay_inside   Read ../../etc/passwd", call(issuebot.stay_inside, ws, "PreToolUse", "Read",
                                                     file_path="../../etc/passwd"))
    show("protect_tests Write test_issue5.py", call(issuebot.protect_tests, ws, "PreToolUse", "Write",
                                                    file_path=str(ws / "test_issue5.py")))
    show("protect_tests Edit test_cart.py", call(issuebot.protect_tests, ws, "PreToolUse", "Edit",
                                                 file_path=str(ws / "test_cart.py")))
    show("only_the_contract Write cart.py", call(issuebot.only_the_contract, ws, "PreToolUse", "Write",
                                                 file_path=str(ws / "cart.py")))

    common.banner("Stage 2 SENSOR: PostToolUse lint_sensor() runs AFTER an edit")
    cart = ws / "cart.py"
    good = cart.read_text(encoding="utf-8")
    show("lint_sensor   after a clean Edit of cart.py", call(issuebot.lint_sensor, ws, "PostToolUse",
                                                             "Edit", file_path=str(cart)))
    # Make the kind of slip a model makes: use a name that doesn't exist.
    cart.write_text(good.replace("COUPONS.get(code, 0)", "COUPON.get(code.strip(), 0)"), encoding="utf-8")
    show("lint_sensor   after an Edit with a typo", call(issuebot.lint_sensor, ws, "PostToolUse",
                                                         "Edit", file_path=str(cart)))

    common.banner("Stage 2 VERIFY HOOK: the Stop hook runs when the agent says it is done")
    print("(cart.py still has the typo, so the tests are red)")
    show("require_green stop_hook_active=False", asyncio.run(issuebot.require_green(
        {"hook_event_name": "Stop", "cwd": str(ws), "stop_hook_active": False}, None, None)))
    show("require_green stop_hook_active=True", asyncio.run(issuebot.require_green(
        {"hook_event_name": "Stop", "cwd": str(ws), "stop_hook_active": True}, None, None)))
    print("   ^ already sent back once, so it may stop. A nudge, not a guarantee.")
    cart.write_text(good, encoding="utf-8")

    common.banner("The catch: a hook on Edit|Write never sees a change made through Bash")
    # Pretend the agent ran: sed -i 's/== 10/== 0/' test_cart.py   (no Edit tool, no hook)
    test = ws / "test_cart.py"
    test.write_text(test.read_text(encoding="utf-8").replace('"SAVE10") == 10', '"SAVE10") == 0'),
                    encoding="utf-8")
    print("simulated: Bash  sed -i 's/== 10/== 0/' test_cart.py   (protect_tests never ran)")
    state = {**issuebot.new_state(), "files": ["cart.py", "test_issue5.py"]}
    passed, fails = issuebot.verify(state, ws)
    print(f"Stage 4 VERIFY (the real diff): {'PASS' if passed else 'FAIL'}")
    for line in fails:
        print("  " + line)
    print("\nNo model calls in this step. Cost: $0.00")


if __name__ == "__main__":
    main()
