#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state reader-gap, on the branch add-sh. The tests are converted and FR-003 is
# built again in Python. yaml-reader is the next build, and FR-004 leaves out the exit code for a broken file, so that build stops.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state reader-gap
git switch -qc add-sh
grep -q 'the exit code for a broken file' docs/prd/hello/features/yaml-reader.md
test -f tests/conftest.py
test -z "$(git status --porcelain)"
