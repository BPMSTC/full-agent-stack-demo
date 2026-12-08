"""Step 1 (harness job 1, CONTRACT): write the request as a contract.

A contract is the request as a JSON file with five fields: goal, constraints,
files_to_change, test_first and done_when. ISSUE.md is a bug report with no
finish line a program can check; the contract adds one. Page: Figure 3.5.

  MODEL WORK  read a messy bug report and write the contract (judgment)
  CODE WORK   check the contract is usable: right keys, real files, a real
              test, nothing off limits (one right answer, so code decides)

The contract is saved to workspace/contract.json, OUTSIDE the project folder
the agent's tools can reach. The agent in step 4 reads the contract, but it
cannot rewrite it to make the job easier.

Run:  python step1_contract.py
"""

import json  # write the contract to a file as JSON

# Shared helpers from common.py. Each is explained where it is defined.
from common import (
    WORKSPACE,         # the harness's scratch folder (holds contract.json)
    banner,            # prints a section heading
    call_model,        # sends ONE request to the model
    fresh_workspace,   # wipes workspace/ and copies the sample project into workspace/project
    make_client,       # builds the Anthropic client from the key in .env
    print_usage,       # prints token totals at the end
    reply_text,        # pulls the plain text out of a model reply
)
from harness import CONTRACT_KEYS, parse_contract, read_map, test_names, validate_contract

# --- PROMPT: the words for the contract writer ------------------------------
# A clear prompt (Unit 2): a role, the exact output shape, and what each key means.
# {keys} and {tests} are filled in below with real values from the project, so
# the model chooses from facts instead of guessing names.
CONTRACT_PROMPT = """You turn a bug report into a work contract for a coding agent.
Reply with ONE JSON object and nothing else. Use exactly these keys: {keys}.

goal             one sentence: what is true when the bug is fixed (use the numbers from the report)
constraints      a list of limits the fix must respect (read the project map)
files_to_change  a list of the source files the fix needs. Never a test file, never migrations/
test_first       the name of ONE existing test that fails now and must pass after the fix
done_when        a list of checks a program could run to decide the work is done

Existing tests in this project: {tests}"""


def write_contract(client, project):
    """MODEL WORK: ask the model for a contract. Return (contract_or_None, response)."""
    # CONTEXT: the bug report plus the five-line project map (harness job 2).
    issue = (project / "ISSUE.md").read_text()
    context = f"Project map (AGENTS.md):\n{read_map(project)}\n\nBug report (ISSUE.md):\n{issue}"
    system = CONTRACT_PROMPT.format(
        keys=", ".join(CONTRACT_KEYS),                # "goal, constraints, files_to_change, ..."
        tests=", ".join(sorted(test_names(project))),  # real names, found by code
    )
    # MODEL WORK: the one line in this file that calls the model.
    response = call_model(client, [{"role": "user", "content": context}], system=system, max_tokens=2000)
    # CODE WORK: parse the reply. None means "not a JSON object".
    return parse_contract(reply_text(response)), response


if __name__ == "__main__":
    client = make_client()        # needs the class key
    project = fresh_workspace()   # a new contract means a new run: start clean

    banner("The bug report (ISSUE.md)")
    print((project / "ISSUE.md").read_text())

    banner("MODEL WORK: the model writes a contract")
    contract, response = write_contract(client, project)
    if contract is None:
        # The reply was not JSON. Show it, and stop: we never guess.
        print(reply_text(response))
        print("\nCHECK: FAIL - the reply is not one JSON object.")
        raise SystemExit(1)
    # indent=2 prints the JSON on several lines so the class can read it.
    print(json.dumps(contract, indent=2))

    banner("CODE WORK: is the contract usable?")
    problems = validate_contract(contract, project)
    for problem in problems:
        print("  -", problem)
    if problems:
        print("CHECK: FAIL - fix the prompt or write the contract by hand.")
    else:
        print("CHECK: PASS - every key is there, every file exists, test_first is a real test.")
        # Save it where the harness can read it but the agent's tools cannot reach.
        (WORKSPACE / "contract.json").write_text(json.dumps(contract, indent=2) + "\n")
        print(f"Saved to {WORKSPACE.name}/contract.json (outside the agent's project folder).")

    print_usage([response])
