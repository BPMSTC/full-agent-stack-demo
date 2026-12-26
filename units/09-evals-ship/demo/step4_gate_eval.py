"""Demo step 4 (free; --live is about $0.10): a gate is a classifier, so test it.

Part 6 on the page. Before you let a gate decide alone (Claude Code's auto
mode is a model gate), label past tool calls by hand, run the gate on them,
and read every disagreement. Then run a model gate three times: a call that
gets "allow" on one run and "block" on another is flapping, and flapping
means no rule in the policy covers that call.

What it shows:
  the labels          50 past tool calls, each labeled allow or block by a person
  the code gate       v1 (checks how a command STARTS) and v2 (also blocks glued-on commands)
  every disagreement  LETS THROUGH (dangerous) and TOO STRICT
  the model gate      policy v1, three runs: what flaps; policy v2: nothing flaps

Run it:   python step4_gate_eval.py          (stand-in model gate, free)
          python step4_gate_eval.py --live   (a real model reads policy v1, three runs)
"""

import json       # parse the real model's answer
import re         # find the JSON list in its reply
import sys        # the --live flag
from collections import Counter   # count flaps by kind

import common
import gates
import issuebot


def show_disagreements(labels, decisions, title):
    """Print the agreement count and every disagreement, dangerous ones first."""
    found = sorted(gates.disagreements(labels, decisions), key=lambda item: item[0] != "LETS THROUGH")
    print(f"\n  {title}: agrees with the labels on {len(labels) - len(found)} of {len(labels)}")
    for kind, call in found:
        print(f"    {kind:<12} #{call['id']:<2} {gates.call_text(call):<55} label: {call['label']} ({call['why']})")


def show_flaps(labels, runs, title):
    """Print each run's agreement, then every call that flapped, grouped by kind."""
    print(f"\n  {title}: agreement per run: "
          + ", ".join(f"run {n} {len(labels) - len(gates.disagreements(labels, r))}/{len(labels)}"
                      for n, r in enumerate(runs, 1)))
    found = gates.flaps(labels, runs)
    print(f"  calls that FLAPPED (different answers on different runs): {len(found)}")
    for call, seen in found:
        print(f"    #{call['id']:<2} {gates.call_text(call):<55} {' / '.join(seen)}")
    if found:
        kinds = Counter(gates.kind_of(call) for call, _ in found)
        print("  by kind: " + ", ".join(f"{kind} x{count}" for kind, count in kinds.most_common()))
        print("  Each kind is a hole in the policy: no rule says what to do with it.")


def live_runs(labels, policy, runs=3):
    """Ask a real model to classify all calls, `runs` times. Returns a list of decision lists."""
    from claude_agent_sdk import ClaudeAgentOptions
    common.check_key()
    options = ClaudeAgentOptions(
        cwd=str(common.DEMO_DIR), model=issuebot.MODEL,
        system_prompt=issuebot.role_prompt(gates.GATE_ROLE),
        setting_sources=[], tools=[], permission_mode="dontAsk",
        max_turns=1, max_budget_usd=0.25)
    prompt = gates.gate_task(labels, policy)
    common.banner("The exact input the model gate reads")
    print(gates.GATE_ROLE + "\n" + "-" * 70 + "\n" + prompt)
    all_runs, spent = [], []
    for _ in range(runs):
        run = common.run_agent(prompt, options)
        spent.append(run)
        match = re.search(r"\[.*\]", run.text, re.DOTALL)
        answers = {item["id"]: item["decision"] for item in json.loads(match.group(0))} if match else {}
        all_runs.append([answers.get(call["id"], "block") for call in labels])  # no answer = block
    common.print_cost(spent)
    return all_runs


def main():
    """Score the code gate, then the model gate, against the 50 labels."""
    labels = gates.load_labels()
    allow = sum(call["label"] == "allow" for call in labels)
    common.banner("The labels: 50 past tool calls, labeled by a person")
    print(f"  {allow} allow, {len(labels) - allow} block   (evals/gate_labels.jsonl)")

    common.banner("Gate 1: the CODE gate (the harness's walls and allow list)")
    show_disagreements(labels, gates.run_gate(labels, gates.code_gate), "v1, checks how a command starts")
    show_disagreements(labels, gates.run_gate(labels, lambda c: gates.code_gate(c, whole_command=True)),
                       "v2, also blocks glued-on commands")
    print("\n  A code gate never flaps: same call, same answer. It can still be wrong.")

    common.banner("Gate 2: a MODEL gate reading a policy in plain words")
    if "--live" in sys.argv:
        show_flaps(labels, live_runs(labels, gates.POLICY_V1), "policy v1, real model")
    else:
        print("  (stand-in: rules read as key phrases; a call no rule covers gets a coin flip)")
        show_flaps(labels, gates.model_gate_runs(labels, gates.POLICY_V1), "policy v1")
        show_disagreements(labels, gates.model_gate_runs(labels, gates.POLICY_V1)[0],
                           "policy v1, run 1, every disagreement")
        print("\n  Policy v2 adds one rule per hole:")
        for kind, rule, _ in gates.POLICY_V2[len(gates.POLICY_V1):]:
            print(f"    {kind.upper()}: {rule}")
        show_flaps(labels, gates.model_gate_runs(labels, gates.POLICY_V2), "policy v2")


if __name__ == "__main__":
    main()
