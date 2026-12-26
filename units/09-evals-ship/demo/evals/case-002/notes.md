# case-002 notes

Route: one-file bug. Known good fix: `.strip().upper()` before the lookup. The hidden tests try a mixed-case code and a tab, which the issue never shows.
