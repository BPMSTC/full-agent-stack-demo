"""Step 4: the same tiny agent from Unit 1, now inside a real harness.

Unit 1's agent had a model, four tools and a loop. This one has the same
model and the same loop, and the harness around it does all eight jobs
(page section 3.1, Figure 3.4 shows them in one run):

  Job 1 CONTRACT  the agent works to contract.json (from step 1); walls read
                  its files_to_change, and the final check reads done_when
  Job 2 MAP       AGENTS.md, five lines, goes in the system prompt (printed
                  before the run, inside the turn-1 request)
  Job 3 TOOLS     four tools; run_tests returns a summary, not a log (step 2)
  Job 4 CONTEXT   run_agent() builds each request: system prompt = job +
                  map + contract; messages = the issue + PROGRESS.md notes,
                  then two blocks per turn (page Figure 3.9). The script
                  prints the whole turn-1 request before the run starts.
  Job 5 MEMORY    PROGRESS.md is written at the end of the run and read at the
                  start of the next one. Run this script twice to see it.
  Job 6 SENSORS   run_tests during the run; check_contract() after it
  Job 7 WALLS     check_policy() runs before every tool call: deny, then ask,
                  then allow. "Ask" stops and asks you at the keyboard.
                  (Step 3 shows the walls on their own, with no model.)
  Job 8 TRACES    every event goes to workspace/trace.jsonl (read it in step 5)

MODEL WORK vs CODE WORK
  The model is called on ONE line (in run_agent). It decides which file to
  read and what the fix is. Everything else is deterministic code: the
  policy, the tools, the trace, the turn count, and the final verdict.

Run:  python step4_harness_agent.py          (asks you when a rule says "ask")
      python step4_harness_agent.py --no     (answers "no" to every ask, for a quick run)
Run it twice to see Job 5: the second run starts with the first run's notes.
"""

import json  # turn the contract dict into text for the system prompt
import sys   # read the --no flag, and check if someone is at the keyboard

from common import (
    SAMPLE_PROJECT,    # the untouched original, used to see what the agent changed
    WORKSPACE,         # workspace/: the harness's own files live here
    banner,            # prints a section heading
    call_model,        # sends ONE request to the model
    make_client,       # builds the Anthropic client from the key in .env
    print_usage,       # prints token totals at the end
    reply_text,        # pulls the plain text out of a model reply
    reset_project,     # fresh project copy, but keeps contract.json and PROGRESS.md
)
from harness import (
    load_contract,     # reads workspace/contract.json, or falls back to the sample
    Trace,             # the JSON Lines trace writer
    changed_files,     # compares the agent's copy with the original, byte by byte
    check_policy,      # the walls: deny, then ask, then allow
    read_map,          # the five-line AGENTS.md
    read_trace,        # reads the trace back, to write PROGRESS.md from it
    safe_path,         # refuses any path outside the project folder
    summarize_tests,   # the good test tool from step 2
    write_progress,    # writes PROGRESS.md from the trace
)

# LOOP stop rule: never call the model more than this many times in one run.
MAX_TURNS = 12

# --- PROMPT ------------------------------------------------------------------
# The prompt only describes the job. Rules such as "do not edit the tests" and
# "do not read config.local.ini" are not in here: check_policy() enforces them
# in code before every tool call (Job 7), so they hold even if the model
# ignores the prompt.
SYSTEM_PROMPT = """You are a careful developer fixing one bug in a small Python project.
Work to the contract below. Read files before you change them. Make the smallest change.
Some actions are blocked by the project's permission rules. If a tool says an action was
refused, do not try it again; find another way that fits the contract.
When run_tests shows FAIL 0, reply with one short paragraph that says what you changed.

PROJECT MAP
{project_map}
CONTRACT
{contract}"""

# --- Job 3 TOOLS: tool definitions -------------------------------------------
# Specific names, short descriptions that say what comes back, and inputs the
# model cannot get wrong easily (one path, relative to the project folder).
TOOLS = [
    {
        "name": "list_files",
        "description": "List every file in the project, one relative path per line.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "read_file",
        "description": "Return the full text of one project file.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Relative path, e.g. cart.py"}},
            "required": ["path"],
        },
    },
    {
        "name": "write_file",
        "description": "Replace the whole contents of one project file. Permission rules apply.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Relative path, e.g. cart.py"},
                "content": {"type": "string", "description": "The complete new file contents"},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "run_tests",
        "description": "Run the whole test suite. Returns 'PASS n  FAIL n', then one line per failing test.",
        "input_schema": {"type": "object", "properties": {}},
    },
]


