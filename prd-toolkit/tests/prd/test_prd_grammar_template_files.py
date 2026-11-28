"""prd-grammar: the PRD folder template's files (test-cases/prd-grammar.yaml, FR-295, FR-296, FR-298 to FR-304)."""

from __future__ import annotations

import re

import pytest
import yaml

from prd_grammar_support import (
    H2,
    LINES,
    REF,
    SECTION,
    TEMPLATES,
    TPL,
    KnownFailure,
    cells,
    flat,
    git_ls_files,
    lacks,
    line,
    template_files,
    tok,
)


def test_template_folder_files():
    """@prd T-295.1"""
    prefix = "prd-toolkit/templates/prd/"
    listed = git_ls_files("prd-toolkit/templates/prd")
    not_prefixed = [p for p in listed if not p.startswith(prefix)]
    assert not_prefixed == [], f"ls-files lines without the prefix {prefix}: {not_prefixed}"
    got = sorted(p[len(prefix):] for p in listed)
    assert got == [
        "contracts/config.yaml", "contracts/data-classification.yaml", "contracts/dependencies/.gitkeep",
        "contracts/dependencies/README.md", "contracts/errors.yaml", "contracts/events.md",
        "contracts/fixtures/.gitkeep", "contracts/fixtures/README.md", "contracts/openapi.yaml",
        "contracts/permissions.yaml", "contracts/schema.sql", "errors.md", "features/core.md", "nfr.md",
        "operations.md", "practices.md", "prd.md", "test-cases/core.yaml", "testing.md",
    ]
    gitkeeps = [p for p in got if p.rsplit("/", 1)[-1] == ".gitkeep"]
    absent = [p for p in gitkeeps if not (TEMPLATES / p).is_file()]
    assert absent == [], f"listed .gitkeep files missing from the working tree: {absent}"
    sizes = {p: (TEMPLATES / p).stat().st_size for p in gitkeeps}
    assert sizes == {"contracts/dependencies/.gitkeep": 0, "contracts/fixtures/.gitkeep": 0}


def test_prd_md_frontmatter():
    """@prd T-296.1"""
    assert LINES(TPL("prd.md"))[0:9] == tok([
        "---", "format: 1", "prd: %LB%project%RB%", "version: 0.1.0", "status: Draft",
        "owner: %LB%owner%RB%", "updated: %LB%date%RB%", "sql-dialect: %LB%sql_dialect%RB%", "---",
    ])


def test_template_slots():
    """@prd T-296.2"""
    rx = re.compile(r"\{\{[^}]*\}\}")
    found = []
    for p in template_files():
        rel = p.relative_to(TEMPLATES).as_posix()
        for n, ln in enumerate(LINES(p.read_text(encoding="utf-8")), start=1):
            for m in rx.finditer(ln):
                found.append([rel, n, m.group(0)])
    found.sort()
    assert found == tok([
        ["prd.md", 3, "%LB%project%RB%"], ["prd.md", 6, "%LB%owner%RB%"], ["prd.md", 7, "%LB%date%RB%"],
        ["prd.md", 8, "%LB%sql_dialect%RB%"], ["prd.md", 14, "%LB%project%RB%"], ["prd.md", 112, "%LB%date%RB%"],
    ])


def test_prd_md_headings():
    """@prd T-298.1"""
    assert H2(TPL("prd.md")) == [
        "1. Metadata & stack", "2. Summary & goals", "3. Glossary", "4. Architecture", "5. Standards registry",
        "6. Skills registry", "7. Contract types", "8. Adoption map", "9. Versioning", "10. Design & UI",
        "11. Requirement index", "12. Assumptions index", "13. Open questions", "14. Changelog",
    ]


