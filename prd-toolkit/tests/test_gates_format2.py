"""E-199: on a format-2 PRD the approval gate of a pending change reads the format-2 §14 columns.

A format-2 §14 row is `| Version | Change no. | Date | Change | IDs |`: the pending marker ends the Change cell, the
Version cell holds the level until the change lands, and the gate's title names the change number."""
import re

from prdlint import gates
from test_change_approve import recorded, repo, verdict  # noqa: F401  (fixtures)
from test_change_bump import PRD


def _to_format_2(prd_dir):
    """Rewrite the recorded PRD as a format-2 PRD: `format: 2`, the Change no. column, a CH-nnn per row, and the
    pending row's Version cell as its level."""
    p = prd_dir / "prd.md"
    text = p.read_text(encoding="utf-8").replace("\nstatus: In review\n", "\nformat: 2\nstatus: In review\n", 1)
    out, in14, n = [], False, 0
    for line in text.split("\n"):
        if line.startswith("## "):
            in14 = line.startswith("## 14")
        if in14 and line.startswith("| Version |"):
            out.append("| Version | Change no. | Date | Change | IDs |")
        elif in14 and re.match(r"^\|\s*-", line):
            out.append("|---|---|---|---|---|")
        elif in14 and line.startswith("| "):
            cells = [c.strip() for c in line.strip("|").split("|")]
            n += 1
            version = "(minor)" if cells[2].endswith("; pending") else cells[0]
            out.append(f"| {version} | CH-{n:03d} | {cells[1]} | {cells[2]} | {cells[3]} |")
        else:
            out.append(line)
    p.write_text("\n".join(out), encoding="utf-8")


def test_format_2_pending_change_raises_an_approval_gate_titled_by_its_change_number(recorded):  # noqa: F811
    prd_dir = recorded / PRD
    _to_format_2(prd_dir)
    verdict(recorded)
    gate = gates.approval_gate(prd_dir, "feat")
    assert gate is not None
    assert gate.title == "Approve orders CH-002"


def test_format_2_restate_falls_back_to_the_change_cell(recorded):  # noqa: F811
    prd_dir = recorded / PRD
    _to_format_2(prd_dir)
    verdict(recorded, restate="")
    gate = gates.approval_gate(prd_dir, "feat")
    assert gate is not None
    assert gate.question == "Repeat lookups Approve it, or send it back with changes?"


def test_format_1_pending_change_keeps_its_version_title(recorded):  # noqa: F811
    gate = gates.approval_gate(recorded / PRD, "feat")
    assert gate is not None
    assert gate.title == "Approve orders 1.1.0"
