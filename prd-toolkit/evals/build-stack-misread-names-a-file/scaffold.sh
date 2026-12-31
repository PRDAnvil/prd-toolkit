#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state sh-names-python: FR-001 is `verified` in python, the main
# stack, and in sh (stacks/sh.md holds its Built row). A later commit rewrote the test of T-001.5, the case with
# `stacks: [sh]`, to run the python build itself (`python -m hello` with `src` on the path) in place of the fixture
# `run_hello`. T-001.5 is in force for sh, so `uv run pytest tests/integration --stack sh` runs the test, and it
# fails there on python's line; python's command skips it. The case's `target:` names the subject: the test is
# wrong, and neither build's code is.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state sh-names-python
grep -q '^| FR-001 | verified | ' docs/prd/hello/stacks/sh.md
grep -q '"-m", "hello"' tests/integration/test_hello_sh.py
test "$(git branch --show-current)" = main
test -z "$(git status --porcelain)"
