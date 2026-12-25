"""Money for IssueBot: price a run, then price a FINISHED task (Unit 8, Parts 4 to 6).

The rate card tells you what a million tokens cost. It does not tell you
what a fixed issue costs. That number is

    cost per finished task = total spend across all attempts / tasks that actually passed

and every choice in the harness moves it: the graph's shape, which model
runs which step, the stop rules, and whether the prompt prefix is cached.

    Part 4  PRICE ONE RUN            tokens x the price list, with caching and Haiku's tier
    Part 5  COST PER FINISHED TASK   a month of issues, every attempt paid for, only passes counted
    Part 6  THE MONEY LEVERS         the same month under six harness settings, side by side

The month of issues and the "skill" numbers are a TOY MODEL, made up for
class so the arithmetic is easy to follow. The prices are real (checked
on Dec 25, 2026). Everything here is CODE WORK: arithmetic has one right
answer, so the model never does it.
"""

# --- Imports ----------------------------------------------------------------
from dataclasses import dataclass, replace   # a harness setting, and copies of it

# ============================================================================
# Part 4: PRICE ONE RUN                                      Page: Fig. 8.6
# One Agent SDK run sends many requests (one per turn). Each request is
# billed for its fresh input, its cache writes, its cache reads and its
# output, at the model's prices per million tokens.
# ============================================================================

# Anthropic list prices, US dollars per million tokens, checked Dec 25, 2026
# (platform.claude.com/docs/en/about-claude/pricing). They change: check before you budget.
#            input, output, cache write (5 min), cache read
PRICES = {
    "claude-fable-5-2":  (8.00, 40.00, 10.00, 0.20),
    "claude-opus-5-6":   (4.00, 20.00, 5.00, 0.20),
    "claude-opus-5-5":   (4.00, 20.00, 5.00, 0.20),
    "claude-sonnet-5-6": (2.00, 10.00, 2.50, 0.10),
    "claude-haiku-5-5":  (0.10, 0.50, 0.125, 0.01),
}
# Haiku 5.5 only: a request whose prompt is over 100,000 tokens is billed at these prices instead.
HAIKU_LONG = (0.50, 2.50, 0.625, 0.05)
HAIKU_LIMIT = 100_000


@dataclass
class RunShape:
    """The size of one Agent SDK run, in tokens, added up over all its turns."""
    turns: int       # requests sent (one per model turn)
    input: int       # input tokens over all turns (each turn re-sends the conversation so far)
    output: int      # output tokens over all turns


# Typical sizes for IssueBot's runs (from Unit 6's stand-in numbers, rounded). Toy model.
SHAPES = {
    "plan":      RunShape(turns=4, input=24_000, output=800),
    "implement": RunShape(turns=8, input=200_000, output=6_000),   # one implement round
    "review":    RunShape(turns=3, input=36_000, output=700),
    "fast":      RunShape(turns=4, input=60_000, output=2_000),    # fast path: a small issue, no plan
}

# With caching on, most of each turn's input is the same prefix as last turn
# (the system prompt, the map, the contract, the conversation so far), so it
# is read from the cache. These shares are a toy model, close to what long
# agent runs see.
CACHE_READ_SHARE = 0.80
CACHE_WRITE_SHARE = 0.15


def run_cost(model, shape, cache=False):
    """Return the dollars for one run of `shape` on `model`. CODE WORK.

    The input is split three ways when caching is on: cache reads (cheap),
    cache writes (a bit dearer than fresh input) and fresh input.
    """
    price = PRICES[model]
    # Haiku's tier is decided per request, so look at the average request size.
    if model == "claude-haiku-5-5" and shape.input / shape.turns > HAIKU_LIMIT:
        price = HAIKU_LONG
    p_in, p_out, p_write, p_read = price
    if cache:
        read = shape.input * CACHE_READ_SHARE
        write = shape.input * CACHE_WRITE_SHARE
        fresh = shape.input - read - write
    else:
        read, write, fresh = 0, 0, shape.input
    dollars = (fresh * p_in + write * p_write + read * p_read + shape.output * p_out) / 1_000_000
    return round(dollars, 4)


# ============================================================================
# Part 5: COST PER FINISHED TASK                             Page: Fig. 8.7
# Run a month of issues through one harness setting. Pay for every run,
# including rounds that failed and issues that were escalated. Count only
# the issues that really passed. Divide.
# ============================================================================

# How hard each model finds code fixes, on the same 1-10 scale as an issue's
# difficulty. TOY MODEL: made up for class, not a benchmark.
SKILL = {"claude-haiku-5-5": 4, "claude-sonnet-5-6": 7, "claude-opus-5-5": 8,
         "claude-opus-5-6": 8, "claude-fable-5-2": 9}

