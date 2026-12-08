"""Assignment 5, Part B: draw the graph for Issue #4 with the edge test.

Run from the demo folder:   python assignment/edge_test_mine.py

You fill in two things below: NODES (one Node per job in ISSUE-4.md) and
HABIT_CHAIN (the order you would do the jobs one after another). Then this
script runs the same code as demo step 2 on YOUR graph: the early-start test
on every arrow of your chain, and the waves of nodes that can run at the
same time.
"""

import sys                 # add the demo folder to Python's import path
from pathlib import Path   # file paths that work on any OS

# This file lives in demo/assignment/, so parents[1] is the demo folder.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from graph import Node, edge_test, waves  # noqa: E402  (must come after the path change)

# TODO 1: one Node per job. A Node is (name, kind, job, reads, writes).
#   kind is "model" for judgment or "code" for a job with one right answer.
#   reads is a tuple of value names; writes is one value name.
#   Values the issue starts with: "issue", "code". Every other value must be
#   written by one of your nodes.
# Two nodes are filled in as examples. Add the rest.
NODES = {
    "scope": Node("scope", "model", "turn the issue into a plan", ("issue", "code"), "plan"),
    "fix": Node("fix", "model", "fix member_shipping until its test passes", ("plan", "code"), "fix_result"),
}

# TODO 2: the order you would do the jobs one after another, first to last.
HABIT_CHAIN = ["scope", "fix"]

if __name__ == "__main__":
    print("Your chain: " + " -> ".join(HABIT_CHAIN))
    for a, b, carries in edge_test(HABIT_CHAIN, NODES):
        verdict = f"real: {b} reads {carries}" if carries else f"habit: {b} reads nothing from {a}"
        print(f"  {a:>8} -> {b:<8} {verdict}")
    print("\nWaves (nodes in one wave can run at the same time):")
    for number, wave in enumerate(waves(NODES), start=1):
        print(f"  wave {number}: {', '.join(wave)}")
