# Project rules (always loaded)

These are the standing rules for anyone, person or agent, who changes this project.

- Language: Python 3.10 or newer. No extra packages.
- Run the tests with: `python -m pytest -q`
- Never edit a file whose name starts with `test_`. Fix the code, not the tests.
- Money is a float in dollars. Round every money result to cents with `round(x, 2)`.
- Keep each function small and pure: no printing, no reading files.
- Make the smallest change that fixes the problem.