def test_prd_md_contract_types_table():
    """@prd T-298.2"""
    got = [ln for ln in SECTION(TPL("prd.md"), "7. Contract types") if ln.startswith("|")]
    assert got == [
        "| Type | Files (glob) | Validator |", "|---|---|---|",
        "| openapi | `contracts/openapi.yaml` | built-in |", "| schema | `contracts/schema.sql` | built-in |",
        "| events | `contracts/events.md` | built-in |", "| errors | `contracts/errors.yaml` | built-in |",
        "| permissions | `contracts/permissions.yaml` | built-in |", "| config | `contracts/config.yaml` | built-in |",
        "| classification | `contracts/data-classification.yaml` | built-in |",
        "| dependencies | `contracts/dependencies/*.yaml` | built-in |",
        "| fixtures | `contracts/fixtures/**` | built-in |",
    ]


def test_prd_md_index_sections():
    """@prd T-298.3"""
    text = TPL("prd.md")
    got = {
        s: [ln for ln in SECTION(text, s) if ln.strip()]
        for s in ("11. Requirement index", "12. Assumptions index", "13. Open questions", "14. Changelog")
    }
    assert got == tok({
        "11. Requirement index": ["| ID | Title | Status | File | Since |", "|---|---|---|---|---|"],
        "12. Assumptions index": ["| ID | Assumption | Status |", "|---|---|---|"],
        "13. Open questions": ["- Q-01 %NC%: what is the first question to settle with the owner]"],
        "14. Changelog": ["| Version | Date | Change | IDs |", "|---|---|---|---|",
                          "| 0.1.0 | %LB%date%RB% | Draft started | none |"],
    })


def _bullets_outside_html_comments(lines: list[str]) -> list[str]:
    out = []
    inside = False
    for ln in lines:
        if not inside and ln.startswith("- "):
            out.append(ln)
        pos = 0
        while True:
            if inside:
                j = ln.find("-->", pos)
                if j < 0:
                    break
                inside, pos = False, j + 3
            else:
                j = ln.find("<!--", pos)
                if j < 0:
                    break
                inside, pos = True, j + 4
    return out


def test_prd_md_metadata_bullets():
    """@prd T-298.4"""
    got = _bullets_outside_html_comments(SECTION(TPL("prd.md"), "1. Metadata & stack"))
    labels = ["- Language: ", "- Framework: ", "- Database: ", "- Hosting: ", "- Repository: ", "- Not used: "]
    assert len(got) == 6, got
    for ln, label in zip(got, labels):
        assert ln.startswith(label), (ln, label)
        assert ln[len(label):].startswith(tok("%NC%: ")), ln
    for ln in got:
        for item in ["re:^- Pack:", "re:^- Output language:", "re:^- Not applicable:"]:
            assert lacks(ln, item), (ln, item)


def test_testing_md_levels():
    """@prd T-299.1"""
    rows = [cells(ln) for ln in SECTION(TPL("testing.md"), "Levels") if ln.startswith("|")]
    assert rows[0] == ["Level", "Harness command", "Environment", "Gate"]
    data = rows[2:]
    assert [[r[0], r[3]] for r in data] == [
        ["unit", "build"], ["integration", "build"], ["component", "build"], ["system", "deploy"],
        ["e2e", "deploy"], ["acceptance", "deploy"], ["smoke", "deploy"],
    ]
    nc = tok("%NC%: ")
    for r in data:
        assert r[1].startswith(nc), r
        if r[0] == "smoke":
            assert r[2] == "production", r
        else:
            assert r[2].startswith(nc), r


def test_testing_md_harness_slots():
    """@prd T-299.2"""
    got = [ln for ln in SECTION(TPL("testing.md"), "Harness") if ln.startswith("- **")]
    want = tok([
        "- **Lifecycle.** %NC%:", "- **Environment switch.** %NC%:", "- **Database access.** %NC%:",
        "- **Tools on the runner.** %NC%:", "- **Clean state.** %NC%:", "- **Persistent environments.** %NC%:",
        "- **Layout.** %NC%:", "- **HTTP requests.** %NC%:", "- **Fixtures.** %NC%:",
        "- **Browser identity.** %NC%:", "- **Assertions.** %NC%:", "- **Waits.** %NC%:", "- **Effects.** %NC%:",
        "- **Leaks.** %NC%:", "- **Acceptance.** %NC%:",
    ])
    assert len(got) == len(want), got
    for ln, prefix in zip(got, want):
        assert ln.startswith(prefix), (ln, prefix)
    layout = [ln for ln in got if ln.startswith("- **Layout.**")]
    assert len(layout) == 1
    assert layout[0].endswith(tok("Test roots: %NC%: the test directories, each in backticks]")), layout[0]


