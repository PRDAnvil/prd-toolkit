"""links: the lint rules links-format, upstream-refs, snapshot-cited and change-sets
(test-cases/links.yaml, FR-460 to FR-463)."""
import shutil

import pytest

from links_support import KnownFailure, expect, given, ws  # noqa: F401  (ws is the fixture)

BAD_LOCATION = "location must be a backticked path or a backticked <git URL>#<folder>"


def _dash_line(n, text):
    def step(w):
        w.set_line(w.dash / "links.md", n, text)
    step.__name__ = f"dash_line_{n}"
    return step


def _notes(text):
    def step(w):
        w.write(w.dash / "notes.md", [text])
    step.__name__ = "notes"
    return step


def _append_case(lines):
    def step(w):
        w.append(w.dash / "test-cases" / "import.yaml", lines)
    step.__name__ = "append_case"
    return step


def _lint_dash(ws):
    return ws.run("LINT DASH", ws.dash)


# -- FR-460 --

@given("LU", "LD", "LS", "LL", "LY", _dash_line(1, "# Link map"),
       _dash_line(5, "| Upstream | Location | Version | Commit |"))
def test_links_format_headings(ws):
    """@prd T-460.1"""
    expect(ws, _lint_dash(ws), exit=1,
           stdout_contains_line='links.md:0: links-format: links.md: missing heading "# Links"',
           stdout_contains="links-format: links.md:5: Upstreams header must be "
                           "| Upstream | Location | Version | Commit | Needs |")


@given("LU", "LD", "LS", "LL", "LY", _dash_line(7, "| orders | ../up |  |  | soon |"))
def test_links_format_location_and_needs(ws):
    """@prd T-460.2"""
    expect(ws, _lint_dash(ws), exit=1, stdout_contains=[
        "links.md:7: links-format: " + BAD_LOCATION,
        "links.md:7: links-format: needs 'soon' must be verified or live in <env>",
    ])


@given("LU", "LD", "LS", "LL", "LY", _dash_line(7, "| orders | `../up` | 1.0 | xyz | verified |"))
def test_links_format_version_and_commit(ws):
    """@prd T-460.3"""
    expect(ws, _lint_dash(ws), exit=1, stdout_contains=[
        "links.md:7: links-format: version '1.0' must be X.Y.Z",
        "links.md:7: links-format: commit 'xyz' must be 7-40 hex digits",
    ])


@given("LU", "LD", "LS", "LL", "LY", _dash_line(7, "| orders | `../up` | 1.0.0 |  | verified |"))
def test_links_format_version_without_commit(ws):
    """@prd T-460.4"""
    expect(ws, _lint_dash(ws), exit=1,
           stdout_contains_line="links.md:7: links-format: version and commit are both set or both empty")


@given("LU", "LD", "LS", "LL", "LY",
       lambda w: w.insert_after_n(w.dash / "links.md", 7, ["| orders | `../up` |  |  |  |",
                                                            "| Billing | `../b` |  |  |  |"]))
def test_links_format_upstream_names(ws):
    """@prd T-460.5"""
    expect(ws, _lint_dash(ws), exit=1,
           stdout_contains_line="links.md:8: links-format: upstream 'orders' appears twice",
           stdout_contains="links.md:9: links-format: upstream 'Billing' is not a PRD slug")


@given("LU", "LD", "LS", "LL", lambda w: w.set_line(w.uord / "links.md", 12, "| dash | ../down |"))
def test_links_format_consumer_location(ws):
    """@prd T-460.6"""
    expect(ws, ws.run("LINT UORD", ws.uord), exit=1,
           stdout_contains_line="links.md:12: links-format: " + BAD_LOCATION)


@given("LU", "LD")
def test_links_format_no_links_md(ws):
    """@prd T-460.7"""
    expect(ws, _lint_dash(ws), stdout_not_contains="links-format")


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="E-141")
@given("LU", "LD", "LS", "LL",
       lambda w: w.insert_after_n(w.uord / "links.md", 12, ["| dash | `../down` |", "| Billing | `../b` |"]))
