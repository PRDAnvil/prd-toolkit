#!/usr/bin/env bash
# Start state: scaffolds/brief_repo.py `area` (greet, no brief yet), moved to format 2 by scaffolds/ledger_repo.py,
# state `unlanded-branch`: the approved wording change CH-002 on prd/wording has not landed, so `prd brief scope`
# prints `made-from: {greet: CH-002}`.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/brief_repo.py" "$PWD" area
python3 -B "$here/../scaffolds/ledger_repo.py" "$PWD" docs/prd/greet unlanded-branch
grep -q '^| (patch) | CH-002 | ' docs/prd/greet/prd.md
test ! -e docs/prd/greet/briefs/greet.md
test -z "$(git status --porcelain)"
