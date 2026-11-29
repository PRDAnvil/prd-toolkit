"""site-docs FR-317: the Settings and Error codes pages render config.yaml and errors.yaml."""

from __future__ import annotations

import pytest

from site_docs_support import (  # noqa: F401  (site_case is a fixture)
    body,
    case_setup,
    check,
    site_case,
)

_CONFIG = (
    "settings:\n"
    "  ALPHA:\n"
    "    type: string\n"
    "    default: unset\n"
    '    environments: {local: unset, production: "1"}\n'
    '    owner: "Sam <owner> | team"\n'
    "  BETA:\n"
    "    type: integer\n"
)


@pytest.mark.parametrize(
    "site_case",
    case_setup("DC", "DR", replace={"docs/prd/prd-toolkit/contracts/config.yaml": _CONFIG}),
    indirect=True,
)
def test_settings_table(site_case):
    """@prd T-317.1"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body(site_case.docs, "reference/settings.md").split("\n") == [
        "| Setting | Type | Default | Environments | Owner |",
        "|---|---|---|---|---|",
        "| `ALPHA` | string | unset | local: unset, production: 1 | Sam &lt;owner> \\| team |",
        "| `BETA` | integer |  |  |  |",
    ]


@pytest.mark.parametrize(
    "site_case",
    case_setup("DC", "DR", replace={"docs/prd/prd-toolkit/contracts/errors.yaml": "# no codes\n{}\n"}),
    indirect=True,
)
def test_no_error_codes_sentence(site_case):
    """@prd T-317.2"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body(site_case.docs, "reference/error-codes.md") == (
        "prd-toolkit defines no error codes: every script reports a failure as an exit code and a line on stderr, "
        "which the [CLI reference](../cli/) lists for each script."
    )


_ERRORS = (
    'IMPORT_DUPLICATE: {meaning: "a row\'s key exists", when: an import, status: 409, message: "duplicate <key>", '
    "log_level: warn, retryable: false, metric: import_duplicate_total}\n"
    "IMPORT_EMPTY: {meaning: the file is empty, status: 422}\n"
)


@pytest.mark.parametrize(
    "site_case",
    case_setup("DC", "DR", replace={"docs/prd/prd-toolkit/contracts/errors.yaml": _ERRORS}),
    indirect=True,
)
def test_error_codes_table(site_case):
    """@prd T-317.3"""
    r = site_case.run("python <tmp>/repo/scripts/site_docs.py --site <tmp>/site")
    check(r, exit=0)
    assert body(site_case.docs, "reference/error-codes.md").split("\n") == [
        "| Code | Meaning | When | Status | Message | Log level | Retryable | Metric |",
        "|---|---|---|---|---|---|---|---|",
        "| `IMPORT_DUPLICATE` | a row's key exists | an import | 409 | duplicate &lt;key> | warn | False "
        "| import_duplicate_total |",
        "| `IMPORT_EMPTY` | the file is empty |  | 422 |  |  |  |  |",
    ]
