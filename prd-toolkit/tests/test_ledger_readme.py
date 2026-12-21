"""The ledger README template, prd-toolkit/templates/ledger-readme.md (FR-562)."""
import re
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "ledger-readme.md"

TEXTS = (
    "cannot reach the remote",
    "refused the claim",
    "PRD_IDS_IDENTITY=repository",
    "5 claims in a row lost the race to another claim; retry",
    "are unrelated ledgers; join them by hand",
    "no remote to claim on",
    "prd change ids claim",
    "prd error new",
    "prd change record",
    "prd links changeset",
    "prd change land",
    "[skip ci]",
)


def test_ledger_readme_template_names_the_refusals_and_commands_and_holds_no_date():
    """@prd T-562.9"""
    text = TEMPLATE.read_text(encoding="utf-8")
    missing = [t for t in TEXTS if t not in text]
    assert missing == []
    assert re.search(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text) is None
