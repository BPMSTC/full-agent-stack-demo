"""Step 1: tokens, and how a model writes text.

Two things to see:
  1. The model does not read letters or words. It reads TOKENS, and every
     token costs money and takes room in the context window.
  2. The model writes its answer a few tokens at a time. Streaming lets us
     watch that happen.

Run:  python step1_tokens.py
"""

# Pull in the shared helpers from common.py (in this same folder).
# MODEL is the model name, banner() prints a heading, make_client() builds the client.
from common import MODEL, banner, make_client

# Create the Anthropic client. This stops with a clear message if the key is missing.
client = make_client()

# --- Part 1: count tokens ---------------------------------------------------
banner(f"Part 1: How many tokens? (model: {MODEL})")

# A few strings that tokenize in interesting ways: a short word, a normal
# sentence, a line of code, one very long word, and emoji.
# (Students add their own strings to this list in the assignment.)
samples = [
    "Hello!",
    "The quick brown fox jumps over the lazy dog.",
    "def apply_discount(total, percent_off): return total * percent_off / 100",
    "antidisestablishmentarianism",
    "Supercalifragilisticexpialidocious 🎉🎉🎉",
]

# Ask the API to count the tokens in each string, one at a time.
for text in samples:
    # count_tokens asks the API how many input tokens this message would use.
    # It does not run the model, so it is free, and the answer is exact
    # (counting is deterministic: the same text always gives the same count).
    count = client.messages.count_tokens(
        model=MODEL,                                  # token counts differ between model families
        messages=[{"role": "user", "content": text}], # the same shape as a real request
    ).input_tokens                                    # the number we want from the result
    # {count:>4} right-aligns the number in 4 spaces; {text!r} shows the string with quotes.
    print(f"{count:>4} tokens  <-  {text!r}")

# Explain why even a tiny message is more than one token.
print(
    "\nNote: each count includes a few tokens of message overhead,"
    "\nso even 'Hello!' is more than one token."
)

# --- Part 2: watch the text arrive -----------------------------------------
banner("Part 2: The model writes a few tokens at a time")

# A short question, so the answer fits on the projector.
prompt = "In two sentences, explain what a unit test is to a new programmer."
print(f"Prompt: {prompt}\n")

# stream() gives us the reply in small pieces as the model produces them,
# instead of waiting for the whole answer. The "with" block closes the
# connection cleanly when we are done, even if something goes wrong.
with client.messages.stream(
    model=MODEL,
    max_tokens=1000,                                  # plenty of room for two sentences
    messages=[{"role": "user", "content": prompt}],
) as stream:
    # text_stream yields each new piece of text the moment it arrives.
    for piece in stream.text_stream:
        # end="|" prints a bar instead of a new line after each piece, so the class can
        # see where each chunk ended. flush=True shows it right away instead of buffering.
        print(piece, end="|", flush=True)
    # After the stream ends, collect the complete message (including token usage).
    final = stream.get_final_message()

# usage.output_tokens is the exact number of tokens the model wrote.
print(f"\n\nThe reply used {final.usage.output_tokens} output tokens.")
print("Each | above is one chunk that arrived over the network.")
