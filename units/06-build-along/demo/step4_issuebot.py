"""Demo step 4: IssueBot from issue to pull request, all five stages live.

This is the whole build-along in one run. The graph (Stage 4) runs:
    plan -> implement -> verify -> (implement again?) -> review -> open_pr -> human_gate
with the contract and map (Stage 1), the sensors and verify hook
(Stage 2), and the walls, state file and trace lines (Stage 3) on.

You answer the human gate yourself. Answer n the first time: the run
stops and saves its state. Then run it again with --resume and answer y.
The resumed run asks again and makes no model calls.

Run it:   python step4_issuebot.py              (live: 3 to 5 Agent SDK runs, under $1 on Opus)
          python step4_issuebot.py --resume     (continue from .issuebot/state.json)
          python step4_issuebot.py --yes        (answer y at the gate without asking)
          python step4_issuebot.py --stand-in   (no key, no cost: the scripted stand-in)
          python step4_issuebot.py --issue assignment/ISSUE-6.md   (work on another issue)
"""

import re    # find the issue number in the --issue file name
import shutil  # copy the --issue file into the workspace
import sys   # read the flags
from pathlib import Path  # take the file name from the --issue path

import common
import issuebot
from standin import StandInRunner


def main():
    """Run the graph, then print the verdict from our own checks."""
    stand_in = "--stand-in" in sys.argv
    resume = "--resume" in sys.argv
    if not stand_in and not resume:
        common.check_key()

    if resume:
        workspace = common.WORKSPACE
        # The saved state remembers which issue this run was about (and so the PR's name).
        issuebot.ISSUE_NUMBER = issuebot.load_state(workspace)["issue"]
        common.banner(f"IssueBot: resuming from {issuebot.STATE_PATH}")
    else:
        workspace = common.fresh_workspace()
        if "--issue" in sys.argv:
            # Swap in another issue: copy it over ISSUE.md and take its number from the name.
            issue_file = sys.argv[sys.argv.index("--issue") + 1]
            shutil.copy(issue_file, workspace / "ISSUE.md")
            issuebot.ISSUE_NUMBER = int(re.search(r"(\d+)", Path(issue_file).name).group(1))
        common.banner(f"IssueBot: Issue #{issuebot.ISSUE_NUMBER} -> pull request")
    print(f"workspace: {workspace}")
    if stand_in:
        print("[stand-in model: scripted, no API call]")

    runner = StandInRunner() if stand_in else common.run_agent
    ask = (lambda question: print(question + "y") or "y") if "--yes" in sys.argv else input
    state = issuebot.run_graph(workspace, runner=runner, ask=ask, resume=resume)

    common.banner("VERDICT (our own checks, not the model's word)")
    passed, output = common.run_tests(workspace)
    print(f"tests:          {'PASS' if passed else 'FAIL'}  ({output.splitlines()[-1] if output else ''})")
    print(f"files changed:  {common.changed_files(common.SAMPLE_PROJECT, workspace)}")
    print(f"verify rounds:  {state['attempts']}   fail_counts: {state['fail_counts']}")
    print(f"pull request:   {state['pr'] or '(none)'}")
    print(f"outcome:        {state['outcome']}")
    common.print_cost(state["_runs"])
    print("\nSee the model's change:")
    # Quotes around each path, because a folder name with spaces (common on
    # Windows) would otherwise split one path into two arguments.
    print(f'  git diff --no-index "{common.SAMPLE_PROJECT / "cart.py"}" "{workspace / "cart.py"}"')
    print(f'  type (Windows) or cat (Mac, Linux): "{workspace / ".issuebot" / f"PR-{issuebot.ISSUE_NUMBER}.md"}"')


if __name__ == "__main__":
    main()
