"""Demo step 5 (free unless --live): Stage 5, the trigger and the weekly loop.

What it shows:
  Stage 5 TRIGGER      should_start() on four made-up GitHub events
  Stage 5 WEEKLY LOOP  a week of trace lines (sample_traces.jsonl) grouped and
                       counted by cause (CODE WORK), then the exact prompt that
                       asks the model for ONE harness change for the top cause

The counting is free. Sending the prompt is the only model work, and it
is optional (--live), because the proposal goes to a person anyway.

Run it:   python step5_weekly.py           (free: count, and print the prompt)
          python step5_weekly.py --live    (also send the prompt: one short run)
"""

import json   # read the trace lines
import sys    # read the --live flag

import common
import issuebot
from claude_agent_sdk import ClaudeAgentOptions


def main():
    """Check four trigger events, then count last week's failures by cause."""
    common.banner(f"Stage 5 TRIGGER should_start(): label '{issuebot.TRIGGER_LABEL}' by a collaborator")
    collaborators = {"maria", "dev-lead"}
    events = [
        {"action": "labeled", "label": "issuebot", "sender": "maria"},
        {"action": "labeled", "label": "bug", "sender": "maria"},
        {"action": "labeled", "label": "issuebot", "sender": "random-visitor"},
        {"action": "opened", "label": "", "sender": "dev-lead"},
    ]
    for event in events:
        start = issuebot.should_start(event, collaborators)
        print(f"{json.dumps(event):70} -> {'START' if start else 'ignore'}")

    common.banner("Stage 5 WEEKLY LOOP: last week's trace lines, grouped by cause (CODE WORK)")
    path = common.DEMO_DIR / "sample_traces.jsonl"
    lines = [json.loads(text) for text in path.read_text(encoding="utf-8").splitlines() if text.strip()]
    runs = {line["issue"] for line in lines}
    print(f"{len(lines)} trace lines from {len(runs)} issues, {path.name}")
    counts, examples = issuebot.group_failures(lines)
    for cause, count in counts.most_common():
        print(f"  {count}  {'#' * count:6} {cause}")
    top, top_count = counts.most_common(1)[0]
    print(f"\ntop cause: {top} ({top_count} of {sum(counts.values())} failed steps)")

    common.banner("Stage 5 WEEKLY LOOP: the exact prompt for the model (MODEL WORK)")
    prompt = issuebot.weekly_prompt(top, examples[top])
    print(prompt)

    if "--live" not in sys.argv:
        print("\n(not sent: add --live to send it. A person reads the proposal and merges it.)")
        print("No model calls in this step. Cost: $0.00")
        return
    common.check_key()
    options = ClaudeAgentOptions(
        model=common.MODEL,
        cwd=str(common.SAMPLE_PROJECT),       # it may read the project to aim its proposal
        setting_sources=[],                   # no map needed for this one question
        allowed_tools=["Read", "Grep", "Glob"],
        permission_mode="dontAsk",
        max_turns=4,
        max_budget_usd=0.30,
    )
    run = common.run_agent(prompt, options)
    common.banner("Stage 5 WEEKLY LOOP: the model's proposal (a person decides)")
    print(run.text)
    common.print_cost([run])


if __name__ == "__main__":
    main()
