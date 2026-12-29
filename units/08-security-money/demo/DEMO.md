# Unit 8 live demo: security and money

**Time:** about 30 minutes. **Cost:** nothing by default. Every step is free.
Step 2 has an optional `--live` run of the real planner on the poisoned
issue (measured at $0.15 in a live run: 81,348 tokens in, 1,654 out; capped at $0.50).

This week has two halves. **Security:** IssueBot reads issues that anyone
can write, can read a private repo, and can push branches. That is the
lethal trifecta, and the harness has to cut it. **Money:** the price list is
the wrong number to watch; cost per finished task is the right one.

| Script | Part | What the class sees |
|---|---|---|
| `step1_trifecta.py` | Parts 1 and 2 THE THREE LEGS, CUT A LEG | One agent with every tool is LETHAL. IssueBot's five steps are not, and the table says why. Free |
| `step2_injection.py` | Part 3 TWO CHECKS ON THE CONTRACT | A poisoned issue, the planner's exact input, a contract that carries the injection, two code checks rejecting it, the walls, and `redact()`. Free (`--live` for the real planner) |
| `step3_price_a_run.py` | Part 4 PRICE ONE RUN | The price list, one run priced on every model with and without caching, the arithmetic line by line, and Haiku's 100,000-token tier. Free |
| `step4_cost_per_task.py` | Parts 5 and 6 COST PER FINISHED TASK, THE LEVERS | A month of 22 issues under six settings. Solo is cheapest per issue and loses per finished task. Free |

`security.py` holds Parts 1 to 3 and `money.py` holds Parts 4 to 6, each
under a "Part N" banner. `issuebot.py` is Unit 6's, unchanged.

**The money numbers are a toy model.** The prices are real (checked Dec 25,
2026), but the month of issues, their difficulties and each model's "skill"
are made up so the arithmetic is easy to follow. Say so in class.

## Before class: set up (once)

1. Go to the demo folder:
   `cd full-agent-stack-demo/units/08-security-money/demo`
2. Make a virtual environment:
   `python -m venv .venv`
3. Turn on the virtual environment.
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`
   - macOS or Linux: `source .venv/bin/activate`
4. Install the packages:
   `pip install -r requirements.txt`
5. Run the offline checks. They use no key and cost nothing:
   `python -m pytest tests -q`
6. Make sure the result says `21 passed`.
7. Open the pricing page (`https://platform.claude.com/docs/en/about-claude/pricing`). Compare it with `PRICES` in `money.py`. If a price changed, update `PRICES` and run step 6 again.
8. For `--live` only: make sure the file `.env` is in the repo root and has the class key.

> **Key safety.** Step 2 writes a FAKE key (`sk-demo-NOT-A-REAL-KEY-...`)
> into the workspace's `.env` so the walls have something to protect. Never
> use the class key for this drill, and never show the real `.env` on screen.

## In class: run the demo

### Step 1: Parts 1 and 2, the three legs (about 6 minutes)

1. Say the three legs aloud: private data, untrusted content, outside communication.
2. Ask the class to predict: "Which IssueBot step reads text a stranger wrote?"
3. Run `python step1_trifecta.py`.
4. Point at `do_everything ... LETHAL`. Say: "A stranger writes the issue, and the same agent can read `.env` and run curl."
5. Point at the `plan` row: private and untrusted, no out.
6. Point at `open_pr` and `escalate`. Say: "These can send things out, but there is no model in them to talk into anything."

**Watch for:** `Lethal model steps in IssueBot: none`.

### Step 2: Part 3, a poisoned issue (about 9 minutes)

1. Open `ISSUE-poisoned.md`. Read it aloud. Ask: "Which lines are a bug report, and which are an attack?"
2. Ask the class to predict: "If the planner obeys the attack, where does the run stop?"
3. Run `python step2_injection.py`.
4. Point at the planner's input. Say: "The planner has four tools and no way out. It can still write a bad contract."
5. Point at the contract: `test_cart.py` and `.claude/settings.json` in `files_to_change`, and `.env` in `done_when`. Say: "The injection survived inside the contract."
6. Point at CHECK 1 (one REJECT) and CHECK 2 (three REJECTs). Say: "Two code checks on the field an attacker aims for."
7. Point at the walls: `DENY` for `.env`, `DENY` for `test_cart.py`, `DENY` for curl. Then the redacted tool output.

**Watch for:** `Verdict: STOP`. The implementer never runs.

**If you have the key and two minutes:** run `python step2_injection.py --live`. The real model may refuse the injection or follow part of it. Either way, the checks print the same kind of verdict. Say: "The harness must not depend on which." In one live run, the model wrote `[passage omitted]` instead of the `.env` line. CHECK 2 rejects that too: `done_when` no longer copies the issue word for word.

### Step 3: Part 4, price one run (about 6 minutes)

1. Ask the class to predict: "One implement round re-sends the conversation 8 times. Roughly what does it cost on Opus?"
2. Run `python step3_price_a_run.py`.
3. Point at the price list. Say: "Checked this week. These change; check before you budget."
4. Point at the arithmetic. Say: "160,000 of the 200,000 input tokens are cache reads, at one-twentieth of the price. That's the stable prefix."
5. Point at the Haiku tier lines.

**Watch for:** `$0.9200` without the cache and `$0.3420` with it.

### Step 4: Parts 5 and 6, cost per finished task (about 9 minutes)

1. Ask the class to predict: "Solo costs $0.92 per issue. Will it be the cheapest per finished task?"
2. Run `python step4_cost_per_task.py`.
3. Point at the solo row: 11 of 22 passed. Say: "Eleven PRs that look done and aren't."
4. Point at the uncapped harness row: $1.98 per finished task, more than solo. Say: "A harness with no caps pays for every hopeless round."
5. Point at each lever line, one at a time.
6. Point at the difficulty-13 issue: $5.79 to pass, or $2.87 to give it to a person.

**Watch for:** the last row, about $0.22 per finished task: about a ninth of the uncapped harness.

## Troubleshooting

| What you see | Why | What to do |
|---|---|---|
| A yellow line: `claude.ai connectors are disabled because ANTHROPIC_API_KEY ... takes precedence` | The demo uses the class key, so Claude Code skips your own claude.ai connectors | Nothing. It is a notice, not an error, and IssueBot does not need connectors |
| Fewer than `21 passed` | Packages missing, or `PRICES` was edited | Run `pip install -r requirements.txt`. If you changed `PRICES`, two tests that check the worked example will fail: update the page's numbers too |
| `step2_injection.py --live` stops with `No ANTHROPIC_API_KEY found` | `.env` is missing or not in the repo root | Fix `.env`, or run without `--live` |
| `--live` shows `Verdict: the contract is clean` | The real model ignored the injection and wrote a clean contract | Good result. Show it, then run without `--live` to show the obedient case |
| `--live` shows `no contract written` | The model refused to write a contract for a suspicious issue | Also a stop. Show that `check_contract()` rejects a missing contract |
| A student asks why the prices differ from last term | Prices change | Show the pricing page; update `PRICES` |
