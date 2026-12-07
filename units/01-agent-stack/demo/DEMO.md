# Unit 1 live demo: the model is not the agent

**Time:** about 30 minutes. **Cost:** about 10 to 25 cents per full run (all three steps) on the default model.

You run three short scripts. All three use the **same model**. Step 2 gives the
model a bug report by itself. Step 3 puts the same model inside a tiny agent:
a prompt, tools, a loop and a check. The class sees the result change while the
model stays the same.

| Script | What the class sees |
|---|---|
| `step1_tokens.py` | Token counts for a few strings, then a reply that streams in a few tokens at a time |
| `step2_model_only.py` | The model "fixes" the bug in words only. Tests fail before and after. A second call has no memory of the first |
| `step3_tiny_agent.py` | The same model reads the file, edits it, runs the tests and stops. Then the script runs the tests itself for the verdict |

## Before class: set up (once)

1. Install Python 3.10 or newer.
2. Clone the repo:
   `git clone https://github.com/BPMSTC/full-agent-stack-demo.git`
3. Go to the demo folder:
   `cd full-agent-stack-demo/units/01-agent-stack/demo`
4. Make a virtual environment:
   `python -m venv .venv`
5. Turn on the virtual environment.
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`
   - macOS or Linux: `source .venv/bin/activate`
6. Install the packages:
   `pip install -r requirements.txt`
7. Copy `.env.example` (in the repo root) to a new file named `.env` in the repo root.
8. Open `.env`. Replace `sk-ant-your-class-key-here` with the class key.
9. Run the offline checks. They use no key and cost nothing:
   `python -m pytest tests`
10. Make sure the result says `6 passed`.

> **Key safety.** `.env` is in `.gitignore`. Do not paste the key into any
> file that Git tracks, a slide, or the chat.

## In class: run the demo

### Step 1: tokens (about 5 minutes)

1. Run `python step1_tokens.py`.
2. Point at the token counts in Part 1. Ask the class why the long word and the
   emoji cost more tokens than "Hello!".
3. Point at the `|` marks in Part 2. Each mark is the end of one chunk of text
   that arrived from the model.
4. Say: "The model writes one token at a time, each time picking a likely next
   token. That is the whole engine."

### Step 2: the model alone (about 7 minutes)

1. Open `sample_project/ISSUE.md` on the projector. Read the bug report aloud.
2. Open `sample_project/cart.py`. Do **not** point out the bug yet.
3. Run `python step2_model_only.py`.
4. Point at the "Before" and "After" test lines. Both say `2 failed`.
5. Point at the model's answer. It guesses at code it never saw.
6. Point at the second call. The model does not know what you asked a moment ago.
7. Ask the class: "Who would have to do the rest of the work here?" (Answer: you.
   You read the answer, paste the code, run the tests and report back. **You** are
   the loop.)

### Step 3: the same model inside an agent (about 10 minutes)

1. Open `step3_tiny_agent.py`. Scroll slowly past the labels `PROMPT`, `HARNESS`,
   `LOOP` and `CHECK`. Do not explain the code line by line. Later units do that.
2. Run `python step3_tiny_agent.py`.
3. Read the `[turn N]` lines aloud as they appear. The model asks for a tool, the
   script runs it, and the result goes back to the model.
4. Point at the `VERDICT` line. The script ran the tests itself. It did not take the
   model's word.
5. Open `common.py` and show `run_tests`. Say: "This is plain, deterministic code.
   The model can only ask for it. Same files in, same answer out, every time."
6. Ask the class: "Which jobs in step 3 did the model do, and which did code do?"
   (Answer: the model decided where the bug was, wrote the fix and chose the next
   tool. Code ran every tool, enforced the walls, counted turns and gave the verdict.)
7. Open `workspace/cart.py` and show the fix. The original in `sample_project/` is
   still broken, so you can run the demo again.
8. Say: "The model did not get smarter between step 2 and step 3. Its
   surroundings did. That is what this course is about."

### Step 4: wrap up (about 3 minutes)

1. Show the five-layer diagram on the lesson page.
2. Ask the class which layer was missing from step 3. (Answer: the graph. The
   agent has only one step. Unit 5 adds it.)

## If something goes wrong

| What you see | What to do |
|---|---|
| `No ANTHROPIC_API_KEY found.` | Do steps 7 and 8 of the setup again. Check that `.env` is in the repo root, not in the demo folder |
| `authentication_error` | The key is wrong or was revoked. Get a new key from the Console |
| An error that says the spend limit was reached | The class workspace hit its cap. Raise the limit in the Console, or wait for the next month |
| Step 3 says `NOT FIXED` | This can happen. Use it: "the model said done, and the check said no." That is the point of the check |
| Step 3 says `Stopped after 10 turns` | The stop rule worked. Run it again, or raise `MAX_TURNS` |

## Reset

The agent only edits `workspace/`, which is a fresh copy made at the start of
each run of step 3. To clean up, delete the `workspace` folder. Git ignores it.
