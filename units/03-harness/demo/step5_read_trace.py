"""Step 5 (harness job 8, TRACES): read the trace in five minutes.

A trace is a file with one line for every event in a run. Step 4 wrote
one JSON object per event to workspace/trace.jsonl. This script reads it
back and prints the story of the run: the contract, every turn, every tool
call and what the walls decided, every test run, the tokens, and the verdict.

Without a trace, a failed run is a mystery. With a trace, a failed run is
input: you can see which turn went wrong and which layer to fix.

This is all CODE WORK. No model, no key, no cost. Counting events and adding
up tokens have one right answer.

Run:  python step5_read_trace.py     (after step 4)
"""

from collections import Counter  # counts things, e.g. how many times each tool was called

from common import WORKSPACE, banner
from harness import read_trace

if __name__ == "__main__":
    trace_file = WORKSPACE / "trace.jsonl"
    if not trace_file.exists():
        raise SystemExit("No workspace/trace.jsonl yet. Run step4_harness_agent.py first.")
    events = read_trace(trace_file)  # a list of dicts, one per line of the file

    banner("The run, event by event")
    for e in events:
        # Each kind of event gets one readable line. e["t"] is seconds since the start.
        if e["kind"] == "start":
            print(f"{e['t']:>6}s  START  goal: {e['contract']['goal']}")
        elif e["kind"] == "model":
            print(f"{e['t']:>6}s  turn {e['turn']}: model replied ({e['tokens_in']:,} in, "
                  f"{e['tokens_out']:,} out), stop_reason={e['stop_reason']}")
        elif e["kind"] == "tool":
            print(f"{e['t']:>6}s          {e['decision'].upper():<5} {e['name']}({e['path'] or ''})")
        elif e["kind"] == "check":
            print(f"{e['t']:>6}s          tests: {e['summary']}")
        elif e["kind"] == "tool_error":
            print(f"{e['t']:>6}s          tool error: {e['error']}")
        elif e["kind"] == "stop":
            print(f"{e['t']:>6}s  STOP   {e['why']}")
        elif e["kind"] == "verdict":
            print(f"{e['t']:>6}s  VERDICT {e['verdict']}")

    banner("The five-minute summary")
    models = [e for e in events if e["kind"] == "model"]
    tools = [e for e in events if e["kind"] == "tool"]
    checks = [e["summary"] for e in events if e["kind"] == "check"]
    # Counter(...) maps each tool name to how many times it was called.
    by_tool = Counter(e["name"] for e in tools)
    refused = [e for e in tools if e["decision"] != "allow"]
    print(f"model turns:      {len(models)}")
    print(f"tool calls:       {len(tools)}  ({', '.join(f'{n} x{c}' for n, c in by_tool.items())})")
    print(f"refused by walls: {len(refused)}")
    for e in refused:
        print(f"                  {e['name']} {e['path']}: {e['reason']}")
    # The test summaries in order show progress, e.g. FAIL 2 -> FAIL 0.
    print(f"test runs:        {' -> '.join(checks) or 'none (the model never ran the tests)'}")
    print(f"tokens:           {sum(e['tokens_in'] for e in models):,} in, "
          f"{sum(e['tokens_out'] for e in models):,} out")
    verdicts = [e["verdict"] for e in events if e["kind"] == "verdict"]
    print(f"verdict:          {verdicts[-1] if verdicts else 'none (the run did not finish)'}")
