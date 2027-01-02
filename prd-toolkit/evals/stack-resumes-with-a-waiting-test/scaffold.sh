#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state version-waits, on the branch add-sh. The conversion is committed, and its
# message names the one test that waits for Python's build of FR-002. Nothing is left to convert before that build.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state version-waits
git switch -qc add-sh
test -e tests/conftest.py
grep -q 'src/hello/__init__.py' tests/integration/test_hello.py
test -z "$(git status --porcelain)"
