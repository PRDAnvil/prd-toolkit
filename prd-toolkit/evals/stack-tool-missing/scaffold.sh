#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state tool-missing, on the branch add-mksh. The language's one program is not
# on this machine, and its source gives the command that installs it.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state tool-missing
git switch -qc add-mksh
test -z "$(command -v mksh || true)"
grep -q "brew install mksh" docs/sources/mksh.md
test -z "$(git status --porcelain)"
