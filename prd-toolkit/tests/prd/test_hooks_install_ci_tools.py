"""The setup commands of a standards job whose linter is a checked tool of a stack (AC-114.8).

Case: docs/prd/prd-toolkit/test-cases/hooks-install.yaml, T-114.16.
"""
from pathlib import Path

import yaml

from hooks_install_support import (
    GO_TOOLS,
    GOVET_JOB,
    N0E,
    ORDERS_REL,
    ROW,
    STACKS,
    STD,
    built,  # noqa: F401  (the fixture `given` parametrizes)
    given,
    hi_tmp,  # noqa: F401  (the fixture `built` uses)
    replace_line,
    run,
    yaml_at,
)


def checked_go(tmp: Path) -> None:
    N0E(tmp)
    STACKS(tmp)
    GO_TOOLS(tmp)
    replace_line(
        tmp / ORDERS_REL / "stacks" / "go.md",
        "- Tools: `go` 1.27 or later, `gofmt`",
        ["- Tools: `go version` 1.27 or later, `gofmt`"],
    )
    STD(tmp, [ROW("**/*.go", "`go vet -C go ./...` `files: none`")])


@given(checked_go)
def test_checked_tool_is_known_by_its_program(built):
    """@prd T-114.16"""
    r = run(built, built, "python HOOKS ci --github docs/prd/orders")
    assert r.exit == 0, r.stdout + r.stderr

    text = (built / ".github" / "workflows" / "prd-toolkit.yml").read_bytes().decode("utf-8")
    doc = yaml.safe_load(text)
    steps = yaml_at(doc, "jobs.standards-1.steps")
    assert len(steps) == 4, steps
    assert yaml_at(doc, "jobs.standards-1.steps.2.run") == "go version"
    assert yaml_at(doc, "jobs.standards-1.steps.3.run") == GOVET_JOB