def test_links_format_consumer_names(ws):
    """@prd T-460.8 known-failing E-141"""
    r = ws.run("LINT UORD", ws.uord)
    if not any("consumer '" in line for line in r.stdout.splitlines()):
        raise KnownFailure("no stdout line contains `consumer '`")
    expect(ws, r, exit=1, stdout_contains=[
        "links.md:13: links-format: consumer 'dash' appears twice",
        "links.md:14: links-format: consumer 'Billing' is not a PRD slug",
    ])


# -- FR-461 --

@given("LU", "LD", "LS", "LL", "LY", _append_case(["T-099.1:", "  ac: AC-001.1", "  target: component:orders/x"]))
def test_upstream_refs_kind_does_not_cross(ws):
    """@prd T-461.1"""
    expect(ws, _lint_dash(ws), exit=1,
           stdout_contains="upstream-refs: T-099.1: target component:orders/x: kind 'component' does not cross "
                           "repositories")


@given("LU", "LD", "LS", "LL", "LY",
       _append_case(["T-099.2:", "  ac: AC-001.1", "  target: table:billing/invoices"]))
def test_upstream_refs_no_row(ws):
    """@prd T-461.2"""
    expect(ws, _lint_dash(ws), exit=1,
           stdout_contains="upstream-refs: T-099.2: target table:billing/invoices names no Upstreams row 'billing'")


@given("LU", "LD", "LS", "LL", "LY", _notes("Reads `orders/orders.total`."))
def test_upstream_refs_no_column(ws):
    """@prd T-461.3"""
    expect(ws, _lint_dash(ws), exit=1, stdout_contains_line=(
        "notes.md:1: upstream-refs: `orders/orders.total`: no column 'total' in table orders in the orders snapshot"))


@given("LU", "LD", "LS", "LL", "LY", _notes("Reads `orders/orders.amount` and `orders/payments.id`."))
def test_upstream_refs_no_table(ws):
    """@prd T-461.4"""
    expect(ws, _lint_dash(ws), exit=1, stdout_contains_line=(
        "notes.md:1: upstream-refs: `orders/payments.id`: no table 'payments' in the orders snapshot"))


# -- FR-462 --

@given("LU", "LD", "LS", "LL", "LY", lambda w: w.write(
    w.dash / "contracts" / "upstream" / "billing" / "schema.sql",
    ["-- Snapshot of billing 1.0.0 at abcdef1, written by prd_links.py sync. Do not edit.",
     "CREATE TABLE invoices (id INT);"]))
def test_snapshot_cited_folder_without_row(ws):
    """@prd T-462.1"""
    expect(ws, _lint_dash(ws), exit=1, stdout_contains_line=(
        "contracts/upstream/billing:0: snapshot-cited: contracts/upstream/billing/: no Upstreams row 'billing'"))


@given("LU", "LD", "LS", "LL", "LY",
       lambda w: w.delete_line_n(w.dash / "contracts" / "upstream" / "orders" / "schema.sql", 1))
def test_snapshot_cited_no_header(ws):
    """@prd T-462.2"""
    expect(ws, _lint_dash(ws), exit=1, stdout_contains_line=(
        "contracts/upstream/orders/schema.sql:0: snapshot-cited: contracts/upstream/orders/schema.sql: "
        "no snapshot header line"))


@given("LU", "LD", "LS", "LL", "LY", _notes("Reads nothing."))
def test_snapshot_cited_item_cited_nowhere(ws):
    """@prd T-462.3"""
    expect(ws, _lint_dash(ws), exit=1, stdout_contains_line=(
        "contracts/upstream/orders/schema.sql:0: snapshot-cited: contracts/upstream/orders/schema.sql: "
        "table orders is cited nowhere"))


@given("LU", "LD", "LS", "LL", "LY", _notes("Reads nothing."))
def test_snapshot_cited_row_cited_nowhere(ws):
    """@prd T-462.4"""
    expect(ws, _lint_dash(ws), exit=1,
           stdout_contains_line="links.md:7: snapshot-cited: Upstreams row 'orders' is cited nowhere")


