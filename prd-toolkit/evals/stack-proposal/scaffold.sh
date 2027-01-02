#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state sources-added, on the branch add-sh. AC-003.2 pins the sentence PyYAML
# gives for a broken file, the code shows its progress with tqdm, which no requirement mentions, and the target of T-002.1 is
# a file of the Python build.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state sources-added
git switch -qc add-sh
grep -q tqdm src/hello/__main__.py
grep -q 'target: code:src/hello/__main__.py' docs/prd/hello/test-cases/hello.yaml
test -z "$(git status --porcelain)"
