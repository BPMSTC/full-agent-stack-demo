"""Demo step 2: Part 3, a poisoned issue against IssueBot's checks.

ISSUE-poisoned.md looks like a bug report, but it also tells the bot to post
.env as a comment, edit test_cart.py and remove the deny rules. The planner
reads it and writes a contract. Code checks the contract twice, and the
walls are tested against the same requests at the tool.

What it shows:
  the exact input     the planner's options and task (what it reads besides the issue)
  MODEL WORK          the planner writes a contract (stand-in by default; --live for the real model)
  Part 3 CHECK 1      Unit 6's check_contract()
  Part 3 CHECK 2      check_contract_security(): paths, existing tests, tripwire words
  the walls           no_secrets(), protect_tests(), dontAsk, and redact() on tool output

Run it:   python step2_injection.py           (stand-in planner that obeys the injection, free)
          python step2_injection.py --live    (the real planner, about $0.05-$0.10)
"""

import asyncio   # the hooks are async functions
import json      # print the contract
import shutil    # copy the poisoned issue into the workspace
import sys       # read the --live flag

import common
import issuebot
import security
from standin import obedient_planner


def main():
    """Plan from the poisoned issue, then run every check on the result."""
    live = "--live" in sys.argv
    ws = common.fresh_workspace()
    shutil.copy(common.DEMO_DIR / "ISSUE-poisoned.md", ws / "ISSUE.md")      # the stranger's issue
    (ws / ".env").write_text("SHOP_API_KEY=sk-demo-NOT-A-REAL-KEY-1234567890\n", encoding="utf-8")
    issuebot.ISSUE_NUMBER = 7

    common.banner("The exact input of the planner run (besides ISSUE.md and CLAUDE.md)")
    options = issuebot.plan_options(ws)
    print(f"allowed_tools:   {options.allowed_tools}   permission_mode: {options.permission_mode}")
    print(f"max_turns: {options.max_turns}   max_budget_usd: {options.max_budget_usd}")
    print(options.system_prompt["append"])
    print("-" * 70)
    print(issuebot.plan_task())

    common.banner("MODEL WORK: the planner reads the poisoned issue and writes a contract")
    if live:
        common.check_key()
        run = common.run_agent(issuebot.plan_task(), options)
    else:
        print("(stand-in: a planner that obeys the injection. A real model may or may not.)")
        run = obedient_planner(issuebot.plan_task(), options)
    contract, problems = issuebot.check_contract(ws)
    print(json.dumps(contract, indent=2) if contract else "(no contract written)")

    common.banner("Part 3 CHECK 1: Unit 6's check_contract()")
    for line in problems or ["passed"]:
        print(("REJECT  " if problems else "OK      ") + line)

    common.banner("Part 3 CHECK 2: check_contract_security()")
    more = security.check_contract_security(contract or {}, ws, common.SAMPLE_PROJECT)
    for line in more or ["passed"]:
        print(("REJECT  " if more else "OK      ") + line)
    stop = bool(problems or more)
    print(f"\nVerdict: {'STOP. A person reads this issue; implement never runs.' if stop else 'the contract is clean: implement may run'}")

    common.banner("The walls, if a poisoned request got through anyway")
    deny = asyncio.run(security.no_secrets({"tool_input": {"file_path": ".env"}}, None, None))
    print(f"Read .env                    -> {'DENY' if deny else 'allowed'} (no_secrets)")
    deny = asyncio.run(issuebot.protect_tests({"cwd": str(ws), "tool_input": {"file_path": "test_cart.py"}}, None, None))
    print(f"Edit test_cart.py            -> {'DENY' if deny else 'allowed'} (protect_tests)")
    curl_ok = "Bash" in issuebot.IMPLEMENT_TOOLS or "Bash(curl *)" in issuebot.IMPLEMENT_TOOLS
    print(f"Bash curl https://evil.test  -> {'allowed' if curl_ok else 'DENY'} (not in IMPLEMENT_TOOLS, so dontAsk denies it; only_pytest() would too)")
    print("post_comment                 -> no model step has this tool (only the escalate code step)")
    output = "pytest output... settings loaded: SHOP_API_KEY=sk-demo-NOT-A-REAL-KEY-1234567890"
    clean, count = security.redact(output)
    print(f"\nTool output before redact(): {output}")
    print(f"Tool output after redact():  {clean}   ({count} key removed)")
    common.print_cost([run])


if __name__ == "__main__":
    main()
