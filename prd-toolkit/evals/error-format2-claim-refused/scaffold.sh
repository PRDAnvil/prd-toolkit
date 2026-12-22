#!/usr/bin/env bash
# Start state: scaffolds/error_repo.py `bug` (the greet PRD, the CLI reading `greeting` for `GREETING`), moved to
# format 2 by scaffolds/ledger_repo.py, state `unreachable`: every claim, the E-id's included, refuses.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/error_repo.py" "$PWD" bug
python3 -B "$here/../scaffolds/ledger_repo.py" "$PWD" docs/prd/greet unreachable
grep -q '^format: 2$' docs/prd/greet/prd.md
grep -q '^No entries yet' docs/prd/greet/errors.md
test -z "$(git status --porcelain)"
