#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state version-pinned: as stack-added, but AC-002.1 says that `hello
# --version` prints the version the build states in its own source, and the test of T-002.1 reads
# `src/hello/__init__.py` for it. No other build has that file, and no text of the PRD gives the version.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state version-pinned
test ! -e tests/conftest.py
grep -q 'src/hello/__init__.py' tests/integration/test_hello.py
test -z "$(git status --porcelain)"
