"""Step 2 (harness job 3, TOOLS): give the model tools with short, clear output.

A tool is a function the model can ask the harness to run. The model only
sees the text the tool sends back. Page: Table 3.1, Figure 3.8, Interactive 3.2. A test tool that dumps every
line pytest can print makes the model read (and pay for) pages of noise to
find one useful line. A good tool sends one summary line, then only the
failures, one line each.

This step runs the SAME tests two ways and compares what the model would
have to read:

  raw_test_output()   every test, full tracebacks, every local variable
  summarize_tests()   "PASS 19  FAIL 2", then one line per failure

All of it is CODE WORK. The tests run the same way both times; only the
shape of the report changes. With the class key set, token counts are exact
and free (the counting endpoint does not generate anything). Without a key,
the script still runs and shows an estimate.

Run:  python step2_tool_output.py
"""

import os  # check whether a key is set, so the script can run without one

from common import banner, count_tokens, fresh_workspace, make_client
from harness import raw_test_output, summarize_tests


def measure(client, text):
    """Return (tokens, label): exact tokens with a key, a rough estimate without."""
    if client is None:
        # About 4 characters per token is a common rule of thumb for English
        # and code. It is only an estimate, so we label it as one.
        return len(text) // 4, "estimated"
    # count_tokens() asks the API how many tokens this text WOULD be. Free.
    return count_tokens(client, [{"role": "user", "content": text}]), "exact"


if __name__ == "__main__":
    # Only build a client if a key is set; this step works either way.
    client = make_client() if os.environ.get("ANTHROPIC_API_KEY") else None
    project = fresh_workspace()  # a clean copy, with the coupon bug still in it

    banner("Tool A: the raw output (first 25 lines of it)")
    _, raw = raw_test_output(project)
    # Show only the top, or it scrolls off the projector. The point is the size.
    print("\n".join(raw.splitlines()[:25]))
    print(f"... ({len(raw.splitlines())} lines in all)")

    banner("Tool B: the summary")
    _, summary, counts = summarize_tests(project)
    print(summary)

    banner("What the model would have to read")
    raw_tokens, label = measure(client, raw)
    summary_tokens, _ = measure(client, summary)
    # :>8, right-aligns the number in 8 spaces and adds thousands separators.
    print(f"Tool A (raw):     {len(raw.splitlines()):>4} lines  {raw_tokens:>8,} tokens ({label})")
    print(f"Tool B (summary): {len(summary.splitlines()):>4} lines  {summary_tokens:>8,} tokens ({label})")
    # max(..., 1) avoids dividing by zero if the summary were ever empty.
    print(f"Tool A is about {raw_tokens // max(summary_tokens, 1)} times bigger, "
          f"and says nothing Tool B does not.")
    print("\nThe agent calls run_tests on many turns of its loop, and every result")
    print("stays in the history. Tool A's cost is paid again on every later call.")
