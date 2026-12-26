"""Demo step 4 (one model call, about $0.05): the model as a second opinion.

Reading a messy transcript and naming what went wrong is judgment, so a
model can help with Part 1 and Part 2. Checking its answer is not judgment:
code confirms the symptom is in the table, the layer matches the table,
the evidence line is really in the transcript, and the detectors agree.

What it shows:
  the transcript    IssueBot's raw output for one case, with no labels added
  the exact input   the whole prompt the model reads (print it, read it)
  MODEL WORK        one Agent SDK run with NO tools and one turn: it can only read and answer
  CODE WORK         four checks on the model's answer

Run it:   python step4_ask_the_model.py              (case C, real model)
          python step4_ask_the_model.py B            (a harder case)
          python step4_ask_the_model.py --stand-in   (no key, no cost: a scripted answer)
"""

import json   # read the model's JSON answer
import re     # find the JSON object in the reply
import sys    # command-line flags

from claude_agent_sdk import ClaudeAgentOptions   # the harness for this one call

import common
import issuebot
import layers


def diagnose_options():
    """The harness for the diagnosis run: no tools at all, one turn, a small budget."""
    return ClaudeAgentOptions(
        cwd=str(common.WORKSPACE),
        model=issuebot.MODEL,
        system_prompt=issuebot.role_prompt(layers.DIAGNOSE_ROLE),
        setting_sources=[],        # load no CLAUDE.md: the model reads only what we send
        tools=[],                  # HARNESS: no built-in tools, so it can only read and answer
        permission_mode="dontAsk",
        max_turns=1,               # LOOP: one answer, no back-and-forth
        max_budget_usd=0.20,
    )


def standin_diagnoser(prompt, options, say=print):
    """A scripted answer for --stand-in: names scope creep, quoting a real transcript line."""
    evidence = next((line.strip() for line in prompt.splitlines() if "README.md" in line
                     and "tool:" in line), "")
    answer = {"symptom": "scope_creep", "layer": "HARNESS", "evidence": evidence,
              "first_fix": "Compare the real diff with the contract's file list in verify()."}
    return common.AgentRun(json.dumps(answer, indent=2), 1, 3000, 120, 0.0, [])


def parse_answer(text):
    """Pull the first {...} object out of the model's reply. Returns a dict, or None."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    try:
        return json.loads(match.group(0)) if match else None
    except json.JSONDecodeError:
        return None


def main():
    """Capture one case's raw output, ask the model to diagnose it, then check the answer."""
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    stand_in = "--stand-in" in sys.argv
    name = args[0].upper() if args else "C"

    # CODE WORK: run the broken case and keep every line it printed.
    lines = []
    _, _, found = layers.run_case(name, say=lambda *parts: lines.append(" ".join(map(str, parts))))
    transcript = "\n".join(lines).strip()
    prompt = layers.diagnose_task(transcript)

    common.banner("The exact input the model reads (system prompt + task)")
    print(diagnose_options().system_prompt["append"])
    print("-" * 70)
    print(prompt)

    common.banner("MODEL WORK: one run, no tools, one turn")
    if stand_in:
        runner = standin_diagnoser
        print("(stand-in: a scripted answer, no model, no cost)")
    else:
        common.check_key()
        runner = common.run_agent
    run = runner(prompt, diagnose_options())
    print(run.text)

    common.banner("CODE WORK: check the model's answer")
    answer = parse_answer(run.text)
    checks = layers.check_diagnosis(answer, transcript, found)
    for check, passed, detail in checks:
        print(f"[{'PASS' if passed else 'FAIL'}] {check:36} {detail}")
    verdict = all(passed for _, passed, _ in checks)
    print(f"\nVerdict: {'TRUST the diagnosis' if verdict else 'DO NOT trust it yet: look at the evidence yourself'}")
    common.print_cost([run])


if __name__ == "__main__":
    main()
