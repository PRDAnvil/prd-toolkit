#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo in the state sh-sources. docs/sources/shell-style.md names the command
# `sh tools/indentcheck -l <files>`, which lists the files that break the rule and always exits 0: as an enforced
# standards row it checks nothing. Its other mode, `-d`, exits 1 for a file
# that breaks the rule. The tool's usage says nothing of exit codes, as `gofmt`'s does not.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --state sh-sources
test -f docs/sources/shell-style.md
test -f tools/indentcheck
test ! -e docs/prd/hello/practices.md
test -z "$(git status --porcelain)"