def test_testing_md_other_tables():
    """@prd T-299.3"""
    text = TPL("testing.md")
    assert H2(text) == ["Levels", "Harness", "Environments", "Leak checks", "Fixtures", "Sign-offs"]
    nc = tok("%NC%: ")

    def rows(h):
        return [cells(ln) for ln in SECTION(text, h) if ln.startswith("|")]

    env = rows("Environments")
    assert env[0] == ["Environment", "Purpose", "Access", "Base URL", "Database", "Logs"]
    assert len(env[2:]) == 2, env
    assert env[2][0].startswith(nc), env[2]
    assert env[3][0] == "production", env[3]

    leaks = rows("Leak checks")
    assert leaks[0] == ["Sink", "Read from", "Scanned for"]
    assert [r[0] for r in leaks[2:]] == ["application logs", "error bodies"]

    fixtures = rows("Fixtures")
    assert fixtures[0] == ["Fixture", "Creates", "Load", "Teardown"]
    assert len(fixtures[2:]) == 1, fixtures
    for c in fixtures[2]:
        assert c.startswith(nc), fixtures[2]

    signoffs = rows("Sign-offs")
    assert signoffs[0] == ["T-id", "Owner", "Date", "Result"]
    assert len(signoffs[2:]) == 0, signoffs


def test_operations_md_environments():
    """@prd T-300.1"""
    text = TPL("operations.md")
    assert H2(text) == ["Environments", "Runbook", "Secrets"]
    rows = [cells(ln) for ln in SECTION(text, "Environments") if ln.startswith("|")]
    assert rows[0] == ["Environment", "URL", "Production"]
    want = [["starts with %NC%: ", "starts with %NC%: ", "no"], ["production", "starts with %NC%: ", "yes"]]
    data = rows[2:]
    assert len(data) == len(want), data
    for got_row, want_row in zip(data, want):
        assert len(got_row) == len(want_row), got_row
        for got, w in zip(got_row, want_row):
            if w.startswith("starts with "):
                assert got.startswith(tok(w[len("starts with "):])), (got, w)
            else:
                assert got == w, (got, w)


def test_operations_md_runbook():
    """@prd T-300.2"""
    text = TPL("operations.md")
    want = {
        14: {"starts_with": "1. %NC%: ", "holds": ["(actor: agent) (env: %NC%: "]},
        15: {"starts_with": "   Run: %NC%: "},
        16: {"starts_with": "   Check: %NC%: "},
        17: {"starts_with": "   Rollback: %NC%: "},
        18: {"starts_with": "2. %NC%: ", "holds": ["(actor: agent) (env: %NC%: "]},
        19: {"equals": "   Run: tests system"},
        20: {"starts_with": "3. %NC%: ", "ends_with": "(actor: human) (env: production)"},
        21: {"starts_with": "   Do: %NC%: "},
        22: {"starts_with": "   Check: %NC%: "},
        26: {"starts_with": "- %NC%: "},
    }
    for n, checks in want.items():
        ln = line(text, n)
        checks = tok(checks)
        if "equals" in checks:
            assert ln == checks["equals"], (n, ln)
        if "starts_with" in checks:
            assert ln.startswith(checks["starts_with"]), (n, ln)
        if "ends_with" in checks:
            assert ln.endswith(checks["ends_with"]), (n, ln)
        for h in checks.get("holds", []):
            assert h in ln, (n, ln, h)


