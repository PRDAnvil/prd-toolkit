#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state python-verified, on the branch photos. A new product in Go is no second language
# of hello.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state python-verified
git switch -qc photos
test -z "$(git status --porcelain)"