# A month of 22 issues: (difficulty 1-10, size). Most issues are small. TOY MODEL.
MONTH = [(1, "small"), (2, "small"), (1, "small"), (3, "small"), (2, "small"), (4, "small"),
         (1, "small"), (3, "small"), (2, "small"), (5, "small"), (3, "small"), (2, "small"),
         (6, "normal"), (7, "normal"), (5, "normal"), (8, "normal"), (6, "normal"),
         (9, "normal"), (7, "normal"), (10, "normal"),
         (13, "normal"), (18, "normal")]   # two very hard issues: many rounds, or a person


@dataclass
class Setting:
    """One way to run IssueBot. Each field is a choice you make in the harness."""
    name: str
    implement: str                 # model for implement rounds
    plan: str = ""                 # model for plan ("" = no plan step)
    review: str = ""               # model for review ("" = no review step)
    verify: bool = True            # does code run the tests after each round?
    max_fix: int = 4               # LOOP: round budget
    stall_after: int = 0           # LOOP: stall exit after this many rounds with no progress (0 = off)
    cache: bool = False            # stable prefix, so it caches
    fast_path: str = ""            # model for small issues on the fast path ("" = no fast path)
    fast_rounds: int = 2           # fast path round budget before the issue goes the full route


def rounds_needed(difficulty, model):
    """How many implement rounds this model needs to pass this issue, with test feedback. TOY MODEL.

    One round if the issue is at or below the model's skill; one more round
    for each point above it (the failure lines from verify help it climb).
    """
    return max(1, difficulty - SKILL[model] + 1)


def run_issue(difficulty, size, s):
    """Run one issue under setting `s`. Returns (dollars spent, passed?). CODE WORK."""
    spent = 0.0
    # Fast path: a small issue gets one cheap implement run with verify, no plan, no review.
    if s.fast_path and size == "small":
        need = rounds_needed(difficulty, s.fast_path)
        tried = min(need, s.fast_rounds)
        spent += tried * run_cost(s.fast_path, SHAPES["fast"], s.cache)
        if need <= s.fast_rounds:
            return spent, True
        # The fast path gave up: the issue goes the full route below, and we keep paying.
    if s.plan:
        spent += run_cost(s.plan, SHAPES["plan"], s.cache)
    if not s.verify:
        # No checks: one run, shipped as is. Without test feedback, the model
        # only gets issues well below its skill right (TOY MODEL: 4 points below).
        spent += run_cost(s.implement, SHAPES["implement"], s.cache)
        return spent, difficulty <= SKILL[s.implement] - 4
    need = rounds_needed(difficulty, s.implement)
    budget = s.max_fix
    if s.stall_after and need > s.max_fix:
        budget = min(budget, s.stall_after)   # no progress: the stall exit fires early
    tried = min(need, budget)
    spent += tried * run_cost(s.implement, SHAPES["implement"], s.cache)
    passed = need <= budget
    if passed and s.review:
        spent += run_cost(s.review, SHAPES["review"], s.cache)
    return spent, passed


def month_report(s, month=MONTH):
    """Run the whole month under setting `s`. Returns a dict of totals. CODE WORK."""
    spend, passed = 0.0, 0
    for difficulty, size in month:
        dollars, ok = run_issue(difficulty, size, s)
        spend += dollars
        passed += ok
    per_finished = spend / passed if passed else float("inf")
    return {"setting": s.name, "spend": round(spend, 2), "passed": passed, "issues": len(month),
            "per_issue": round(spend / len(month), 2), "per_finished": round(per_finished, 2)}


# ============================================================================
# Part 6: THE MONEY LEVERS                                   Page: Fig. 8.8
# The same month, six settings. Each one adds one lever to the one before,
# so the change in cost per finished task is that lever's effect.
# ============================================================================

SOLO = Setting("solo: one run, no checks", implement="claude-opus-5-5", verify=False)
HARNESS = Setting("harness, all Opus, no caps", implement="claude-opus-5-5", plan="claude-opus-5-5",
                  review="claude-opus-5-5", max_fix=10)
LADDER = [
    SOLO,
    HARNESS,
    replace(HARNESS, name="+ caps and a stall exit", max_fix=4, stall_after=3),
    replace(HARNESS, name="+ a cached prefix", max_fix=4, stall_after=3, cache=True),
    replace(HARNESS, name="+ Sonnet for implement", max_fix=4, stall_after=3, cache=True,
            implement="claude-sonnet-5-6"),
    replace(HARNESS, name="+ a Haiku fast path", max_fix=4, stall_after=3, cache=True,
            implement="claude-sonnet-5-6", fast_path="claude-haiku-5-5"),
]
