"""prd-grammar: the PRD folder template's files (test-cases/prd-grammar.yaml, FR-295, FR-296, FR-298 to FR-304)."""

from __future__ import annotations

import re

import pytest
import yaml

from prd_grammar_support import (
    LINES,
    REF,
    SLOT,
    TEMPLATES,
    TPL,
    KnownFailure,
    check_known,
    findall,
    first_lines,
    git_ls_files,
    holds,
    holds_flat,
    holds_in_order,
    lacks,
    last_lines,
    line_count,
    lines_in_order,
    parsed,
    prefix_block,
    read_text,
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
    first_lines(TPL("prd.md"), tok([
        "---", "format: 1", "prd: %LB%project%RB%", "version: 0.1.0", "status: Draft",
        "owner: %LB%owner%RB%", "updated: %LB%date%RB%", "sql-dialect: %LB%sql_dialect%RB%", "---",
    ]))


def test_template_slots():
    """@prd T-296.2"""
    files = template_files()
    rels = [p.relative_to(TEMPLATES).as_posix() for p in files]
    assert "prd.md" in rels, rels
    want_prd = tok(["%LB%project%RB%", "%LB%owner%RB%", "%LB%date%RB%", "%LB%sql_dialect%RB%",
                    "%LB%project%RB%", "%LB%date%RB%"])
    got = {rel: re.findall(SLOT, read_text(p), re.MULTILINE) for rel, p in zip(rels, files)}
    want = {rel: (want_prd if rel == "prd.md" else []) for rel in rels}
    assert got == want


def test_prd_md_headings():
    """@prd T-298.1"""
    lines_in_order(TPL("prd.md"), [
        "## 1. Metadata & stack", "## 2. Summary & goals", "## 3. Glossary", "## 4. Architecture",
        "## 5. Standards registry", "## 6. Skills registry", "## 7. Contract types", "## 8. Adoption map",
        "## 9. Versioning", "## 10. Design & UI", "## 11. Requirement index", "## 12. Assumptions index",
        "## 13. Open questions", "## 14. Changelog",
    ])


def test_prd_md_contract_types_table():
    """@prd T-298.2"""
    prefix_block(TPL("prd.md"), [
        "## 7. Contract types", "", "| Type | Files (glob) | Validator |", "|---|---|---|",
        "| openapi | `contracts/openapi.yaml` | built-in |", "| schema | `contracts/schema.sql` | built-in |",
        "| events | `contracts/events.md` | built-in |", "| errors | `contracts/errors.yaml` | built-in |",
        "| permissions | `contracts/permissions.yaml` | built-in |", "| config | `contracts/config.yaml` | built-in |",
        "| classification | `contracts/data-classification.yaml` | built-in |",
        "| dependencies | `contracts/dependencies/*.yaml` | built-in |",
        "| fixtures | `contracts/fixtures/**` | built-in |", "",
    ])


def test_prd_md_index_sections():
    """@prd T-298.3"""
    last_lines(TPL("prd.md"), tok([
        "## 11. Requirement index", "", "| ID | Title | Status | File | Since |", "|---|---|---|---|---|", "",
        "## 12. Assumptions index", "", "| ID | Assumption | Status |", "|---|---|---|", "",
        "## 13. Open questions", "", "- Q-01 %NC%: what is the first question to settle with the owner]", "",
        "## 14. Changelog", "", "| Version | Date | Change | IDs |", "|---|---|---|---|",
        "| 0.1.0 | %LB%date%RB% | Draft started | none |",
    ]))


def test_prd_md_metadata_bullets():
    """@prd T-298.4"""
    text = TPL("prd.md")
    prefix_block(text, tok([
        "## 1. Metadata & stack", "", "- Language: %NC%: ", "- Framework: %NC%: ", "- Database: %NC%: ",
        "- Hosting: %NC%: ", "- Repository: %NC%: ", "- Not used: %NC%: ", "<!--",
    ]))
    lacks(text, ["re:^- Pack:", "re:^- Output language:", "re:^- Not applicable:"])


def test_testing_md_levels():
    """@prd T-299.1"""
    prefix_block(TPL("testing.md"), tok([
        "## Levels", "", "| Level | Harness command | Environment | Gate |", "|---|---|---|---|",
        "| unit | %NC%: unit harness command] | %NC%: environment] | build |",
        "| integration | %NC%: integration harness command] | %NC%: environment] | build |",
        "| component | %NC%: component harness command] | %NC%: environment] | build |",
        "| system | %NC%: system harness command] | %NC%: environment] | deploy |",
        "| e2e | %NC%: e2e harness command] | %NC%: environment] | deploy |",
        "| acceptance | %NC%: acceptance harness command] | %NC%: environment] | deploy |",
        "| smoke | %NC%: smoke harness command] | production | deploy |", "",
    ]))


def test_testing_md_harness_slots():
    """@prd T-299.2"""
    text = TPL("testing.md")
    prefix_block(text, tok([
        "", "- **Lifecycle.** %NC%:", "- **Environment switch.** %NC%:", "- **Database access.** %NC%:",
        "- **Tools on the runner.** %NC%:", "- **Clean state.** %NC%:", "- **Persistent environments.** %NC%:",
        "- **Layout.** %NC%:", "- **HTTP requests.** %NC%:", "- **Fixtures.** %NC%:",
        "- **Browser identity.** %NC%:", "- **Assertions.** %NC%:", "- **Waits.** %NC%:", "- **Effects.** %NC%:",
        "- **Leaks.** %NC%:", "- **Acceptance.** %NC%:", "",
    ]))
    holds(text, tok(["Test roots: %NC%: the test directories, each in backticks]"]))


def test_testing_md_other_tables():
    """@prd T-299.3"""
    text = TPL("testing.md")
    prefix_block(text, tok([
        "## Environments", "", "| Environment | Purpose | Access | Base URL | Database | Logs |",
        "|---|---|---|---|---|---|", "| %NC%: first environment]", "| production |", "",
        "## Leak checks", "", "| Sink | Read from | Scanned for |", "|---|---|---|", "| application logs |",
        "| error bodies |", "", "## Fixtures", "", "| Fixture | Creates | Load | Teardown |", "|---|---|---|---|",
        "| %NC%: first fixture name, a path under contracts/fixtures/ without extension]", "",
        "## Sign-offs", "", "| T-id | Owner | Date | Result |", "|---|---|---|---|",
    ]))
    last_lines(text, ["", "| T-id | Owner | Date | Result |", "|---|---|---|---|"])


def test_operations_md_environments():
    """@prd T-300.1"""
    text = TPL("operations.md")
    lines_in_order(text, ["## Environments", "## Runbook", "## Secrets"])
    prefix_block(text, tok([
        "## Environments", "", "| Environment | URL | Production |", "|---|---|---|",
        "| %NC%: first environment] | %NC%: URL] | no |", "| production | %NC%: production URL] | yes |", "",
    ]))


def test_operations_md_runbook():
    """@prd T-300.2"""
    text = TPL("operations.md")
    prefix_block(text, tok([
        "## Runbook", "",
        "1. %NC%: deploy step title] (actor: agent) (env: %NC%: first environment])",
        "   Run: %NC%: the deploy command, one backticked command]",
        "   Check: %NC%: a backticked health command, then prints `<text>`]",
        "   Rollback: %NC%: the previous-version command, one backticked command]",
        "2. %NC%: system tests step title] (actor: agent) (env: %NC%: first environment])",
        "   Run: tests system",
        "3. %NC%: approval step title] (actor: human) (env: production)",
        "   Do: %NC%: what the owner reads and replies]",
        "   Check: %NC%: what the reply must say]", "",
    ]))
    last_lines(text, tok(["## Secrets", "", "- %NC%: secret names and where each is stored; never the values]"]))


def test_errors_md_empty_ledger():
    """@prd T-301.1"""
    text = TPL("errors.md")
    lines_in_order(text, [
        "# Error ledger", "No entries yet. Add `### E-001 <title>` when the first error is diagnosed.",
    ])
    lacks(text, ["re:^### E-"])


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_errors_md_entry_line_order():
    """@prd T-301.2 known-failing E-100"""
    text = TPL("errors.md")
    # symptom: the file holds `Classification, Confirmed, Touches`
    symptom = ["Classification, Confirmed, Touches" in text]
    check_known(lambda: holds_in_order(text, [
        "Detected", "Classification", "Reopened", "Confirmed", "Touches", "URL", "Evidence", "Explanation",
        "Diagnosis", "Resolution", "Recurrence of",
    ]), symptom, "E-100")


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
    schema = TPL("contracts/schema.sql")
    prefix_block(schema, tok(["-- ", "-- ", "-- ", "-- %NC%: first table; COMMENT ON every table and column]"]))
    line_count(schema, 4)
    events = TPL("contracts/events.md")
    lines_in_order(events, tok([
        "# Events and jobs",
        "%NC%: add `### <name>` per event or job, with Trigger, Payload, Delivery, Retries and Failure lines]",
    ]))
    lacks(events, ["re:^### "])


def test_readmes():
    """@prd T-302.3"""
    holds_flat(TPL("contracts/dependencies/README.md"),
               ["# Dependencies", "`sends`", "`expects`", "`auth`", "`limits`", "`mock`", "`failures`"])
    holds_flat(TPL("contracts/fixtures/README.md"),
               ["# Fixtures", "Data is synthetic only", "Every fixture is also listed in `testing.md` under Fixtures"])


@pytest.mark.xfail(strict=True, raises=KnownFailure)
def test_openapi_ids_comment():
    """@prd T-302.4 known-failing E-106"""
    text = TPL("contracts/openapi.yaml")
    # symptom: the file holds `` `x-prd-ids` (FR ids) `` (one space just inside the double backticks dropped)
    symptom = ["`x-prd-ids` (FR ids)" in text]

    def expect():
        holds(text, ["`x-prd-ids`", "UJ", "NFR", "AC"])
        lacks(text, ["`x-prd-ids` (FR ids)"])

    check_known(expect, symptom, "E-106")


def test_features_core():
    """@prd T-303.1"""
    text = TPL("features/core.md")
    lines_in_order(text, tok([
        "# Core features",
        "%NC%: add `### UJ-01 title` and `### FR-001 title` blocks here, then list them in prd.md section 11]",
    ]))
    findall(text, r"^### .*$", ["### FR-001 <title>"])


def test_nfr_md():
    """@prd T-303.2"""
    prefix_block(TPL("nfr.md"), tok([
        "# Non-functional requirements", "",
        "%NC%: add `### NFR-nnn <title>` blocks, each with a measurable bound, a unit and a test]", "",
        "## Observability", "", "%NC%: log fields on every line, and what must never be logged]", "",
        "| Metric | Error code | Alert threshold |", "|---|---|---|",
        "| %NC%: first metric] | %NC%: error code] | %NC%: threshold] |",
    ]))


def test_test_cases_core():
    """@prd T-303.3"""
    text = TPL("test-cases/core.yaml")
    parsed(text, {})
    findall(text, r"^(?!#).+$", ["{}"])


def test_practices_md():
    """@prd T-303.4"""
    last_lines(TPL("practices.md"), [
        "# Practices", "", "## Sources", "", "| ID | Title | Location | Covers | Read | Decision |",
        "|---|---|---|---|---|---|", "", "## Practices", "", "| ID | Source | Object (glob) | Applies to | Practice |",
        "|---|---|---|---|---|",
    ])


def test_first_lines_name_sections():
    """@prd T-304.1"""
    fmt = "references/prd-format.md, "
    want = {
        "contracts/config.yaml": fmt + '"Contract YAML shapes"',
        "contracts/data-classification.yaml": fmt + '"Contract YAML shapes"',
        "contracts/errors.yaml": fmt + '"Contract YAML shapes"',
        "contracts/permissions.yaml": fmt + '"Contract YAML shapes"',
        "contracts/dependencies/README.md": fmt + '"Contract YAML shapes"',
        "contracts/events.md": fmt + '"Contract YAML shapes"',
        "contracts/openapi.yaml": 'references/contract-types.md, "openapi"',
        "contracts/schema.sql": 'references/contract-types.md, "schema"',
        "contracts/fixtures/README.md": fmt + '"Test cases"',
        "test-cases/core.yaml": fmt + '"Test cases"',
        "errors.md": fmt + '"errors.md"',
        "features/core.md": fmt + '"Requirement blocks"',
        "nfr.md": fmt + '"Requirement blocks"',
        "operations.md": fmt + '"operations.md"',
        "practices.md": fmt + '"practices.md"',
        "testing.md": fmt + '"testing.md"',
        "prd.md": fmt + '"prd.md sections"',
    }
    missing = [(f, s) for f, s in want.items() if s not in TPL(f)]
    assert missing == [], f"files that do not hold their string: {missing!r}"


def test_named_sections_exist():
    """@prd T-304.2"""
    rx = re.compile(r'(prd-format|contract-types)\.md, "([^"]+)"')
    missing = []
    for p in template_files():
        for m in rx.finditer(read_text(p)):
            name, section = m.group(1), m.group(2)
            if f"## {section}" not in LINES(REF(f"{name}.md")):
                missing.append((p.relative_to(TEMPLATES).as_posix(), name, section))
    assert missing == [], f"named sections that are no whole `## <section>` line: {missing!r}"
