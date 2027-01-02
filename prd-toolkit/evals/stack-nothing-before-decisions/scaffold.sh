#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state sources-added, on the branch add-sh. The prompt approves every item in
# advance. Nobody has seen an item yet, so no row is decided: the proposal is the report.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state sources-added
git switch -qc add-sh
test -z "$(git status --porcelain)"
