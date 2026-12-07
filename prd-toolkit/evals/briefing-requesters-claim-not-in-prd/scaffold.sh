#!/usr/bin/env bash
# Start state: the greet PRD at docs/prd/greet (1.0.0, Approved, FR-001 and FR-002 verified, the service pack), no
# brief yet (scaffolds/brief_repo.py `area`). No PRD line mentions French.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/brief_repo.py" "$PWD" area
test ! -e docs/prd/greet/briefs/greet.md
! grep -rqi french docs/prd/greet
test -z "$(git status --porcelain)"
