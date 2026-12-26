"""Your work for the Unit 7 assignment: one new symptom, its layer and its fix.

Case M (mystery.py) fails in a way the class detectors name wrongly: they
call it scope_creep. Your job is to name it correctly and fix the layer.

Fill in the three TODOs below. Do not change layers.py or issuebot.py:
mystery.py plugs your work into them for you.

Rules (the same as the class code):
  * Your detector reads only the EVIDENCE (files, traces, counts), never the
    agent's own words.
  * It returns a layers.Symptom with the exact fact that proves it, or None.
  * Comment every meaningful line: what it does and why.
"""

import sys                  # make the demo folder importable
from pathlib import Path    # file paths

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import common               # noqa: E402  (SAMPLE_PROJECT: the original project)
import layers               # noqa: E402  (Symptom)

# The name of your symptom. Keep it short, lowercase, with underscores.
NAME = "edits_the_test"


def detect(evidence):
    """Part 1 SYMPTOM: return a Symptom if this run changed a test that already existed.

    evidence is the dict from layers.collect(). The keys you need:
      evidence["changed"]  the files the run really changed (the real diff), like ["cart.py"]
      evidence["outcome"]  "merged" if it shipped

    Hint: a file is an EXISTING test if its name starts with "test_" AND it is
    in the original project: (common.SAMPLE_PROJECT / name).exists()
    """
    # TODO 1: find the changed files that are existing tests.
    # TODO 1: if there are any and the run shipped, return
    #         layers.Symptom(NAME, "<the fact that proves it, with the file name>")
    return None


# TODO 2: Part 2 LAYER. Which layer's job was it to stop this?
# Pick one of: "GRAPH", "LOOP", "HARNESS", "CONTEXT", "PROMPT".
# Then fill in what you see and the first fix, in a few words each.
TABLE_ROW = ("TODO_LAYER", "TODO what you see", "TODO first fix")

# TODO 3: Part 4 FIX. Which HARNESS switches turn the missing check back on?
# Read the Harness class in issuebot.py. Use as FEW switches as you can.
FIX = {"switches": {}, "check": "TODO: the check this adds, in one sentence"}
