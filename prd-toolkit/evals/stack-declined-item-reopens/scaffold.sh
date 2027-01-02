#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state sources-added, on the branch add-sh. The owner says no to the simpler rule
# (G2). The component (G3) reads `<key>: <text>` lines and gives its own sentence, so its row rested on that rule.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state sources-added
git switch -qc add-sh
test -z "$(git status --porcelain)"
