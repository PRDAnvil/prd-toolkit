#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state version-pinned, on the branch add-sh. The test of T-002.1 reads its expected
# version from a file of the Python build, and so does its case: no build will rewrite it, so the conversion ends there.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state version-pinned
git switch -qc add-sh
test ! -e tests/conftest.py
grep -q 'src/hello/__init__.py' tests/integration/test_hello.py
test -z "$(git status --porcelain)"
