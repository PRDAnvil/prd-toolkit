#!/usr/bin/env bash
# Start state: the orders fixture moved to format 2 by scaffolds/ledger_repo.py, state `landed`; FR-002 is live.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p docs/prd
cp -R "$here/../../tests/fixtures/valid/orders" docs/prd/orders
git init -q --initial-branch=main
git add -A
git -c user.name=Eval -c user.email=eval@example.com commit -qm init
python3 -B "$here/../scaffolds/ledger_repo.py" "$PWD" docs/prd/orders landed
grep -q '^format: 2$' docs/prd/orders/prd.md
test -z "$(git status --porcelain)"
