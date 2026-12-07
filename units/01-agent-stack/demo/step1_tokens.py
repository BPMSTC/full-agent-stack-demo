"""Step 1: tokens, and how a model writes text.

Two things to see:
  1. The model does not read letters or words. It reads TOKENS, and every
     token costs money and takes room in the context window.
  2. The model writes its answer a few tokens at a time. Streaming lets us
     watch that happen.

Run:  python step1_tokens.py
"""

from common import MODEL, banner, make_client

client = make_client()

# --- Part 1: count tokens ---------------------------------------------------
banner(f"Part 1: How many tokens? (model: {MODEL})")

samples = [
    "Hello!",
    "The quick brown fox jumps over the lazy dog.",
    "def apply_discount(total, percent_off): return total * percent_off / 100",
    "antidisestablishmentarianism",
    "Supercalifragilisticexpialidocious 🎉🎉🎉",
]

for text in samples:
    # count_tokens asks the API how many input tokens this message would use.
    # It does not run the model, so it is free.
    count = client.messages.count_tokens(
        model=MODEL,
        messages=[{"role": "user", "content": text}],
    ).input_tokens
    print(f"{count:>4} tokens  <-  {text!r}")

print(
    "\nNote: each count includes a few tokens of message overhead,"
    "\nso even 'Hello!' is more than one token."
)

# --- Part 2: watch the text arrive -----------------------------------------
banner("Part 2: The model writes a few tokens at a time")

prompt = "In two sentences, explain what a unit test is to a new programmer."
print(f"Prompt: {prompt}\n")

# stream() gives us the reply in small pieces as the model produces them.
with client.messages.stream(
    model=MODEL,
    max_tokens=1000,
    messages=[{"role": "user", "content": prompt}],
) as stream:
    for piece in stream.text_stream:
        print(piece, end="|", flush=True)  # the | marks where each piece ended
    final = stream.get_final_message()

print(f"\n\nThe reply used {final.usage.output_tokens} output tokens.")
print("Each | above is one chunk that arrived over the network.")
