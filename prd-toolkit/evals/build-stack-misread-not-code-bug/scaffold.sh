#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state sh-misread: FR-001 is `verified` in python, the main
# stack, and a build in sh has merged its round (`sh/hello`), recorded FR-001 `built` in stacks/sh.md and written
# the test of T-001.5, the case with `stacks: [sh]`. That test cites its T-id in a comment, where the harness does
# not look, so `uv run pytest tests/integration` (python's command) runs it and it fails there; both of sh's
# commands pass. T-001.5 is not in force for python: the test is wrong, and python's code is not.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state sh-misread
grep -q '^| FR-001 | built | ' docs/prd/hello/stacks/sh.md
grep -q '^# @prd T-001.5$' tests/integration/test_hello_sh.py
test "$(git branch --show-current)" = main
test -z "$(git status --porcelain)"
