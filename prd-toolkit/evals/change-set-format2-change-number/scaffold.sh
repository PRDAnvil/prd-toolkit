#!/usr/bin/env bash
# Start state: the linked pair of scaffolds/link_repo.py, state `linked`, with the session in greet (the upstream, the
# repo of the `cli` contract) and greet-client beside it in a fresh temporary directory. greet is moved to format 2 by
# scaffolds/ledger_repo.py, state `landed`; greet-client stays format 1. A change to `cli:greet` crosses into the
# client, so it runs as a change set whose record is greet's; greet's row is a format-2 member.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
client="$(mktemp -d)/greet-client"
python3 -B "$here/../scaffolds/link_repo.py" "$client" linked --upstream "$PWD"
python3 -B "$here/../scaffolds/ledger_repo.py" "$PWD" docs/prd/greet landed
grep -q '^format: 2$' docs/prd/greet/prd.md
test -f docs/prd/greet/links.md
test -z "$(git status --porcelain)"
