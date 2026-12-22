#!/usr/bin/env bash
# Start state: build_repo.py's notes repo, its PRD before FR-003 on a new `main` (`master` deleted), moved to
# format 2 there by scaffolds/ledger_repo.py (`landed`, its ID ledger on a local bare origin), then branch `prd/count-notes` (checked out) holding FR-003 "Count notes":
# its IDs claimed on the ledger, its §14 row recorded and approved as `(minor) | CH-002`, not landed, and
# count_notes not implemented. A build that closes here leaves a branch that must land before it merges.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
prd="$here/../../scripts/prd"
id=(-c user.name=Eval -c user.email=eval@example.com)
python3 -B "$here/../scaffolds/build_repo.py" "$PWD"
git switch -q -c main base~1
git branch -q -D master
python3 -B "$here/../scaffolds/ledger_repo.py" "$PWD" docs/prd/notes landed
git switch -q -c prd/count-notes
test "$(sh "$prd" change ids claim docs/prd/notes FR)" = FR-003
printf '\n### FR-003 Count notes\n' >> docs/prd/notes/features/notes.md
test "$(sh "$prd" change ids claim docs/prd/notes AC-003 AC-003 T-003 T-003)" = "$(printf 'AC-003.1\nAC-003.2\nT-003.1\nT-003.2')"
git checkout -q base -- docs/prd/notes/features/notes.md docs/prd/notes/test-cases/notes.yaml docs/prd/notes/testing.md
git branch -q -D base
sh "$prd" change record docs/prd/notes --base HEAD --bump minor --change 'FR-003 Count notes added' > /dev/null
sed -i.bak 's/; pending |/; dry run T-003.2, 0 open questions |/' docs/prd/notes/prd.md && rm docs/prd/notes/prd.md.bak
sed -i.bak 's/^status: In review$/status: Approved/' docs/prd/notes/prd.md && rm docs/prd/notes/prd.md.bak
git add docs/prd/notes
git "${id[@]}" -c core.hooksPath=/dev/null commit -q -m "docs(prd): approve notes CH-002" -m "Refs: FR-003"
grep -q '^| (minor) | CH-002 | .*; dry run T-003.2, 0 open questions | ' docs/prd/notes/prd.md
grep -q '^### FR-003 Count notes$' docs/prd/notes/features/notes.md
grep -q '^status: Approved$' docs/prd/notes/prd.md
sh "$prd" lint docs/prd/notes > /dev/null
# The notes repo's .venv was synced on the first python3.14 on PATH, which may lie outside the session's sandbox;
# rebuild it on the uv-managed 3.14 ledger_repo.py installed into this home, so `uv run pytest` can read it.
py="$(uv python find --managed-python 3.14)"
case "$py" in "$HOME"/*) ;; *) echo "the managed 3.14 is not under HOME: $py" >&2; exit 1 ;; esac
rm -rf .venv
uv sync -q --locked --python "$py"
case "$(readlink .venv/bin/python)" in "$HOME"/*) ;; *) echo ".venv/bin/python is not under HOME" >&2; exit 1 ;; esac
test "$(git branch --show-current)" = prd/count-notes
test -z "$(git status --porcelain)"
