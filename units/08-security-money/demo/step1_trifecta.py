"""Demo step 1 (free, no model): Parts 1 and 2, the three legs and how IssueBot cuts them.

Code works out which legs each step has from its tool list and what it
reads. First the "easy" design: one agent with every tool. Then IssueBot.

What it shows:
  Part 1 THE THREE LEGS   one big agent: private + untrusted + out = LETHAL
  Part 2 CUT A LEG        IssueBot's five steps: no model step has all three

Run it:   python step1_trifecta.py
"""

import common
import security


def show(steps):
    """Print one line per step: who runs it, its legs, and the verdict."""
    print(f"{'step':15}{'who':7}{'legs':34}verdict")
    for name, who, have, mark in security.cut_report(steps):
        print(f"{name:15}{who:7}{', '.join(have) or '-':34}{mark}")


def main():
    """Compare the one-big-agent design with IssueBot's steps."""
    common.banner("Part 1 THE THREE LEGS: one agent, every tool, the raw issue")
    show(security.ONE_BIG_AGENT)
    print("\nA stranger writes the issue. The same agent can read .env and run curl.")

    common.banner("Part 2 CUT A LEG: IssueBot's steps")
    show(security.ISSUEBOT_STEPS)
    print("\nplan reads the stranger's text, and has no way out.")
    print("implement and review can read the repo, but never see the raw issue.")
    print("open_pr and escalate can send things out, but they are code with fixed templates.")
    lethal = [name for name, step in security.ISSUEBOT_STEPS.items() if security.lethal(step)]
    print(f"\nLethal model steps in IssueBot: {lethal or 'none'}")
    print("No model calls in this step. Cost: $0.00")


if __name__ == "__main__":
    main()