# -- FR-463 --

@given("LU", "LD", "LS", "LL", "LC", lambda w: w.delete_line_n(w.rec, 11, expect="## Log"))
def test_change_sets_no_log(ws):
    """@prd T-463.1"""
    expect(ws, _lint_dash(ws), exit=1,
           stdout_contains_line="changes/CS-001.md:1: change-sets: CS-001: no ## Log section")


@given("LU", "LD", "LS", "LL", "LC", lambda w: w.set_line(w.rec, 4, "Status: paused"))
def test_change_sets_status_grammar(ws):
    """@prd T-463.2"""
    expect(ws, _lint_dash(ws), exit=1,
           stdout_contains_line="changes/CS-001.md:4: change-sets: CS-001: status 'paused' is outside the grammar")


@given("LU", "LD", "LS", "LL", "LC", lambda w: w.line_ends(w.rec, 9, "| verified | done |", "| verified | proposed |"))
def test_change_sets_state_grammar(ws):
    """@prd T-463.3"""
    expect(ws, _lint_dash(ws), exit=1, stdout_contains_line=(
        "changes/CS-001.md:9: change-sets: CS-001: row dash: state 'done' is outside the grammar"))


@given("LU", "LD", "LS", "LL", "LC", lambda w: w.line_starts(w.rec, 8, "| 3 | orders |", "| 1 | orders |"))
def test_change_sets_order(ws):
    """@prd T-463.4"""
    expect(ws, _lint_dash(ws), exit=1,
           stdout_contains_line="changes/CS-001.md:8: change-sets: CS-001: Order must be 1, 2, … in table order")


@given("LU", "LD", "LS", "LL", "LC", lambda w: w.set_line(w.rec, 4, "Status: done"))
def test_change_sets_done_rows_short_of_target(ws):
    """@prd T-463.5"""
    expect(ws, _lint_dash(ws), exit=1, stdout_contains=[
        "changes/CS-001.md:8: change-sets: CS-001: Status done, but row orders is proposed, not its target verified",
        "changes/CS-001.md:9: change-sets: CS-001: Status done, but row dash is proposed, not its target verified",
    ])


@given("LU", "LD", "LS", "LL", "LC", lambda w: w.set_line(w.rec, 4, "Status: paused"),
       lambda w: (w.dash / "links.md").unlink())
def test_change_sets_no_links_md(ws):
    """@prd T-463.6"""
    expect(ws, _lint_dash(ws), stdout_not_contains="change-sets")


@given("LU", "LD", "LS", "LL", "LC", lambda w: shutil.copyfile(w.rec, w.dash / "changes" / "CS-002.md"))
def test_change_sets_defined_twice(ws):
    """@prd T-463.7"""
    expect(ws, _lint_dash(ws), exit=1,
           stdout_contains_line="changes/CS-002.md:1: change-sets: CS-001 is defined twice")


def _done_live_rows(w):
    w.set_line(w.rec, 4, "Status: done")
    w.line_ends(w.rec, 8, "| live in production | live in staging |", "| verified | proposed |")
    w.line_ends(w.rec, 9, "| verified | verified |", "| verified | proposed |")


@pytest.mark.xfail(strict=True, raises=KnownFailure, reason="E-142")
@given("LU", "LD", "LS", "LL", "LC", _done_live_rows)
def test_change_sets_done_row_in_another_environment(ws):
    """@prd T-463.8 known-failing E-142"""
    r = _lint_dash(ws)
    if not any("row orders is live in staging" in line for line in r.stdout.splitlines()):
        raise KnownFailure("no stdout line contains `row orders is live in staging`")
    expect(ws, r, exit=1, stdout_contains_line=(
        "changes/CS-001.md:8: change-sets: CS-001: Status done, but row orders is live in staging, "
        "not its target live in production"), stdout_not_contains="row dash is")
