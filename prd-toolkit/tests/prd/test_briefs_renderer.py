"""Characterization tests of scope's call to a pack's renderer and its rewrite of the brief
(features/briefs.md FR-361; test-cases/briefs.yaml)."""
import json
from pathlib import Path

from briefs_support import (  # noqa: F401
    BP, P, R, assert_json_at, assert_keys_at, assert_refused, case_tmp, file_lines, given, one_json, run, tok,
)

SQL_F1 = "SELECT COUNT(*) FROM orders WHERE month = '2026-11'"


def _ok(res):
    assert res.exit == 0, res.stdout + res.stderr
    assert res.err == b"", res.stderr
    return res


@given("B0", "BP:drawn", "BK")
def test_renderer_call(case_tmp):
    """@prd T-361.1"""
    tmp = case_tmp
    _ok(run(tmp, "BRIEF scope docs/prd/orders reports", env={"BRIEF_STUB_LOG": "<tmp>/stub.json"}))
    log = json.loads((tmp / "stub.json").read_text(encoding="utf-8"))
    assert log["cwd"] == str(tmp), log
    argv = log["argv"]
    assert len(argv) == 6, argv
    assert argv[:5] == ["--prd", "docs/prd/orders", "--area", "reports", "--figures"], argv
    figures_file = Path(argv[5])
    if not figures_file.is_absolute():
        figures_file = tmp / figures_file
    assert not figures_file.resolve().is_relative_to(P(tmp).resolve()), argv[5]
    figures = log["figures"]
    assert isinstance(figures, list) and len(figures) == 2, figures
    assert figures[0] == {"id": "F1", "label": "Orders in November 2026", "value": 1234, "sql": SQL_F1,
                          "as-of": "2026-12-05T15:20:00Z", "source": "development data"}, figures[0]
    assert isinstance(figures[1], dict), figures[1]
    assert figures[1]["id"] == "F2", figures[1]
    assert figures[1]["as-of"] == "2026-12-05T15:20:00Z", figures[1]


@given("B0", "BP:drawn", "BK")
def test_renderer_object(case_tmp):
    """@prd T-361.2"""
    tmp = case_tmp
    doc_1 = one_json(_ok(run(tmp, "BRIEF scope docs/prd/orders reports")))
    doc_2 = one_json(_ok(run(tmp, "BRIEF scope docs/prd/orders reports", env={"BRIEF_STUB": "empty"})))
    assert_keys_at(doc_1, {"members.0.renderer": ["blocks", "figure_slots"]})
    assert_json_at(doc_1, {
        "members.0.pack.render": "python3 ${PACK}/render.py",
        "members.0.renderer.blocks.0.kind": "svg",
        "members.0.renderer.blocks.2": {"kind": "table", "title": "Detail", "columns": ["Order", "Store"],
                                        "rows": [["100000001", "Example Store"]], "placeholder": True},
        "members.0.renderer.blocks.3": {"kind": "markdown", "markdown": tok("Total: %LB%F1%RB%")},
        "members.0.renderer.figure_slots": [{"target": "total", "shape": "value", "note": "the month's total"}],
    })
    assert_json_at(doc_2, {"members.0.renderer": {"blocks": [], "figure_slots": []}})


@given("B0", "BP:drawn", "BK")
def test_renderer_failures(case_tmp):
    """@prd T-361.3"""
    tmp = case_tmp
    r_before = (tmp / R).read_bytes()
    prefix = "prd_brief: scope: pack drawn renderer failed for area reports: "
    for stub, reason in (
        ("fail", "exit 2"),
        ("notjson", "not a JSON object with blocks and figure_slots"),
        ("svg-href", "svg block 1 is not self-contained: external reference https://example.com/x.png"),
    ):
        res = run(tmp, "BRIEF scope docs/prd/orders reports", env={"BRIEF_STUB": stub})
        assert_refused(res, 2, prefix + reason + "\n")
        assert (tmp / R).read_bytes() == r_before, f"R changed after BRIEF_STUB={stub}"


@given("B0", "BP:drawn", "BK", "L 5: state: live", "L 6: made-from: {orders: 0.9.0}")
def test_rewrites_state_made_from_and_blocks(case_tmp):
    """@prd T-361.4"""
    tmp = case_tmp
    old = file_lines(tmp / R)
    _ok(run(tmp, "BRIEF scope docs/prd/orders reports"))
    new = file_lines(tmp / R)
    assert new[4] == "state: in-development", new[4]
    assert new[5] == "made-from: {orders: 1.0.0}", new[5]
    assert new[38] == "<!-- pack: drawn area=reports -->", new[38]
    for i in range(39):
        if i not in (4, 5):
            assert new[i] == old[i], f"line {i + 1}: {new[i]!r} != {old[i]!r}"
    assert old[39] == "<!-- /pack -->"
    close = new.index("<!-- /pack -->", 39)
    assert new[close + 1:] == old[40:]


@given("B0", "D 5")
def test_appends_missing_state(case_tmp):
    """@prd T-361.5"""
    tmp = case_tmp
    old = file_lines(tmp / R)
    _ok(run(tmp, "BRIEF scope docs/prd/orders reports"))
    new = file_lines(tmp / R)
    assert len(new) == 71, len(new)
    assert new[4] == "made-from: {orders: 1.0.0}", new[4]
    assert new[22] == "state: in-development", new[22]
    assert new[23] == "---", new[23]
    assert new[0:22] == old[0:22]
    assert new[24:71] == old[23:70]


@given("B0", "BP:drawn", "BK")
def test_block_lines(case_tmp):
    """@prd T-361.6"""
    tmp = case_tmp
    _ok(run(tmp, "BRIEF scope docs/prd/orders reports"))
    new = file_lines(tmp / R)
    close = new.index("<!-- /pack -->", 38)
    assert new[38:close + 1] == [tok(line) for line in [
        "<!-- pack: drawn area=reports -->",
        "**Layout**",
        "",
        '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"><rect width="10" height="10"/></svg>',
        "",
        "**Filters**",
        "",
        "| Filter | Starts as |",
        "|---|---|",
        "| Month | last month |",
        "",
        "**Detail** *(sample)*",
        "",
        "| Order | Store |",
        "|---|---|",
        "| 100000001 | Example Store |",
        "",
        "Total: %LB%F1%RB%",
        "<!-- /pack -->",
    ]]


def _bp_drawn_in_my_plug(tmp):
    """BP:drawn, with <tmp>/my plug (a space in it) in place of <tmp>/plug in every path it writes and in plugins.json."""
    BP(tmp, "drawn", plug="my plug")


@given("B0", _bp_drawn_in_my_plug, "BK")
def test_renderer_in_a_folder_with_a_space(case_tmp):
    """@prd T-361.7"""
    tmp = case_tmp
    res = _ok(run(tmp, "BRIEF scope docs/prd/orders reports", env={"BRIEF_STUB_LOG": "<tmp>/stub.json"}))
    assert_json_at(one_json(res), {"members.0.renderer.blocks.0.kind": "svg"})
    stub = tmp / "stub.json"
    assert stub.is_file(), "the renderer wrote no <tmp>/stub.json"
    argv = json.loads(stub.read_text(encoding="utf-8"))["argv"]
    assert argv[:4] == ["--prd", "docs/prd/orders", "--area", "reports"], argv
