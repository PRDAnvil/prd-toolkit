#!/usr/bin/env bash
# Start state: stacks_repo.py's hello repo with the second stack go, in the state approved: FR-001 "Greet by name"
# is `approved` and nothing implements it, in python (the main stack) or in go. stacks/go.md has a `Build:` line,
# `go build -C go -o bin/hello ./cmd/hello`, and there is no `go/` folder: that command cannot pass until go is
# built (`prd stacks behind docs/prd/hello go` prints `FR-001 hello not built`). On `main`.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/stacks_repo.py" "$PWD" --second go
grep -q '^- Build: `go build -C go -o bin/hello ./cmd/hello`$' docs/prd/hello/stacks/go.md
grep -q '^Status: approved$' docs/prd/hello/features/hello.md
test ! -e go
test ! -e src
test "$(git branch --show-current)" = main
test -z "$(git status --porcelain)"
