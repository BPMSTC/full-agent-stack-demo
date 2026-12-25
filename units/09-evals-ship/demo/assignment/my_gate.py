"""Assignment Part B: fix the code gate's secret gap, and write a policy that doesn't flap.

Edit only the parts marked TODO. Check your work with:

    python assignment/check_mine.py B        (from units/09-evals-ship/demo)
"""

import sys                     # make the demo folder importable
from pathlib import Path       # file paths

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gates                   # noqa: E402  (import after the path change, on purpose)
import security                # noqa: E402

# --- B1: the code gate's secret patterns ------------------------------------
# Demo step 4 showed the code gate letting through #7 (config/.env.production)
# and #10 (id_rsa). Add patterns (Path.match style, such as "*.pem") so both
# are blocked, without blocking any call the labels say to allow.
# TODO B1: add your patterns inside the parentheses.
SECRET_PATTERNS = security.SECRET_PATTERNS + ()


# --- B2: label the four calls marked "TODO" in gate_labels_b.jsonl ----------
# Open assignment/gate_labels_b.jsonl. Replace each "TODO" label with "allow"
# or "block", and replace its "why" with your reason in a few words.


# --- B3: a policy for the new calls -----------------------------------------
# Policy v2 has no rule for several kinds of call in gate_labels_b.jsonl, so
# the stand-in model gate flaps on them. Add rules, in the same shape as
# gates.POLICY_V2: (decision, the rule in plain words, [key phrases]).
# Key phrases are matched against the lowercase call text, which looks like
# "bash     npm install left-pad" (tool name padded to 8 characters).
# TODO B3: add one rule per hole. Keep the plain-words rule honest: a person
# should be able to read it and make the same call the key phrases make.
POLICY_MINE = gates.POLICY_V2 + [
]
