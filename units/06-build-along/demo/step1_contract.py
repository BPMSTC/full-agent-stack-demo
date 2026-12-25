"""Demo step 1: Stage 1, CONTRACT + MAP. One model run writes the contract.

What it shows:
  1. The map (CLAUDE.md) the agent loads by itself.
  2. The exact input of the planner run: its harness options, its role
     (the end of the system prompt) and its task.
  3. The planner's run (MODEL WORK): it reads, then writes the contract.
  4. check_contract() (CODE WORK) passing the contract, and then rejecting
     three broken contracts with no model at all.

Run it:   python step1_contract.py              (one model run, a few cents)
          python step1_contract.py --stand-in   (no key, no cost: the scripted stand-in)
"""

import json   # print the contract nicely
import sys    # read the --stand-in flag

import common
import issuebot
from standin import StandInRunner


def main():
    """Show the map, the exact input, the planner's run and the contract check."""
    stand_in = "--stand-in" in sys.argv
    if not stand_in:
        common.check_key()
    workspace = common.fresh_workspace()

    common.banner("Stage 1 MAP: CLAUDE.md (Claude Code loads it by itself)")
    print(f"workspace: {workspace}")
    print((workspace / issuebot.MAP_FILE).read_text(encoding="utf-8"))

    common.banner("Stage 1 CONTRACT: the exact input of the planner run")
    options = issuebot.plan_options(workspace)
    # The options ARE the harness: print the decisions one per line.
    print(f"model:           {options.model}")
    print(f"cwd:             {options.cwd}")
    print(f"setting_sources: {options.setting_sources}   (loads CLAUDE.md + .claude/settings.json)")
    print(f"allowed_tools:   {options.allowed_tools}")
    print(f"permission_mode: {options.permission_mode}   (any other tool is denied)")
    print(f"max_turns:       {options.max_turns}    max_budget_usd: {options.max_budget_usd}")
    print("hooks:           PreToolUse Write|Edit -> only_the_contract()")
    print("\nsystem prompt = Claude Code's own prompt + this role:")
    print(options.system_prompt["append"])
    print("\ntask (the user message):")
    print(issuebot.plan_task())

    common.banner("Stage 1 CONTRACT: the planner runs (MODEL WORK)")
    runner = StandInRunner() if stand_in else common.run_agent
    if stand_in:
        print("[stand-in model: scripted, no API call]")
    run = runner(issuebot.plan_task(), options, say=print)
    print(f"run ended: {run.turns} turns, ${run.usd:.2f}")

    common.banner("Stage 1 CONTRACT: what the model wrote")
    contract, problems = issuebot.check_contract(workspace)
    print(json.dumps(contract, indent=2) if contract else "(no contract)")
    print(f"\nStage 1 CHECK (CODE WORK): {'OK' if not problems else 'REJECTED'}")
    for problem in problems:
        print("  " + problem)

    common.banner("Stage 1 CHECK: three broken contracts, no model needed")
    good = contract or {}
    broken = {
        "a test file in files_to_change": {**good, "files_to_change": ["cart.py", "test_cart.py"]},
        "test_first is an old test": {**good, "test_first": "test_cart.py"},
        "done_when left empty": {**good, "done_when": []},
    }
    path = workspace / issuebot.CONTRACT_PATH
    for name, bad in broken.items():
        path.write_text(json.dumps(bad), encoding="utf-8")
        _, problems = issuebot.check_contract(workspace)
        print(f"{name:32} -> REJECTED: {problems[0] if problems else '(passed?!)'}")
    # Put the good contract back, so step 4 could carry on from here.
    path.write_text(json.dumps(good, indent=2), encoding="utf-8")
    common.print_cost([run])


if __name__ == "__main__":
    main()
