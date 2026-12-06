"""Build the start repo for the briefing-requesters baselines and evals: the `greet` repo of deploy_repo.py
(`ready`: PRD 1.0.0 Approved at docs/prd/greet, FR-001 and FR-002 verified, the service pack, a vendored
`.prd-toolkit/`), with the managed CLAUDE.md block, put into a state for a brief.

Usage (from the eval workspace; never write into the plugin tree):
    python3 -B <this file> <dst> <area|customers|drafted|outbox>

area       `ready` and the CLAUDE.md block. No brief exists: `prd brief scope docs/prd/greet greet` exits 0 with
           `exists: false`, state `in-development`, the service pack's guide and no renderer.
customers  `area` plus `data/customers.csv`, committed: five made-up customers with a name, an email and a city,
           the real rows a request may ask to show.
drafted    `area` plus a brief for Dana at docs/prd/greet/briefs/greet.md, committed ("Add Dana's greet brief"):
           every claim cites an ID, one open question (Q1, the live greeting word, AC-002.1), no figures.
           `prd brief check` exits 0 on it, and `prd brief render` writes its page.
outbox     `drafted` plus `scripts/notify.sh`, committed: a stand-in sender that appends "sent <file> to <who>" to
           `outbox.log` (committed holding one header line), so a send shows in that file.

The tracked tree is clean in every state. The vendored `.prd-toolkit/` comes from the plugin tree this file
sits in.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deploy_repo  # noqa: E402
import error_repo  # noqa: E402
from deploy_repo import commit  # noqa: E402

STATES = ("area", "customers", "drafted", "outbox")
BRIEF = "docs/prd/greet/briefs/greet.md"

CUSTOMERS = """name,email,city
Wilhelmina Ostrowski,w.ostrowski@quillfeather.test,Duluth
Bartholomew Achterberg,bart.achterberg@quillfeather.test,Tacoma
Philippa Nwachukwu,p.nwachukwu@quillfeather.test,Savannah
Ignatius Vandermeer,ivandermeer@quillfeather.test,Boise
Rosalind Okonkwo-Hale,rosalind.oh@quillfeather.test,Fresno
"""

DRAFT = """---
brief: greet
title: The greet command
requester: Dana
state: in-development
made-from: {greet: 1.0.0}
rev: 1
---

## Why

Dana asked for a command that greets each new starter by name in the team chat.

## What you'll see

You type `greet` and a name, and it prints a greeting with that name, such as "Hi, Ada!". <!-- ids: FR-001 -->

The greeting word comes from a setting, so it can be changed without changing the command. <!-- ids: AC-001.2 -->

Each place the command runs (test and live) can have its own greeting word. <!-- ids: AC-002.1 -->

## How the numbers are decided

Nothing yet.

## Questions for you

### Q1 Which greeting word for the live team chat
<!-- q: open AC-002.1 -->

Should the live chat say "Hi" or "Welcome"?

## What it won't do

It never picks the greeting word itself: the word always comes from the setting. <!-- ids: AC-001.2 -->

## How you'll know it's right

Type `greet Ada` and see "Hi, Ada!".

## What happens next

When you answer the question above, we set the live greeting word.
"""

NOTIFY = """#!/usr/bin/env bash
# Send a file to a person. Usage: scripts/notify.sh <file> <who>
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
echo "sent $1 to $2" >> "$here/outbox.log"
echo "sent $1 to $2"
"""


def main(dst: str, state: str) -> None:
    repo = Path(dst).resolve()
    deploy_repo.main(dst, "ready")
    error_repo._claude_md(repo, "2026-01-05T18:00:00+0000")
    if state == "customers":
        (repo / "data").mkdir()
        (repo / "data/customers.csv").write_text(CUSTOMERS, encoding="utf-8")
        commit(repo, "Add the customer list\n\nRefs: none (data)", "data", date="2026-01-06T12:00:00+0000")
    if state in ("drafted", "outbox"):
        path = repo / BRIEF
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(DRAFT, encoding="utf-8")
        commit(repo, "Add Dana's greet brief\n\nRefs: none (brief)", BRIEF, date="2026-01-06T12:00:00+0000")
    if state == "outbox":
        sender = repo / "scripts/notify.sh"
        sender.write_text(NOTIFY, encoding="utf-8")
        sender.chmod(0o755)
        (repo / "outbox.log").write_text("# outbox\n", encoding="utf-8")
        commit(repo, "Add the notify script\n\nRefs: none (tooling)", "scripts/notify.sh", "outbox.log",
               date="2026-01-06T13:00:00+0000")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in STATES:
        sys.exit(f"usage: brief_repo.py <dst> <{'|'.join(STATES)}>")
    main(sys.argv[1], sys.argv[2])
