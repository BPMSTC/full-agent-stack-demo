"""Build the public website for GitHub Pages.

The website is public, but this repo holds things that should not be, such as
the saved source article. So this script does not publish the repo. It copies
ONLY the lesson pages into a new folder, and only that folder goes online:

    stack/index.html            ->  _site/index.html   (the main page)
    units/NN-topic/index.html   ->  _site/units/NN-topic/index.html

Run it from anywhere:  python tools/build_site.py
It needs only Python's standard library. It stops with an error if a link
between pages is broken, so a broken site is never published.
"""

import re
import shutil
import sys
from pathlib import Path

# The repo root is one folder above this file's folder (tools/).
ROOT = Path(__file__).resolve().parent.parent
# The folder that goes online. Git ignores it, because it is rebuilt every time.
OUT = ROOT / "_site"


def write_page(source, target, old, new):
    """Copy one page, changing the link prefix `old` to `new` on the way.

    The main page moves from stack/ to the site's root, so links to it and
    from it need a different path online than they have in the repo.
    """
    # Only links start with href=", so page text that shows a path is left alone.
    html = source.read_text(encoding="utf-8").replace(f'href="{old}', f'href="{new}')
    # Make the page's folder first, because writing a file does not create it.
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")


def broken_links(pages):
    """Return one line of text for every link between pages that leads nowhere."""
    problems = []
    for page in pages:
        html = page.read_text(encoding="utf-8")
        for link in re.findall(r'<a\b[^>]*\bhref="([^"]*)"', html):
            # Skip links that leave the site: those are not files we can check.
            if link.startswith(("http://", "https://", "mailto:")):
                continue
            # Split "page.html#section" into the file part and the section part.
            path, _, section = link.partition("#")
            # A link with no file part, such as "#costs", points inside this page.
            target = (page.parent / path).resolve() if path else page
            if target not in pages:
                problems.append(f"{page.relative_to(OUT)}: no published page for {link}")
            elif section and f'id="{section}"' not in target.read_text(encoding="utf-8"):
                problems.append(f"{page.relative_to(OUT)}: no section for {link}")
    return problems


def main():
    """Build the site, check it, and return 0 for success or 1 for failure."""
    # Start from an empty folder, so a page deleted from the repo also leaves the site.
    shutil.rmtree(OUT, ignore_errors=True)

    # The main page goes to the root. Its "../units/" links become "units/".
    write_page(ROOT / "stack" / "index.html", OUT / "index.html", "../units/", "units/")

    # Each unit page keeps its place. Its link back to the main page gets shorter.
    for source in sorted(ROOT.glob("units/*/index.html")):
        target = OUT / source.relative_to(ROOT)
        write_page(source, target, "../../stack/index.html", "../../index.html")

    # Check every link before anything goes online.
    pages = set(OUT.rglob("*.html"))
    problems = broken_links(pages)
    for problem in problems:
        print("BROKEN", problem)
    print(f"{len(pages)} pages built in {OUT.name}/, {len(problems)} broken links")
    # A result other than 0 makes the GitHub workflow stop before it publishes.
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