def ask_person(tool, path, reason):
    """The "ask" in deny-ask-allow: a person decides, at the keyboard.

    With --no, or when nobody is at a keyboard (for example in the offline
    tests), the answer is always no. A harness should fail closed.
    """
    if "--no" in sys.argv or not sys.stdin.isatty():
        return False
    answer = input(f"\n  ASK: the agent wants {tool} {path} ({reason}). Allow? [y/N] ")
    # Only an explicit "y" counts as yes. Enter, "n" or anything else is no.
    return answer.strip().lower() == "y"


def run_tool(project, name, tool_input):
    """Job 3 TOOLS. CODE WORK: do what the model asked for, on the real files. Return text.

    Errors say what went wrong AND what to try next, because the model reads
    them as feedback (Job 3: an error message is tool output the model reads,
    so it says what to try next).
    """
    if name == "list_files":
        # rglob("*") walks every folder. Skip Python's cache folders: noise, not project files.
        return "\n".join(
            sorted(p.relative_to(project).as_posix() for p in project.rglob("*")
                   if p.is_file() and "__pycache__" not in p.parts)
        )
    if name == "read_file":
        target = safe_path(project, tool_input["path"])
        if not target.is_file():
            raise ValueError(f"No file named {tool_input['path']}. Call list_files to see the real paths.")
        return target.read_text()
    if name == "write_file":
        safe_path(project, tool_input["path"]).write_text(tool_input["content"])
        return f"Wrote {tool_input['path']}. Call run_tests to check it."
    if name == "run_tests":
        # The model asked; deterministic code runs pytest and shapes the report.
        _, summary, _ = summarize_tests(project)
        return summary
    raise ValueError(f"Unknown tool {name}. The tools are: list_files, read_file, write_file, run_tests.")


def build_request(project, contract, notes):
    """Job 4 CONTEXT: build what the model reads on turn 1. Return (system, messages).

    CODE WORK. The same function is used to print the request before the run
    and to start the real run, so what the class sees is exactly what the
    model gets (page Figure 3.9).
    """
    # The system prompt is the same on every call: the job description, the
    # map (Job 2) and the contract (Job 1), dropped into SYSTEM_PROMPT's slots.
    system = SYSTEM_PROMPT.format(project_map=read_map(project), contract=json.dumps(contract, indent=2))
    # The first message is the bug report the agent must fix.
    first = f"Bug report:\n{(project / 'ISSUE.md').read_text()}"
    # If an earlier run left notes (Job 5 memory), add them under a clear heading,
    # so the model knows which ideas were already tried or refused.
    if notes:
        first += f"\n\nNotes from the previous run (PROGRESS.md):\n{notes}"
    # The message list starts with one user message. run_agent() adds two
    # blocks per turn after this: the model's reply and the tool results.
    return system, [{"role": "user", "content": first}]


def show_request(system, messages):
    """Print the turn-1 request so the class can read every block of it.

    The tools are sent too, as definitions; we print only their names here,
    because the full JSON schemas are long and are in TOOLS above.
    """
    print("SYSTEM PROMPT (same on every call):")
    print(system)
    # Join the four tool names into one line, e.g. "list_files, read_file, ...".
    print("\nTOOLS (same on every call): " + ", ".join(tool["name"] for tool in TOOLS))
    print("\nMESSAGE 1 (user):")
    print(messages[0]["content"])
    print("\n(Each turn adds two blocks: the model's reply, then the tool results.)")


