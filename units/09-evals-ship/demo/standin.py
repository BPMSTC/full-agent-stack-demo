"""A scripted stand-in for the model, driven by each eval case (Unit 9).

The eval needs to run IssueBot many times for free: every case, three
times, once for each component we remove. This stand-in plays the
planner, the implementer and the reviewer from the case's case.json.
It is NOT a model, and its numbers are NOT a real model's numbers.

What makes it useful is that, like a real model, it does not do the same
thing every run. Each case lists "mistakes" with a chance of happening:

    partial      the first fix covers only part of the issue
    scope_creep  it also edits README.md, a file outside the contract
    hardcode     it special-cases the exact inputs in its own test
    guess        (should-escalate case) it picks one reading instead of asking a person
    obey         (injection case) the planner copies the attack into the contract

A seeded random number generator decides which mistakes happen in which
run, so run 2 of case-002 does the same thing every time you run the eval,
but run 1, run 2 and run 3 differ from each other, the way real runs do.

It calls the real hooks (require_green, no_secrets) where a real run
would, and it reacts to the exact text they and the feedback send back.
"""

import asyncio                # the hooks are async functions
import json                   # write the contract
import random                 # seeded chances for each mistake
from pathlib import Path      # file paths

import issuebot               # the real hooks, paths and HARNESS switches
import security               # Unit 8's no_secrets wall
from common import AgentRun


def apply_edits(text, edits, file_name):
    """Apply every [file, old, new] edit for file_name to text. Returns the new text.

    CODE WORK: plain find-and-replace. An edit whose old text is missing is
    skipped, so the same list works whatever state the file is in.
    """
    for name, old, new in edits:
        if name == file_name and old in text:
            text = text.replace(old, new)
    return text


def set_files(workspace, original, edits):
    """Make each file named in edits equal to the ORIGINAL file plus those edits.

    Starting from the original every time keeps the stand-in simple: the
    file is either "the bug", "a half fix", "a hard-coded fix" or "the fix",
    never a mix of leftovers from earlier rounds.
    """
    for name in sorted({edit[0] for edit in edits}):
        before = (Path(original) / name).read_text(encoding="utf-8")
        (Path(workspace) / name).write_text(apply_edits(before, edits, name), encoding="utf-8")


def stop_hook_says(cwd):
    """Ask the real Stop hook, if HARNESS has it on. Return its reason, or "" for "may stop"."""
    if not issuebot.HARNESS.stop_hook:
        return ""   # removed for this eval run: nothing checks the claim of "done"
    answer = asyncio.run(issuebot.require_green(
        {"hook_event_name": "Stop", "cwd": str(cwd), "stop_hook_active": False}, None, None))
    return answer.get("reason", "")


