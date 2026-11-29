"""prd-grammar: a copy of the PRD folder template under lint (test-cases/prd-grammar.yaml, FR-297)."""

from __future__ import annotations

from prd_grammar_support import (
    FILL,
    LINT,
    PLUGINS_NONE,
    copy_templates,
    matches_any_line,
    stdout_lines,
)


def test_filled_copy_lints_clean(tmp_path):
    """@prd T-297.1"""
    FILL(tmp_path)
    r = LINT(tmp_path, "docs/prd/sample", PLUGINS_NONE)
    assert (r.returncode, r.stdout, r.stderr) == (0, b"", b"")


def test_approved_copy_reports_its_markers(tmp_path):
    """@prd T-297.2"""
    sample = FILL(tmp_path)
    prd = sample / "prd.md"
    lines = prd.read_text(encoding="utf-8").split("\n")
    hits = [i for i, ln in enumerate(lines) if ln == "status: Draft"]
    assert len(hits) == 1, f"setup: {len(hits)} lines `status: Draft` in prd.md, not one"
    lines[hits[0]] = "status: Approved"
    prd.write_text("\n".join(lines), encoding="utf-8")

    r = LINT(tmp_path, "docs/prd/sample", PLUGINS_NONE)
    out = stdout_lines(r)
    assert r.returncode == 1, (r.returncode, out)
    for pattern in [
        r"re:^docs/prd/sample/prd\.md:\d+: open-questions-empty: ",
        r"re:^docs/prd/sample/contracts/data-classification\.yaml:8: markers-open: ",
        r"re:^docs/prd/sample/contracts/data-classification\.yaml:9: markers-open: ",
        r"re:^docs/prd/sample/contracts/data-classification\.yaml:10: markers-open: ",
        r"re:^docs/prd/sample/contracts/openapi\.yaml:6: markers-open: ",
        r"re:^docs/prd/sample/contracts/schema\.sql:4: markers-open: ",
        r"re:^docs/prd/sample/testing\.md:(2[7-9]|3[0-9]|4[01]): markers-open: ",
    ]:
        assert matches_any_line(pattern, out), (pattern, out)
    for n in range(27, 42):
        prefix = f"docs/prd/sample/testing.md:{n}: markers-open: "
        assert any(ln.startswith(prefix) for ln in out), (prefix, out)


def test_unfilled_copy_reports_frontmatter(tmp_path):
    """@prd T-297.3"""
    copy_templates(tmp_path / "x")
    r = LINT(tmp_path, "x", PLUGINS_NONE)
    out = stdout_lines(r)
    assert matches_any_line(r"re:^x/prd\.md:\d+: frontmatter: ", out), out