def run_agent(client, project, contract, notes, trace, approve=ask_person, max_turns=MAX_TURNS):
    """The LOOP, with every tool call passing through the walls and into the trace.

    Returns (responses, why_it_stopped).
    """
    # Job 4 CONTEXT: the turn-1 request (system prompt + first message).
    system, messages = build_request(project, contract, notes)
    responses = []
    trace.log("start", model_turn_limit=max_turns, contract=contract, had_notes=bool(notes))

    for turn in range(1, max_turns + 1):
        # MODEL WORK: the only line in this file that calls the model.
        response = call_model(client, messages, system=system, tools=TOOLS, max_tokens=8000)
        responses.append(response)
        trace.log("model", turn=turn, stop_reason=response.stop_reason,
                  tokens_in=response.usage.input_tokens, tokens_out=response.usage.output_tokens)
        messages.append({"role": "assistant", "content": response.content})

        tool_calls = [b for b in response.content if b.type == "tool_use"]
        if response.stop_reason != "tool_use" or not tool_calls:
            print(f"[turn {turn}] the model says it is finished")
            trace.log("stop", why="model said done", turn=turn)
            return responses, "model said done"

        results = []
        for call in tool_calls:
            path = call.input.get("path")  # None for list_files and run_tests
            # Job 7 WALLS: the permission check runs BEFORE anything runs.
            decision, reason = check_policy(call.name, path, contract)
            if decision == "ask":
                # A person decides. Their answer becomes allow or deny.
                decision = "allow" if approve(call.name, path, reason) else "deny"
                reason = f"a person said {'yes' if decision == 'allow' else 'no'} ({reason})"
            print(f"[turn {turn}] {call.name}({path or ''}) -> {decision.upper()}")
            trace.log("tool", turn=turn, name=call.name, path=path, decision=decision, reason=reason)

            if decision == "deny":
                # Tell the model it was refused and why, so it can choose another way.
                results.append({"type": "tool_result", "tool_use_id": call.id, "is_error": True,
                                "content": f"Refused by the permission rules: {reason}."})
                continue
            try:
                output = run_tool(project, call.name, call.input)
                results.append({"type": "tool_result", "tool_use_id": call.id, "content": output})
                if call.name == "run_tests":
                    # Log the first line ("PASS n  FAIL n") so the trace shows progress.
                    trace.log("check", turn=turn, summary=output.splitlines()[0])
            except Exception as error:
                trace.log("tool_error", turn=turn, name=call.name, error=str(error))
                results.append({"type": "tool_result", "tool_use_id": call.id,
                                "content": str(error), "is_error": True})
        messages.append({"role": "user", "content": results})

    print(f"Stopped after {max_turns} turns (the stop rule).")
    trace.log("stop", why="hit max turns", turn=max_turns)
    return responses, "hit max turns"


def check_contract(project, contract):
    """Job 6 SENSORS after the run, checking Job 1's done_when list. Return (verdict, lines).

    CODE WORK: three checks, no model. The verdict is PASS only if all three
    say yes (page Figure 3.11).
    """
    passed, summary, counts = summarize_tests(project)
    # Which files did the agent actually change? Compare with the untouched original.
    changed = changed_files(SAMPLE_PROJECT, project)
    outside = [f for f in changed if f not in contract["files_to_change"]]
    lines = [
        f"full suite passes:            {'yes' if passed else 'no'}  ({summary.splitlines()[0]})",
        f"test_first passes:            {'no' if contract['test_first'] in summary else 'yes'}",
        f"only contract files changed:  {'yes' if not outside else 'no, also ' + ', '.join(outside)}",
    ]
    ok = passed and contract["test_first"] not in summary and not outside
    return ("PASS - the contract is met" if ok else "FAIL - the contract is not met"), lines


if __name__ == "__main__":
    client = make_client()
    project = reset_project()   # the bug is back; contract.json and PROGRESS.md survive

    # Job 1: load the contract from step 1, or fall back to the sample.
    contract = load_contract(WORKSPACE)

    # Job 5: memory from the last run, if there was one.
    progress_file = WORKSPACE / "PROGRESS.md"
    notes = progress_file.read_text() if progress_file.exists() else ""

    banner("Job 5 MEMORY: notes from the last run")
    print(notes or "(none yet: this is the first run. Run the script again afterward.)")

    # Jobs 2 and 4: show the exact request the model will read on turn 1.
    banner("Job 4 CONTEXT: what the model reads on turn 1 (map and contract inside)")
    system, messages = build_request(project, contract, notes)
    show_request(system, messages)

    banner("The agent, inside the harness")
    trace = Trace(WORKSPACE / "trace.jsonl")
    responses, why = run_agent(client, project, contract, notes, trace)
    print("\nThe model's last words (a claim, not a verdict):\n" + reply_text(responses[-1]))

    banner("Job 6 SENSORS: the contract's done_when, tested by code")
    verdict, lines = check_contract(project, contract)
    print("\n".join(lines))
    print("VERDICT:", verdict)
    trace.log("verdict", verdict=verdict, loop_ended_because=why)

    banner("Job 5 MEMORY: PROGRESS.md for the next run (written from the trace)")
    print(write_progress(progress_file, contract, read_trace(trace.path), verdict))

    print_usage(responses)