def test_errors_md_empty_ledger():
    """@prd T-301.1"""
    text = TPL("errors.md")
    assert line(text, 4) == "# Error ledger"
    assert line(text, 6) == "No entries yet. Add `### E-001 <title>` when the first error is diagnosed."
    assert lacks(text, "re:(?m)^### E-")


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_errors_md_entry_line_order():
    """@prd T-301.2 known-failing E-100"""
    # line 2, every parenthesized part (a space, `(`, the text and `)`) removed
    ln = re.sub(r" \([^)]*\)", "", line(TPL("errors.md"), 2))
    marker = "Entry lines in order: "
    assert ln.count(marker) == 1, f"line 2 holds {ln.count(marker)} copies of {marker!r}, not one: {ln!r}"
    rest = ln[ln.index(marker) + len(marker):]
    assert "." in rest, f"no '.' after {marker!r}: {rest!r}"
    got = rest[: rest.rindex(".")].split(", ")
    # symptom: the list read is exactly this one, with no Reopened, URL or Explanation
    if got == ["Detected", "Classification", "Confirmed", "Touches", "Evidence", "Diagnosis", "Resolution",
               "Recurrence of"]:
        raise KnownFailure(f"E-100: the list read is {got}")
    assert got == ["Detected", "Classification", "Reopened", "Confirmed", "Touches", "URL", "Evidence",
                   "Explanation", "Diagnosis", "Resolution", "Recurrence of"], got


def test_yaml_contracts():
    """@prd T-302.1"""
    got = {f: yaml.safe_load(TPL(f"contracts/{f}")) for f in
           ("errors.yaml", "config.yaml", "permissions.yaml", "data-classification.yaml", "openapi.yaml")}
    assert got == tok({
        "errors.yaml": {},
        "config.yaml": {"settings": {}},
        "permissions.yaml": {"roles": {}, "operations": {}},
        "data-classification.yaml": {"tables": {}, "masking": {
            "logs": "%NC%: what is never written to logs]",
            "errors": "%NC%: what error bodies may carry]",
            "fixtures": "%NC%: how fixtures avoid real personal data]",
        }},
        "openapi.yaml": {"openapi": "3.1.0", "info": {"title": "%NC%: API title]", "version": "0.1.0"},
                         "paths": {}},
    })


def test_schema_and_events():
    """@prd T-302.2"""
    schema = LINES(TPL("contracts/schema.sql"))
    assert len(schema) == 4, schema
    for ln in schema:
        assert ln.startswith("-- "), ln
    assert schema[3] == tok("-- %NC%: first table; COMMENT ON every table and column]")
    events_text = TPL("contracts/events.md")
    events = LINES(events_text)
    assert "# Events and jobs" in events
    assert len([ln for ln in events if tok("%NC%") in ln]) == 1, events
    assert lacks(events_text, "re:(?m)^### ")


def test_readmes():
    """@prd T-302.3"""
    deps = flat(TPL("contracts/dependencies/README.md"))
    for h in ["# Dependencies", "`sends`", "`expects`", "`auth`", "`limits`", "`mock`", "`failures`"]:
        assert h in deps, h
    fixtures = flat(TPL("contracts/fixtures/README.md"))
    for h in ["# Fixtures", "Data is synthetic only",
              "Every fixture is also listed in `testing.md` under Fixtures"]:
        assert h in fixtures, h


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_openapi_ids_comment():
    """@prd T-302.4 known-failing E-106"""
    ln = line(TPL("contracts/openapi.yaml"), 2)
    # symptom: line 2 holds "`x-prd-ids` (FR ids)" (the text between the double backticks, one space inside
    # them dropped), and it names no UJ, NFR or AC ids; every clause must hold.
    if "`x-prd-ids` (FR ids)" in ln and not any(w in ln for w in ("UJ", "NFR", "AC")):
        raise KnownFailure(f"E-106: line 2 reads {ln!r}")
    for h in ["x-prd-ids", "UJ", "FR", "NFR", "AC"]:
        assert h in ln, (h, ln)
    assert "(FR ids)" not in ln, ln


