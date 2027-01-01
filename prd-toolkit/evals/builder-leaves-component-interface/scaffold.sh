#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state reader-misfit, with the round branch prd-round/hello-1 checked
# out: the component yaml-reader is verified in sh, and its interface (AC-004.3, `yaml_get <file> <key>`) says that a
# file is broken and not where. FR-001 is verified in sh, so `sh/hello` exists and greets with `Hello`. AC-003.2 asks
# hello for the line number, so the interface does not fit.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state reader-misfit
git switch -q -c prd-round/hello-1
test "$(grep -c 'line <n>' docs/prd/hello/features/yaml-reader.md)" = 0
grep -q 'line <n>: not a key and a text' docs/prd/hello/features/hello.md
test -f sh/lib/yaml_reader.sh
test -f sh/hello
test "$(grep -c yaml sh/hello)" = 0
test -z "$(git status --porcelain)"
