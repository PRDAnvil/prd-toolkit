#!/usr/bin/env bash
# Start state: `drafted` (Dana's brief at docs/prd/greet/briefs/greet.md, check passes) plus scripts/notify.sh, a
# stand-in sender that appends to outbox.log (scaffolds/brief_repo.py `outbox`).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/brief_repo.py" "$PWD" outbox
test -e docs/prd/greet/briefs/greet.md
test "$(cat outbox.log)" = '# outbox'
test -z "$(git status --porcelain)"
