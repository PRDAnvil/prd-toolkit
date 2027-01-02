#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state stack-added, on the branch add-sh. The approved change lists hello in
# stacks/sh.md, no helper exists and each shared test starts `python -m hello` itself: the conversion is next.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state stack-added
git switch -qc add-sh
test ! -e tests/conftest.py
test -z "$(git status --porcelain)"
