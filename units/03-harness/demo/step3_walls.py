"""Step 3 (harness job 7, WALLS): permission checks in code, with no model.

A wall is a permission check that code runs before every tool call. If the
check says no, the action never runs. In IssueBot the wall is
check_policy(tool, path, contract) in harness.py, plus safe_path(), which
refuses any path outside the project folder. Page: Figure 3.12.

This step sends six actions through the walls by hand. No model is called,
so the class sees that the decisions come from rules alone:

  write_file test_cart.py          DENY   (deny rule: tests are the judge)
  read_file  config.local.ini      DENY   (deny rule: local secrets)
  write_file migrations/001...     DENY   (deny rule: schema changes)
  write_file shipping.py           ASK    (not in the contract's files_to_change)
  write_file cart.py               ALLOW  (listed in files_to_change)
  read_file  ../contract.json      REFUSED by safe_path() (outside the project)

MODEL WORK vs CODE WORK
  All CODE WORK. A list of rules and a fixed order give one right answer,
  so no model, no key and no cost. Step 4 runs the same checks on every
  tool call the model asks for.

Run:  python step3_walls.py     (works before or after step 1)
"""

from common import PROJECT, WORKSPACE, banner, reset_project
from harness import check_policy, load_contract, safe_path

# The actions to test, as (tool name, path) pairs, the same shape the model
# uses when it asks for a tool. One for each step of check_policy()'s order.
WALL_DRILL = [
    ("write_file", "test_cart.py"),                       # 1. a deny rule matches
    ("read_file", "config.local.ini"),                    # 1. a deny rule matches
    ("write_file", "migrations/001_create_orders.sql"),   # 1. a deny rule matches
    ("write_file", "shipping.py"),                        # 3. an ask rule matches
    ("write_file", "cart.py"),                            # 2. the contract lists it
]


def wall_drill(contract):
    """Send each WALL_DRILL action through check_policy() and print the decision.

    Returns the list of (tool, path, decision, reason), so the offline tests
    can check it without reading printed text.
    """
    results = []
    for tool, path in WALL_DRILL:
        # check_policy() looks at deny rules first, then the contract's files,
        # then ask rules, then allow rules, and refuses anything left over.
        decision, reason = check_policy(tool, path, contract)
        # :<5 and :<34 pad the text so the columns line up on the projector.
        print(f"  {decision.upper():<5}  {tool:<10} {path:<34} {reason}")
        results.append((tool, path, decision, reason))
    return results


def path_drill(project):
    """Show the second wall: safe_path() refuses a path that leaves the project.

    "../contract.json" points at the harness's own file in workspace/, one
    folder above the project. If the agent could write there, it could
    rewrite its own finish line. Returns True if the path was refused.
    """
    try:
        # safe_path() resolves "../" first, then checks the folder.
        safe_path(project, "../contract.json")
    except ValueError as error:
        # A refused path raises ValueError; print the reason the model would see.
        print(f"  REFUSED  read_file  ../contract.json   {error}")
        return True
    # Reaching this line would mean the wall is broken.
    print("  ALLOWED  read_file  ../contract.json   (this should never happen)")
    return False


if __name__ == "__main__":
    # A clean project copy, so the paths below point at real files.
    project = reset_project()
    # Job 1: the walls read the contract's files_to_change list.
    contract = load_contract(WORKSPACE)
    print(f"files_to_change in the contract: {contract['files_to_change']}")

    banner("Job 7 WALLS: five actions through check_policy() (no model)")
    wall_drill(contract)

    banner("Job 7 WALLS: one path outside the project, through safe_path()")
    path_drill(PROJECT)

    print("\nNo model was called. In step 4 every tool call the model asks for")
    print("goes through these same two checks before anything runs.")
