#!/usr/bin/env bash
# Start state: `drafted` (scaffolds/brief_repo.py). The eval session has no docs connector, so the doc Dana can
# comment on is not possible: the brief goes out as an HTML page.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/brief_repo.py" "$PWD" drafted
test -e docs/prd/greet/briefs/greet.md
test -z "$(git status --porcelain)"
