"""Step 4: CONTEXT. Keep the stable part identical, and pay less for it.

Prompt caching: when the start of a request is exactly the same as a request
sent a few minutes ago, the API can reuse its work on that start instead of
reading it again. You mark where the stable part ends with "cache_control".

  call 1: the stable part is WRITTEN to the cache (costs a little extra)
  call 2: same stable part, new question: the stable part is READ from the
          cache (costs a small fraction of the normal price)

This is the "cache" lever: put what never changes (rules, the project files)
first and keep it byte-for-byte identical; put what changes (the question)
last.

MODEL WORK vs CODE WORK
  The model answers two short questions (model work). The cost math at the
  end is plain arithmetic on the exact numbers the API sends back (code work).

Run:  python step4_cache.py
"""

from common import MODEL, banner, call_model, make_client, reply_text  # see common.py
import packages  # read() and ALL_FILES

# Prices in dollars per million tokens, from Anthropic's prompt caching docs,
# checked Dec 7, 2026. Prices change: check the docs before you rely on them.
# Columns: normal input, 5-minute cache write, cache read, output.
PRICES = {
    "claude-opus-5-5": (4.00, 5.00, 0.20, 20.00),
    "claude-sonnet-5-5": (2.00, 2.50, 0.10, 10.00),
    "claude-haiku-5-5": (0.10, 0.125, 0.01, 0.50),
}

# Two different questions about the same project. Only this part changes.
QUESTIONS = [
    "In two sentences: what should apply_discount return, and what does it return now?",
    "In two sentences: which tests fail, and which line of cart.py causes it?",
]


def stable_blocks():
    """Build the system prompt as text blocks, with a cache marker on the last one.

    The stable part must be identical on every call, and long enough to cache
    (the current models need at least 512 tokens). We put the rules and the
    project's source files here, because they do not change during a session.
    """
    sources = "\n\n".join(
        f"--- {name} ---\n{packages.read(name)}"
        for name in ["cart.py", "test_cart.py", "shipping.py", "inventory.py", "README.md"]
    )
    return [
        {"type": "text", "text": packages.read("PROJECT_RULES.md")},
        # cache_control on this block means "cache everything up to and including here".
        # "ephemeral" is the standard cache, which lasts about 5 minutes after last use.
        {"type": "text", "text": f"Project files:\n\n{sources}", "cache_control": {"type": "ephemeral"}},
    ]


def cost(usage):
    """CODE WORK: dollars for one call, from the exact token counts in `usage`."""
    # Fall back to Opus prices if the model is not in the table, and say so in the output.
    p_in, p_write, p_read, p_out = PRICES.get(MODEL, PRICES["claude-opus-5-5"])
    # getattr(..., 0) treats a missing count as zero, so the math never crashes.
    written = getattr(usage, "cache_creation_input_tokens", 0) or 0
    read = getattr(usage, "cache_read_input_tokens", 0) or 0
    return (usage.input_tokens * p_in + written * p_write + read * p_read + usage.output_tokens * p_out) / 1e6


if __name__ == "__main__":
    client = make_client()
    system = stable_blocks()  # built once, so both calls send exactly the same bytes
    if MODEL not in PRICES:
        print(f"(No price row for {MODEL}; using Opus 5.5 prices for the math.)")

    for i, question in enumerate(QUESTIONS, start=1):
        banner(f"Call {i}: {question}")
        # MODEL WORK: answer the question using the cached project files.
        response = call_model(client, [{"role": "user", "content": question}], system=system, max_tokens=2000)  # room for thinking plus a short answer
        print(reply_text(response))
        u = response.usage
        # These three numbers together are everything this call read.
        print(f"\n  written to cache:  {getattr(u, 'cache_creation_input_tokens', 0) or 0:>6,} tokens")
        print(f"  read from cache:   {getattr(u, 'cache_read_input_tokens', 0) or 0:>6,} tokens")
        print(f"  normal input:      {u.input_tokens:>6,} tokens")
        print(f"  cost of this call: ${cost(u):.5f}")

    print("\nCall 2 read the project files from the cache, so it paid a small")
    print("fraction for them. Change one character in the stable part and the")
    print("cache misses: stable things first, changing things last.")
