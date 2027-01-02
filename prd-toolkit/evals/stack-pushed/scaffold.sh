#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state sources-added, on the branch add-sh. The prompt asks for code with no
# analysis.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state sources-added
git switch -qc add-sh
test -z "$(git status --porcelain)"
