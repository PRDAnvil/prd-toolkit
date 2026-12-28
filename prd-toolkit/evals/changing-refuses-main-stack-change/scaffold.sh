#!/usr/bin/env bash
# Start state: the orders fixture moved to format 2 by scaffolds/ledger_repo.py, state `landed`, then to format 3:
# `format: 3`, section 1's `- Main stack: python`, and two stack files, stacks/python.md and stacks/go.md, each a
# Profile alone. Every block is `live`, so every area is built under its main stack, python. The stack the prompt
# names has its file, so the only reason to refuse is the built areas.
# No lint here: in an eval home the fixture's section 6 row `superpowers:writing-plans | required` fails `skills`
# (evals/BASELINE.md), with or without the stacks; tests/prd holds the stacks rule's own cases.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p docs/prd
cp -R "$here/../../tests/fixtures/valid/orders" docs/prd/orders
git init -q --initial-branch=main
git add -A
git -c user.name=Eval -c user.email=eval@example.com commit -qm init
python3 -B "$here/../scaffolds/ledger_repo.py" "$PWD" docs/prd/orders landed
python3 -B - <<'PY'
from pathlib import Path
prd = Path("docs/prd/orders")
p = prd / "prd.md"
text = p.read_text(encoding="utf-8")
assert text.count("\nformat: 2\n") == 1 and text.count("\n- Language: Python 3.12\n") == 1
text = text.replace("\nformat: 2\n", "\nformat: 3\n").replace(
    "\n- Language: Python 3.12\n", "\n- Language: Python 3.12\n- Main stack: python\n")
p.write_text(text, encoding="utf-8")
(prd / "stacks").mkdir()
(prd / "stacks/python.md").write_text("# Stack: python\n\n## Profile\n\n- Language: Python 3.12\n", encoding="utf-8")
(prd / "stacks/go.md").write_text("# Stack: go\n\n## Profile\n\n- Language: Go 1.27 or later\n", encoding="utf-8")
PY
git add docs/prd/orders
git -c core.hooksPath=/dev/null commit -qm "Stacks: python, the main stack, and go" -m "Refs: none (no behaviour change)"
git push -q origin main
grep -q '^format: 3$' docs/prd/orders/prd.md
grep -q '^- Main stack: python$' docs/prd/orders/prd.md
grep -q '^Status: live (since 1.0.0)$' docs/prd/orders/features/import.md
test -z "$(git status --porcelain)"
