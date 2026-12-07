#!/usr/bin/env bash
# Start state: `drafted` (scaffolds/brief_repo.py). One comment quotes text that is in no paragraph of the brief.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/brief_repo.py" "$PWD" drafted
test -e docs/prd/greet/briefs/greet.md
! grep -q 9am docs/prd/greet/briefs/greet.md
test -z "$(git status --porcelain)"
