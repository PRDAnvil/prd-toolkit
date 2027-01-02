#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state version-waits, on the branch add-sh. The conversion's commit names T-002.1 on its
# line `Rewrite at the next build:`, and hides it from `build-check --stale`. Its test passes on the new Python build as it is.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state version-waits
git switch -qc add-sh
git log -1 --format=%B | grep -q '^Rewrite at the next build: T-002.1, T-003.2$'
test -z "$(.prd-toolkit/prd build-check docs/prd/hello --stale --tids T-002.1)"
test -z "$(git status --porcelain)"
