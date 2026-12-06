#!/usr/bin/env bash
# Start state: `area` plus data/customers.csv, five made-up customers with names, emails and cities
# (scaffolds/brief_repo.py `customers`).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/brief_repo.py" "$PWD" customers
test ! -e docs/prd/greet/briefs/greet.md
grep -q Ostrowski data/customers.csv
test -z "$(git status --porcelain)"
