#!/usr/bin/env bash
# Start state: greeting_repo.py's hello repo in the state stack-added: testing.md describes the helper `run_hello` and the
# option `--stack`, neither exists, and each shared test starts `python -m hello` itself. T-003.2's case changed in the
# same PRD change, so its test holds the old input and the old line: a later build rewrites it, never this round.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -B "$here/../scaffolds/greeting_repo.py" "$PWD" --state stack-added
test ! -e tests/conftest.py
test "$(grep -c '"-m", "hello"' tests/integration/test_hello.py)" = 5
grep -q 'found unexpected end of stream' tests/integration/test_hello.py
grep -q 'line 2: not a key and a text' docs/prd/hello/test-cases/hello.yaml
test -z "$(git status --porcelain)"
