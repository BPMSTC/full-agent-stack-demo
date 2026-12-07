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

MODEL WORK vs CODE WORK
  The model is called on exactly one line (inside run_agent). It makes the
  judgment calls: where the bug is, what the fix looks like, which tool to
  ask for next. Everything else in this file is ordinary, deterministic
  Python: running tools, enforcing the walls, counting turns, and the final
  verdict. The model can only ASK for run_tests; this code RUNS it.

You will build each of these layers properly in later units. Today the
point is only this: the model did not get smarter between step 2 and
step 3. Its surroundings did.

Run:  python step3_tiny_agent.py
"""

from pathlib import Path  # used to look at just the file name part of a path

# Shared helpers from common.py. Each one is explained where it is defined.
from common import (
    SAMPLE_PROJECT,    # path to the buggy sample project (never edited)
    banner,            # prints a section heading
    call_model,        # sends ONE request to the model
    fresh_workspace,   # copies the sample project to ./workspace and returns that path
    make_client,       # builds the Anthropic client from the key in .env
    print_usage,       # prints token totals at the end
    reply_text,        # pulls the plain text out of a model reply
    run_tests,         # runs pytest (deterministic code, not the model)
)

# LOOP stop rule: never call the model more than this many times in one run.
# Without it, a confused agent could keep going (and spending) forever.
# Counting turns is code work: it is arithmetic, never a guess.
MAX_TURNS = 10

# --- PROMPT: the words ------------------------------------------------------
# The system prompt is the standing instruction sent with every call.
# It says what the job is, what is off limits, and what "done" means.
# Note: "Do not edit the tests" here is only a request (a wish). The real
# rule is enforced in code by run_tool() below (a wall).
SYSTEM_PROMPT = """You are a careful developer fixing one bug in a small Python project.
Use the tools to look at the files before you change anything.
Make the smallest change that fixes the bug. Do not edit the tests.
You are done when run_tests reports that every test passes.
When you are done, reply with one short paragraph that says what you changed."""

# --- HARNESS: the tools the agent may use -----------------------------------
# Each tool is described to the model with three things:
#   name         - what the model writes when it wants the tool
#   description  - plain words the model reads to decide when to use it
#   input_schema - the shape of the input (a JSON Schema), so the model knows what to send
# The model never runs these. It only asks; run_tool() below does the work.
TOOLS = [
    {
        "name": "list_files",
        "description": "List the files in the project folder.",
        "input_schema": {"type": "object", "properties": {}},  # takes no input
    },
    {
        "name": "read_file",
        "description": "Read one file from the project folder.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "File name, e.g. cart.py"}},
            "required": ["path"],  # the model must always say which file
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
            "required": ["path", "content"],  # both are needed to write a file
        },
    },
    {
        "name": "run_tests",
        "description": "Run the project's unit tests with pytest and return the output.",
        "input_schema": {"type": "object", "properties": {}},  # takes no input
    },
]


def safe_path(workspace, name):
    """HARNESS wall: refuse any path that points outside the workspace folder.

    This is deterministic code on purpose. A model can be talked out of a rule
    in its prompt; an if statement cannot.
    """
    # Join the requested name onto the workspace and resolve it to a full path.
    # resolve() also collapses tricks like "../" so they can't sneak past the check.
    target = (workspace / name).resolve()
    # The target is safe only if the workspace folder is one of its parent folders.
    if workspace.resolve() not in target.parents:
        # Raising an error stops the tool. run_agent() catches it and tells the model.
        raise ValueError(f"{name} is outside the project folder")
    return target


def run_tool(workspace, name, tool_input):
    """Do what the model asked for, on the real computer, and return a text result.

    The model only produced a request like {"name": "read_file", "input": {...}}.
    This function is where the action actually happens, in plain Python.
    """
    if name == "list_files":
        # iterdir() lists everything in the folder; keep files only and sort the names.
        return "\n".join(sorted(p.name for p in workspace.iterdir() if p.is_file()))

    if name == "read_file":
        # Check the path against the wall first, then read the file as text.
        return safe_path(workspace, tool_input["path"]).read_text()

    if name == "write_file":
        # HARNESS wall: never let the agent change the tests. Otherwise it could
        # "pass" by weakening the tests instead of fixing the bug.
        # Path(...).name is just the file name, e.g. "test_cart.py".
        if Path(tool_input["path"]).name.startswith("test_"):
            raise ValueError("Editing the tests is not allowed")
        # Check the path against the wall, then replace the file's contents.
        safe_path(workspace, tool_input["path"]).write_text(tool_input["content"])
        return f"Wrote {tool_input['path']}"

    if name == "run_tests":
        # The model asked for the tests; deterministic code runs them.
        # We return pytest's real output so the model sees exactly what failed.
        _, output = run_tests(workspace)  # _ means "ignore this value" (the True/False)
        return output

    # The model asked for a tool that doesn't exist. Say so instead of guessing.
    raise ValueError(f"Unknown tool: {name}")


def run_agent(client, workspace, issue, max_turns=MAX_TURNS):
    """The LOOP. Returns the list of model replies and why the loop stopped."""
    # CONTEXT: what the model reads on the first call. Later calls add more
    # to this list: its own replies and the tool results.
    messages = [{"role": "user", "content": f"Here is the bug report.\n\n{issue}"}]
    responses = []  # every reply, kept so we can count tokens at the end

    # range(1, max_turns + 1) counts 1, 2, ... max_turns. This is the stop rule in action.
    for turn in range(1, max_turns + 1):
        # MODEL WORK: the only line in this file that calls the model.
        # We send the WHOLE conversation every time, because the model has no memory.
        response = call_model(client, messages, system=SYSTEM_PROMPT, tools=TOOLS)
        responses.append(response)

        # Keep the model's whole reply in the history, so the next call can see it.
        # (Send back response.content as-is; it can hold text, thinking and tool requests.)
        messages.append({"role": "assistant", "content": response.content})

        # Find any tool requests in the reply. A reply can ask for more than one tool.
        tool_calls = [block for block in response.content if block.type == "tool_use"]

        # stop_reason tells us why the model stopped writing. "tool_use" means it is
        # waiting for tool results. Anything else (like "end_turn") means it thinks
        # it is finished. Note: "finished" is the model's opinion, not proof.
        if response.stop_reason != "tool_use" or not tool_calls:
            print(f"\n[turn {turn}] The model says it is finished.")
            return responses, "model said done"

        # CODE WORK: run every tool the model asked for and collect the results.
        results = []
        for call in tool_calls:
            print(f"[turn {turn}] model asks for {call.name}({_short(call.input)})")
            try:
                # Do the real work, on the real files.
                output = run_tool(workspace, call.name, call.input)
                # tool_use_id ties this result to the request it answers.
                results.append({"type": "tool_result", "tool_use_id": call.id, "content": output})
            except Exception as error:
                # If a tool fails or a wall refuses it, tell the model what went wrong
                # instead of crashing. is_error marks the result as a failure, so the
                # model can try something else on its next turn.
                print(f"           -> refused: {error}")
                results.append(
                    {"type": "tool_result", "tool_use_id": call.id, "content": str(error), "is_error": True}
                )

        # Send the results back as the next "user" message. This is the feedback
        # that lets the model see what really happened and try again.
        messages.append({"role": "user", "content": results})

    # We only get here if the for loop ran out of turns without the model finishing.
    print(f"\nStopped after {max_turns} turns (the stop rule), not because the work was done.")
    return responses, "hit max turns"


def _short(tool_input):
    """Shorten a tool input for printing, so a whole file does not scroll past."""
    # Turn {"path": "cart.py"} into the text  path='cart.py'
    text = ", ".join(f"{k}={v!r}" for k, v in tool_input.items())
    # Keep short inputs as they are; cut long ones to 57 characters plus "...".
    return text if len(text) < 60 else text[:57] + "..."


# This block runs only when you start the file directly (python step3_tiny_agent.py),
# not when another file imports it. The offline tests import run_agent() without
# running the demo, thanks to this check.
if __name__ == "__main__":
    client = make_client()                              # build the client (needs the key)
    workspace = fresh_workspace()                       # a clean copy the agent may edit
    issue = (SAMPLE_PROJECT / "ISSUE.md").read_text()   # the bug report, as one string

    banner("Before: run the tests in a fresh copy of the project")
    # [1] picks the output text from run_tests' (passed, output) pair; [-1] is its last line.
    print(run_tests(workspace)[1].splitlines()[-1])

    banner("The agent loop")
    responses, why = run_agent(client, workspace, issue)
    # Show what the model claimed at the end. It is a claim, not a verdict.
    print("\nThe model's last words:\n" + reply_text(responses[-1]))

    # --- CHECK: we decide if it worked, not the model --------------------------
    banner("The check: we run the tests ourselves")
    # Deterministic code gives the verdict. Even if the model said "all tests pass",
    # this is the line that decides whether that is true.
    passed, output = run_tests(workspace)
    print(output.splitlines()[-1])
    print("VERDICT:", "FIXED - tests pass" if passed else "NOT FIXED - tests still fail")
    print(f"(Loop ended because: {why}. Edited copy is in ./workspace)")

    # Show how many calls and tokens this run used.
    print_usage(responses)
