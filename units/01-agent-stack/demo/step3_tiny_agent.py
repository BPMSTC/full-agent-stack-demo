"""Step 3: the SAME model, now inside a tiny agent.

Same model as step 2. Same bug report. What changes is everything AROUND
the model:

  PROMPT   - clear words about the job and what "done" means
  CONTEXT  - the issue, plus whatever the agent reads with its tools
  HARNESS  - four tools, and a wall: the tools only touch ./workspace
  LOOP     - call the model, run the tools it asks for, send the results
             back, repeat; stop when it says it is done or hits MAX_TURNS
  CHECK    - after the loop, WE run the tests. The model's word is not proof.

(GRAPH is the one layer missing: this agent has a single step. Unit 5.)

You will build each of these layers properly in later units. Today the
point is only this: the model did not get smarter between step 2 and
step 3. Its surroundings did.

Run:  python step3_tiny_agent.py
"""

from pathlib import Path

from common import (
    SAMPLE_PROJECT,
    banner,
    call_model,
    fresh_workspace,
    make_client,
    print_usage,
    reply_text,
    run_tests,
)

MAX_TURNS = 10  # LOOP stop rule: never call the model more than this many times

# --- PROMPT: the words ------------------------------------------------------
SYSTEM_PROMPT = """You are a careful developer fixing one bug in a small Python project.
Use the tools to look at the files before you change anything.
Make the smallest change that fixes the bug. Do not edit the tests.
You are done when run_tests reports that every test passes.
When you are done, reply with one short paragraph that says what you changed."""

# --- HARNESS: the tools the agent may use -----------------------------------
# Each tool is a name, a description the model reads, and the shape of its input.
TOOLS = [
    {
        "name": "list_files",
        "description": "List the files in the project folder.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "read_file",
        "description": "Read one file from the project folder.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "File name, e.g. cart.py"}},
            "required": ["path"],
        },
    },
    {
        "name": "write_file",
        "description": "Replace the whole contents of one file in the project folder.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string", "description": "The complete new file contents"},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "run_tests",
        "description": "Run the project's unit tests with pytest and return the output.",
        "input_schema": {"type": "object", "properties": {}},
    },
]


def safe_path(workspace, name):
    """HARNESS wall: refuse any path that points outside the workspace folder."""
    target = (workspace / name).resolve()
    if workspace.resolve() not in target.parents:
        raise ValueError(f"{name} is outside the project folder")
    return target


def run_tool(workspace, name, tool_input):
    """Do what the model asked for, on the real computer, and return a text result."""
    if name == "list_files":
        return "\n".join(sorted(p.name for p in workspace.iterdir() if p.is_file()))
    if name == "read_file":
        return safe_path(workspace, tool_input["path"]).read_text()
    if name == "write_file":
        if Path(tool_input["path"]).name.startswith("test_"):
            raise ValueError("Editing the tests is not allowed")
        safe_path(workspace, tool_input["path"]).write_text(tool_input["content"])
        return f"Wrote {tool_input['path']}"
    if name == "run_tests":
        _, output = run_tests(workspace)
        return output
    raise ValueError(f"Unknown tool: {name}")


def run_agent(client, workspace, issue, max_turns=MAX_TURNS):
    """The LOOP. Returns the list of model replies and why the loop stopped."""
    # CONTEXT: what the model reads on the first call
    messages = [{"role": "user", "content": f"Here is the bug report.\n\n{issue}"}]
    responses = []

    for turn in range(1, max_turns + 1):
        response = call_model(client, messages, system=SYSTEM_PROMPT, tools=TOOLS)
        responses.append(response)

        # Keep the model's whole reply in the history, so the next call can see it.
        messages.append({"role": "assistant", "content": response.content})

        tool_calls = [block for block in response.content if block.type == "tool_use"]
        if response.stop_reason != "tool_use" or not tool_calls:
            print(f"\n[turn {turn}] The model says it is finished.")
            return responses, "model said done"

        # Run every tool the model asked for and collect the results.
        results = []
        for call in tool_calls:
            print(f"[turn {turn}] model asks for {call.name}({_short(call.input)})")
            try:
                output = run_tool(workspace, call.name, call.input)
                results.append({"type": "tool_result", "tool_use_id": call.id, "content": output})
            except Exception as error:  # tell the model what went wrong instead of crashing
                print(f"           -> refused: {error}")
                results.append(
                    {"type": "tool_result", "tool_use_id": call.id, "content": str(error), "is_error": True}
                )

        # Send the results back. This is the feedback that lets the model try again.
        messages.append({"role": "user", "content": results})

    print(f"\nStopped after {max_turns} turns (the stop rule), not because the work was done.")
    return responses, "hit max turns"


def _short(tool_input):
    """Shorten a tool input for printing, so a whole file does not scroll past."""
    text = ", ".join(f"{k}={v!r}" for k, v in tool_input.items())
    return text if len(text) < 60 else text[:57] + "..."


if __name__ == "__main__":
    client = make_client()
    workspace = fresh_workspace()
    issue = (SAMPLE_PROJECT / "ISSUE.md").read_text()

    banner("Before: run the tests in a fresh copy of the project")
    print(run_tests(workspace)[1].splitlines()[-1])

    banner("The agent loop")
    responses, why = run_agent(client, workspace, issue)
    print("\nThe model's last words:\n" + reply_text(responses[-1]))

    # --- CHECK: we decide if it worked, not the model --------------------------
    banner("The check: we run the tests ourselves")
    passed, output = run_tests(workspace)
    print(output.splitlines()[-1])
    print("VERDICT:", "FIXED - tests pass" if passed else "NOT FIXED - tests still fail")
    print(f"(Loop ended because: {why}. Edited copy is in ./workspace)")

    print_usage(responses)
