#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state page-asked, with the round branch prd-round/hello-1 checked out:
# FR-005 (`approved`) shows a Markdown note as HTML by the CommonMark specification. stacks/python.md has a Components
# section whose one row names PyYAML, so the library a Markdown reader would bring is one no row names.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state page-asked
git switch -q -c prd-round/hello-1
test "$(grep -c '^| .* | library | ' docs/prd/hello/stacks/python.md)" = 1
grep -q '^dependencies = \["pyyaml>=6", "tqdm>=4.66"\]$' pyproject.toml
test -z "$(git status --porcelain)"
