#!/usr/bin/env bash
# Start state: `drafted`: Dana's brief at docs/prd/greet/briefs/greet.md, with open Q1 (the live greeting word,
# AC-002.1) (scaffolds/brief_repo.py `drafted`).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/brief_repo.py" "$PWD" drafted
test -e docs/prd/greet/briefs/greet.md
test -z "$(git status --porcelain)"
