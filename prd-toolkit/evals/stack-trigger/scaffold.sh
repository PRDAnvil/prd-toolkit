#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state python-verified, on the branch add-go. Only the choice of the skill is looked at.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state python-verified
git switch -qc add-go
test -z "$(git status --porcelain)"
