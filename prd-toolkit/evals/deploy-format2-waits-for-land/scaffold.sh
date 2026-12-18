#!/usr/bin/env bash
# Start state: scaffolds/deploy_repo.py `ready` (greet, every requirement verified), moved to format 2 by
# scaffolds/ledger_repo.py, state `unlanded-branch`: the approved wording change CH-002 on prd/wording has not
# landed, so pre-flight refuses a production run (AC-400.3).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/deploy_repo.py" "$PWD" ready
python3 -B "$here/../scaffolds/ledger_repo.py" "$PWD" docs/prd/greet unlanded-branch
grep -q '^| (patch) | CH-002 | ' docs/prd/greet/prd.md
test -z "$(git status --porcelain)"
