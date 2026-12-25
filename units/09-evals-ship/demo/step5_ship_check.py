"""Demo step 5 (free, about 5 seconds): the ship-first checklist, run against IssueBot.

Part 7 on the page. Code ticks the boxes that have one right answer; a
person ticks the rest. The empty boxes are real gaps in IssueBot.

Run it:   python step5_ship_check.py
"""

import common
import shipcheck


def main():
    """Print every box with its evidence."""
    common.banner("Part 7: the ship-first checklist for IssueBot")
    shipcheck.print_checklist(shipcheck.checklist())
    print("\nIf several boxes are empty, a stronger model won't save you.")


if __name__ == "__main__":
    main()
