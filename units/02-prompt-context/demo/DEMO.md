# Unit 2 live demo: prompt and context

**Time:** about 30 minutes. **Cost:** about 20 to 40 cents for all four steps on the default model (estimate; step 2 is free).

The class sees the two innermost layers change while the model stays the same.
Step 1 changes only the **words**. Steps 2 to 4 change only the **package** the
model reads: what is in it, in what order, how big it is, and which part stays
the same so it can be cached.

| Script | What the class sees |
|---|---|
| `step1_prompt.py` | The same bug report triaged with a vague prompt and a clear prompt. Code checks each reply. The vague reply fails the check; the clear one passes |
| `step2_context_receipt.py` | A token "receipt" for three context packages, part by part, plus what 3 tools and 30 tools cost. Free: nothing is sent to the model |
| `step3_three_packages.py` | The same request with three packages: message only, everything, curated. Code applies each reply and runs the tests for the verdict |
| `step4_cache.py` | Two questions with the same stable prefix. The second call reads the prefix from the cache and costs less |

## Before class: set up (once)

1. Install Python 3.10 or newer.
2. Clone the repo:
   `git clone https://github.com/BPMSTC/full-agent-stack-demo.git`
3. Go to the demo folder:
   `cd full-agent-stack-demo/units/02-prompt-context/demo`
4. Make a virtual environment:
   `python -m venv .venv`
5. Turn on the virtual environment.
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`
   - macOS or Linux: `source .venv/bin/activate`
6. Install the packages:
   `pip install -r requirements.txt`
7. Make sure the file `.env` is in the repo root and has the class key. (Unit 1, setup steps 7 and 8.)
8. Run the offline checks. They use no key and cost nothing:
   `python -m pytest tests`
9. Make sure the result says `18 passed`.

> **Key safety.** `.env` is in `.gitignore`. Do not paste the key into any
> file that Git tracks, a slide, or the chat.

## In class: run the demo

### Step 1: the words (about 7 minutes)

1. Open `sample_project/ISSUE.md` on the projector. It is the same bug as Unit 1.
2. Open `step1_prompt.py`. Show `VAGUE_PROMPT` and `CLEAR_PROMPT` side by side.
3. Ask the class: "What does the clear prompt say that the vague one does not?"
   (Answer: a role, the exact output format, the allowed values, a length limit,
   and what to do when it is not sure.)
4. Run `python step1_prompt.py`.
5. Point at `CHECK: FAIL` under prompt A. The reply may be good writing, but a
   program cannot file it.
6. Point at `CHECK: PASS` under prompt B.
7. Show `check_triage()`. Say: "The model wrote the note. Code decides if the
   note is usable. The check has one right answer, so it is code."

### Step 2: the receipt (about 6 minutes)

1. Open `packages.py`. Scroll past `message_only()`, `everything()` and `curated()`.
   Read the docstring of each one aloud. Do not read the code line by line.
2. Run `python step2_context_receipt.py`.
3. Point at part 1. Package B is many times bigger than package C.
4. Point at the `WARNING` line. "Everything just in case" swept in a password
   file. Code found it and redacted it before anything was sent.
5. Point at part 2. Ask: "Which line of package C is the most expensive? Is it worth it?"
6. Point at part 3. Say: "Tools are context too. You pay for the 27 tools you
   don't need on every call of the loop."
7. Say: "This whole step cost nothing. Measure before you pay."

### Step 3: three packages (about 10 minutes)

1. Ask the class to predict a verdict for each package before you run it.
2. Run `python step3_three_packages.py`.
3. Package A: the model never saw `cart.py`, so it invented one. Point at the verdict.
4. Package B: point at the token count. It may pass, but it read thousands of
   tokens of log it did not need, and the rules were buried in the middle.
5. Package C: point at the token count and the verdict. Say: "The request is
   the same boring sentence in all three. The quality came from the package."
6. Point at the summary table. Tokens are exact; verdicts come from the tests.
7. Ask the class: "Who chose what went into package C, the model or code?"
   (Answer: code. Building the package is deterministic: choose files, order
   them, count tokens, scan for secrets.)

### Step 4: the cache (about 5 minutes)

1. Run `python step4_cache.py`.
2. Point at `written to cache` on call 1 and `read from cache` on call 2.
3. Point at the two costs. Call 2 paid a small fraction for the same project files.
4. Say: "Stable things first, changing things last. Change one character in the
   stable part and the cache misses."

### Wrap up (about 2 minutes)

1. Show the sorting table (Always, On demand, Compacted, Isolated, Never) on the lesson page.
2. Say: "Next week the agent gets tools and fetches files itself, by path. That is the harness."

## If something goes wrong

| What you see | What to do |
|---|---|
| `No ANTHROPIC_API_KEY found.` | Check that `.env` is in the repo root, not in the demo folder |
| `authentication_error` | The key is wrong or was revoked. Get a new key from the Console |
| An error that says the spend limit was reached | The class workspace hit its cap. Raise the limit in the Console, or wait for the next month |
| Step 1: prompt A passes the check | This can happen: the model sometimes guesses JSON. Run it again, or say: "It got lucky. Would you ship code that works by luck?" |
| Step 3: package A says `FIXED` | Rare, but possible. Say: "It guessed the code right without seeing it. Run it again and see if it guesses right twice." |
| Step 3: package C says `NOT FIXED` | Use it: the check caught it. Look at `workspace/cart.py` with the class |
| Step 4: `read from cache` is 0 on call 2 | More than 5 minutes passed between calls, or the model's minimum cache size changed. Run it again right away |

## Reset

Step 3 edits only `workspace/`, a fresh copy made for each package. To clean
up, delete the `workspace` folder. Git ignores it.
