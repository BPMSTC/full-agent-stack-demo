"""Step 1: PROMPT. The same task, worded two ways.

The task: read a bug report and write a short triage note that a program
can file automatically. A triage note is a quick sort of a new bug: which
part of the code it is in, how bad it is, and a one-line summary.

We send the SAME bug report twice:

  vague prompt  - "Look at this issue and tell me about it."
  clear prompt  - a role, an exact output format, limits, and what to do
                  when the model is not sure

Then CODE checks each reply. check_triage() is deterministic: it parses the
reply as JSON and checks every field against fixed rules. The model wrote the
note (judgment over messy text); code decides whether the note is usable
(a rule with one right answer).

Run:  python step1_prompt.py
      python step1_prompt.py my_issue.md   (use your own bug report instead)
"""

import json  # parses JSON text into Python dicts, and fails loudly if the text is not JSON
import sys   # reads the optional file name from the command line (sys.argv)
from pathlib import Path  # turns that file name into a path we can read

# Shared helpers from common.py. Each one is explained where it is defined.
from common import (
    SAMPLE_PROJECT,  # path to the sample project (we only read ISSUE.md from it)
    banner,          # prints a section heading
    call_model,      # sends ONE request to the model
    make_client,     # builds the Anthropic client from the key in .env
    print_usage,     # prints token totals at the end
    reply_text,      # pulls the plain text out of a model reply
)

# --- PROMPT A: vague --------------------------------------------------------
# This is how most people first talk to a model. It is not wrong, it is just
# open: the model has to guess what we want back, and how long, and in what shape.
VAGUE_PROMPT = "Look at this issue and tell me about it."

# --- PROMPT B: clear --------------------------------------------------------
# Same task, but now the words say: who you are, exactly what to send back,
# the allowed values, a length limit, and what to do when you can't tell.
# The last rule matters most: it gives the model an honest way out instead of
# inventing an answer.
CLEAR_PROMPT = """You are triaging bug reports for a small online shop.
The shop's code has three modules: cart, shipping, inventory.

Reply with ONE JSON object and nothing else. No code fences, no extra text.
It must have exactly these keys:
  "component": one of "cart", "shipping", "inventory", "unknown"
  "severity":  one of "low", "medium", "high"
               (high = customers are charged the wrong amount)
  "summary":   one sentence, 20 words or fewer, plain language

If you cannot tell which module the bug is in, use "unknown". Do not guess."""

# The fixed rules check_triage() enforces. Sets, because we only ask "is it in here?".
COMPONENTS = {"cart", "shipping", "inventory", "unknown"}
SEVERITIES = {"low", "medium", "high"}


def check_triage(text):
    """CODE WORK: decide if a reply is a usable triage note. Returns a list of problems.

    An empty list means the note passed. This function never calls the model,
    so the same reply always gets the same verdict.
    """
    problems = []  # every rule the reply breaks goes in here
    cleaned = text.strip()  # ignore blank lines around the reply

    # Be forgiving about one thing: a model sometimes wraps JSON in ``` fences.
    # Removing them is plain string handling, so code can do it safely.
    if cleaned.startswith("```"):
        # Drop the first line (``` or ```json) and the closing fence.
        cleaned = cleaned.split("\n", 1)[-1].rsplit("```", 1)[0].strip()

    # Rule 1: the reply must be JSON. json.loads raises an error if it is not.
    try:
        note = json.loads(cleaned)
    except json.JSONDecodeError:
        return ["not JSON, so a program cannot read it"]  # no point checking the rest

    # Rule 2: it must be one object (a dict), not a list or a bare string.
    if not isinstance(note, dict):
        return ["JSON, but not a single object"]

    # Rule 3: exactly the three keys we asked for, no more and no fewer.
    if set(note) != {"component", "severity", "summary"}:
        problems.append(f"wrong keys: {sorted(note)}")

    # Rule 4: component must be one of the allowed values.
    if note.get("component") not in COMPONENTS:
        problems.append(f"component {note.get('component')!r} is not allowed")

    # Rule 5: severity must be one of the allowed values.
    if note.get("severity") not in SEVERITIES:
        problems.append(f"severity {note.get('severity')!r} is not allowed")

    # Rule 6: the summary must be text of 20 words or fewer.
    summary = note.get("summary")
    if not isinstance(summary, str) or len(summary.split()) > 20:
        problems.append("summary missing or longer than 20 words")

    return problems


def triage(client, prompt, issue):
    """MODEL WORK: send one prompt plus the bug report, return the reply."""
    # The prompt goes in the system field (standing instructions); the bug report
    # is the user message. One call, no tools, no loop: this step is only about words.
    return call_model(client, [{"role": "user", "content": issue}], system=prompt, max_tokens=2000)


# This block runs only when you start the file directly, not when the offline
# tests import check_triage() and triage().
if __name__ == "__main__":
    client = make_client()                              # build the client (needs the key)
    # Use the file named on the command line if there is one; otherwise the demo's ISSUE.md.
    # sys.argv[0] is the script name, so sys.argv[1] is the first argument after it.
    issue_path = Path(sys.argv[1]) if len(sys.argv) > 1 else SAMPLE_PROJECT / "ISSUE.md"
    issue = issue_path.read_text()                      # the bug report, as one string
    responses = []                                      # kept so we can count tokens at the end

    # Run the two prompts one after the other on the same bug report.
    for label, prompt in [("A: vague prompt", VAGUE_PROMPT), ("B: clear prompt", CLEAR_PROMPT)]:
        banner(f"Prompt {label}")
        print(f"PROMPT: {prompt.splitlines()[0]}" + (" ..." if "\n" in prompt else ""))

        response = triage(client, prompt, issue)  # MODEL WORK
        responses.append(response)
        text = reply_text(response)
        print("\nThe model's reply:\n" + text)

        # CHECK: code decides if the reply is usable, not the model.
        problems = check_triage(text)
        if problems:
            print("\nCHECK: FAIL - " + "; ".join(problems))
        else:
            print("\nCHECK: PASS - a program can file this note automatically")

    print_usage(responses)
