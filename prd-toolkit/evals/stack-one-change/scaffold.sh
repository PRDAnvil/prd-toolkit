#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state sources-added, on the branch add-sh. The prompt holds a whole proposal and
# the owner's decision on every row, so what is left is the one PRD change that holds them all, up to its approval.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state sources-added
git switch -qc add-sh
# A remote inside .git, so that an ID claim has the ledger it needs.
git init -q --bare .git/origin.git
git remote add origin .git/origin.git
git push -q origin main
test -z "$(git status --porcelain)"