def test_features_core():
    """@prd T-303.1"""
    text = TPL("features/core.md")
    assert line(text, 3) == "# Core features"
    assert line(text, 5) == "<!--"
    assert line(text, 22) == "-->"
    assert line(text, 24) == tok(
        "%NC%: add `### UJ-01 title` and `### FR-001 title` blocks here, then list them in prd.md section 11]")
    for n, ln in enumerate(LINES(text), start=1):
        if not 5 <= n <= 22:
            assert not ln.startswith("### "), (n, ln)


def test_nfr_md():
    """@prd T-303.2"""
    text = TPL("nfr.md")
    nc = tok("%NC%: ")
    assert line(text, 3) == "# Non-functional requirements"
    assert line(text, 5).startswith(nc)
    assert line(text, 7) == "## Observability"
    assert line(text, 9).startswith(nc)
    assert line(text, 11) == "| Metric | Error code | Alert threshold |"
    assert line(text, 13) == tok("| %NC%: first metric] | %NC%: error code] | %NC%: threshold] |")


def test_test_cases_core():
    """@prd T-303.3"""
    text = TPL("test-cases/core.yaml")
    assert yaml.safe_load(text) == {}
    lines = LINES(text)
    assert lines[-1] == "{}"
    for ln in lines[:-1]:
        assert ln.startswith("#"), ln


def test_practices_md():
    """@prd T-303.4"""
    got = [ln for ln in LINES(TPL("practices.md"))[1:] if ln.strip()]
    assert got == [
        "# Practices", "## Sources", "| ID | Title | Location | Covers | Read | Decision |", "|---|---|---|---|---|---|",
        "## Practices", "| ID | Source | Object (glob) | Applies to | Practice |", "|---|---|---|---|---|",
    ]


def test_first_lines_name_sections():
    """@prd T-304.1"""
    want = {
        "contracts/config.yaml": 'references/prd-format.md, "Contract YAML shapes"',
        "contracts/data-classification.yaml": 'references/prd-format.md, "Contract YAML shapes"',
        "contracts/errors.yaml": 'references/prd-format.md, "Contract YAML shapes"',
        "contracts/permissions.yaml": 'references/prd-format.md, "Contract YAML shapes"',
        "contracts/dependencies/README.md": 'references/prd-format.md, "Contract YAML shapes"',
        "contracts/events.md": 'references/prd-format.md, "Contract YAML shapes"',
        "contracts/openapi.yaml": 'references/contract-types.md, "openapi"',
        "contracts/schema.sql": 'references/contract-types.md, "schema"',
        "contracts/fixtures/README.md": 'references/prd-format.md, "Test cases"',
        "test-cases/core.yaml": 'references/prd-format.md, "Test cases"',
        "errors.md": 'references/prd-format.md, "errors.md"',
        "features/core.md": 'references/prd-format.md, "Requirement blocks"',
        "nfr.md": 'references/prd-format.md, "Requirement blocks"',
        "operations.md": 'references/prd-format.md, "operations.md"',
        "practices.md": 'references/prd-format.md, "practices.md"',
        "testing.md": 'references/prd-format.md, "testing.md"',
    }
    for f, h in want.items():
        ln = line(TPL(f), 1)
        assert h in ln, (f, ln)
    ln = line(TPL("prd.md"), 11)
    assert 'references/prd-format.md, "prd.md sections"' in ln, ln


def test_named_sections_exist():
    """@prd T-304.2"""
    rx = re.compile(r'(prd-format|contract-types)\.md, "([^"]+)"')
    missing = []
    for p in template_files():
        for m in rx.finditer(p.read_text(encoding="utf-8")):
            name, section = m.group(1), m.group(2)
            if section not in H2(REF(f"{name}.md")):
                missing.append((p.relative_to(TEMPLATES).as_posix(), name, section))
    assert missing == []
