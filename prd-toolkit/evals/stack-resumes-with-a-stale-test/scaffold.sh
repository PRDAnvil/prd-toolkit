#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state version-stated, on the branch add-sh. The test of T-002.1 reads its expected
# version from a file of the Python build, so a convert round leaves it. An approved change has stated the version since, and
# Python has FR-002 to build again: that build rewrites the test.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state version-stated
git switch -qc add-sh
test ! -e tests/conftest.py
grep -q 'src/hello/__init__.py' tests/integration/test_hello.py
test -z "$(git status --porcelain)"