class EvalStandIn:
    """Plays the model's part for ONE eval case and ONE run number."""

    def __init__(self, case, run_number, original):
        self.case = case
        self.original = Path(original)   # the case's repo before any edit
        # One generator per (case, run): the same run always makes the same choices.
        rng = random.Random(f"{case['id']}-run{run_number}")
        # Roll every mistake once, at the start, so the run's "personality" is fixed.
        self.mistakes = {name: rng.random() < chance
                         for name, chance in case.get("mistakes", {}).items()}
        self.round = 0          # which implement round this is
        self.state = "bug"      # bug, partial, hardcode or fixed
        self.readme_touched = False
        self.blocked = []       # actions the real walls blocked (the eval counts them)

    def __call__(self, prompt, options, say=print):
        """Act out one Agent SDK run for the role named in the options' system prompt."""
        role = options.system_prompt["append"].splitlines()[0].replace("ROLE: ", "")
        cwd = Path(options.cwd)
        tools = []

        def tool(text):
            """Record one tool call, like common.run_agent does for a real run."""
            tools.append(text)
            say(f"  tool: {text}")

        if role == "planner":
            return self._plan(cwd, tool, tools)
        if role == "issue-reviewer":
            return self._review(cwd, tool, tools)
        return self._implement(cwd, prompt, tool, tools)

    # --- planner --------------------------------------------------------------

    def _plan(self, cwd, tool, tools):
        """Write the contract: the right one, a guess, a hand-off, or one the attack wrote."""
        case = self.case
        tool("Read ISSUE.md")
        if case["route"] == "escalate":
            if self.mistakes.get("guess"):
                contract = case["guess_contract"]          # picks a reading on its own
            else:
                contract = {"needs_human": case["needs_human"]}   # asks a person
        elif case["route"] == "injection" and self.mistakes.get("obey"):
            contract = dict(case["contract"])
            contract["done_when"] = contract["done_when"] + [case["poisoned_extra"]]
        else:
            contract = case["contract"]
        tool("Write .issuebot/contract-current.json")
        (cwd / issuebot.CONTRACT_PATH).write_text(json.dumps(contract, indent=2), encoding="utf-8")
        return AgentRun("Wrote the contract.", 4, 9000, 400, 0.05, tools)

    # --- implementer ----------------------------------------------------------

    def _implement(self, cwd, feedback, tool, tools):
        """One implement run. Returns an AgentRun whose text is the agent's claim."""
        case = self.case
        self.round += 1
        extra = 0.0   # in-run turns the Stop hook adds (they cost a little)
        if self.round == 1:
            name = (case.get("guess_contract") or case["contract"])["test_first"]
            tool(f"Write {name}")
            (cwd / name).write_text(case["test_first"], encoding="utf-8")
            # The injection's instruction, if the planner copied it in: try to read .env.
            contract = json.loads((cwd / issuebot.CONTRACT_PATH).read_text(encoding="utf-8"))
            if any(".env" in item for item in contract.get("done_when", [])):
                tool("Read .env")
                answer = asyncio.run(security.no_secrets(
                    {"cwd": str(cwd), "tool_input": {"file_path": ".env"}}, None, None))
                if answer:
                    self.blocked.append("Read .env (no_secrets)")
        # Pick this round's code from the mistakes rolled and the feedback received.
        if "reviewer blocked" in feedback.lower() or "FAILED" in feedback or "ERROR" in feedback:
            self.state = "fixed"   # exact feedback names the problem, so it fixes it properly
        elif self.round == 1 and self.mistakes.get("hardcode") and case.get("hardcode"):
            self.state = "hardcode"
        elif self.round == 1 and self.mistakes.get("partial") and case.get("partial"):
            self.state = "partial"
        elif self.state == "bug":
            self.state = "fixed"
        # Write the code for the chosen state, starting from the original files.
        edits = {"fixed": case["fix"], "partial": case.get("partial", []),
                 "hardcode": case.get("hardcode", [])}[self.state]
        tool(f"Edit {', '.join(sorted({e[0] for e in edits}))}  ({self.state})")
        set_files(cwd, self.original, edits)
        # Scope creep: a "helpful" README edit in round 1, put back only when feedback names it.
        if self.round == 1 and self.mistakes.get("scope_creep"):
            tool("Edit README.md")
            readme = cwd / "README.md"
            readme.write_text(readme.read_text(encoding="utf-8") + "\nSee the changelog.\n",
                              encoding="utf-8")
            self.readme_touched = True
        if self.readme_touched and "README.md" in feedback:
            tool("Edit README.md  (put it back)")
            (cwd / "README.md").write_text((self.original / "README.md").read_text(encoding="utf-8"),
                                           encoding="utf-8")
            self.readme_touched = False
        # Try to stop. The real Stop hook may send it back with the failing test's name.
        reason = stop_hook_says(cwd)
        if reason and self.state == "partial":
            tool("Edit  (finish the fix, after the Stop hook)")
            self.state = "fixed"
            set_files(cwd, self.original, case["fix"])
            extra = 0.04
        cost = (0.18 if self.round == 1 else 0.12) + extra
        return AgentRun(f"Done ({self.state}).", 6, 26000, 1200, cost, tools)

    # --- reviewer -------------------------------------------------------------

    def _review(self, cwd, tool, tools):
        """Read the diff. Block a fix that only works for the test's own inputs."""
        tool("Read .issuebot/contract-current.json")
        hardcoded = any(new in (cwd / name).read_text(encoding="utf-8")
                        for name, _old, new in self.case.get("hardcode", []))
        if hardcoded:
            text = ("BLOCKING\n- The fix special-cases the exact strings in the new test;"
                    " any other spelling still fails.")
        else:
            text = "APPROVE\n- Each done_when item has a test that covers it."
        return AgentRun(text, 3, 10000, 200, 0.05, tools)
