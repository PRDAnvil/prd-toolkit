"""The publish command line: arguments, folders it cannot load, --out, the summaries file and the write."""

import os
from pathlib import Path

import pytest

from publish_support import (  # noqa: F401  (tmp and built are fixtures)
    NOTE, P_REL, REPLACE, S0, WRITE, SetupError, assert_exit, assert_stderr, assert_stderr_contains,
    assert_stderr_first_line_starts, assert_stderr_single_line_starts, assert_stdout, assert_stdout_contains,
    assert_stdout_first_line, built, run, snapshot, steps, sub, tmp,
)


@steps(S0)
def test_publish_cli_usage_errors(built):
    """@prd T-464.1"""
    tmp = built
    before = snapshot(tmp / P_REL)
    runs = [
        run(tmp, "PUBLISH"),
        run(tmp, "PUBLISH render P"),
        run(tmp, "PUBLISH render --out <tmp>/a.html"),
        run(tmp, "PUBLISH show P --out <tmp>/a.html"),
    ]
    for r in runs:
        assert_exit(r, 2)
        assert_stdout(r, "")
        assert_stderr_first_line_starts(r, "usage: prd_publish.py")
    assert_stderr_contains(runs[0], "prd_publish.py: error: ")
    assert_stderr_contains(runs[1], ["prd_publish.py render: error: ", "--out"])
    assert_stderr_contains(runs[2], ["prd_publish.py render: error: ", "prd_dir"])
    assert_stderr_contains(runs[3], ["prd_publish.py: error: ", "show"])
    assert not (tmp / "a.html").exists()
    assert snapshot(tmp / P_REL) == before


@steps()
def test_publish_cli_help(built):
    """@prd T-464.2"""
    tmp = built
    before = snapshot(tmp)
    r1 = run(tmp, "PUBLISH --help")
    r2 = run(tmp, "PUBLISH render -h")
    for r in (r1, r2):
        assert_exit(r, 0)
        assert_stderr(r, "")
    assert_stdout_first_line(r1, "usage: prd_publish.py [-h] {render} ...")
    assert_stdout_contains(r2, ["usage: prd_publish.py render", "--out OUT", "--summaries JSON", "prd_dir"])
    assert snapshot(tmp) == before


def _t465_1_setup(tmp: Path) -> None:
    (tmp / "nowhere").mkdir()
    (tmp / "caps").mkdir()
    (tmp / "caps" / "PRD.md").write_bytes(b"# x\n")
    (tmp / "dir" / "prd.md").mkdir(parents=True)


@steps(_t465_1_setup)
def test_publish_cli_no_prd_md(built):
    """@prd T-465.1"""
    tmp = built
    r1 = run(tmp, "PUBLISH render <tmp>/nowhere --out <tmp>/a.html")
    r2 = run(tmp, "PUBLISH render <tmp>/caps --out <tmp>/a.html")
    r3 = run(tmp, "PUBLISH render <tmp>/dir --out <tmp>/a.html")
    for r in (r1, r2, r3):
        assert_exit(r, 2)
        assert_stdout(r, "")
    assert_stderr(r1, sub(tmp, "prd_publish: <tmp>/nowhere: no prd.md\n"))
    assert_stderr(r2, sub(tmp, "prd_publish: <tmp>/caps: no prd.md; found PRD.md; the file name is lowercase prd.md\n"))
    assert_stderr(r3, sub(tmp, "prd_publish: <tmp>/dir: prd.md must be a file\n"))
    assert not (tmp / "a.html").exists()


@steps(S0, REPLACE(P_REL + "/prd.md", "Not applicable: new project.",
                   "| Area | State | Boundary |\n|---|---|---|\n| api | adopted | `src/**` |"))
def test_publish_cli_adoption_table_in_prd_md(built):
    """@prd T-465.2"""
    tmp = built
    r = run(tmp, "RENDER")
    assert_exit(r, 2)
    assert_stdout(r, "")
    assert_stderr(r, sub(tmp, "prd_publish: <tmp>/docs/prd/orders/prd.md: section 8: the adoption map moved to "
                              "adoption.md in prd-toolkit 0.3; move the table there and leave \"See adoption.md.\"\n"))
    assert not (tmp / "page.html").exists()


def _t465_3_mode(tmp: Path):
    if os.geteuid() == 0:
        raise SetupError("the test runs as root, whom the mode 0o000 does not stop")
    f = tmp / P_REL / "prd.md"
    f.chmod(0o000)
    return lambda: f.chmod(0o644)


@steps(S0, _t465_3_mode)
def test_publish_cli_internal_error(built):
    """@prd T-465.3"""
    tmp = built
    r = run(tmp, "RENDER")
    assert_exit(r, 2)
    assert_stdout(r, "")
    assert_stderr(r, sub(tmp, "prd_publish: internal error: PermissionError: [Errno 13] Permission denied: "
                              "'<tmp>/docs/prd/orders/prd.md'\n"))
    assert not (tmp / "page.html").exists()


@steps(S0)
def test_publish_cli_out_inside_prd_folder(built):
    """@prd T-466.1"""
    tmp = built
    before_p = snapshot(tmp / P_REL)
    before_tmp = set(snapshot(tmp))
    runs = [
        run(tmp, "PUBLISH render P --out P/page.html"),
        run(tmp, "PUBLISH render P --out P"),
        run(tmp, "PUBLISH render P --out P/features/../page.html"),
        run(tmp, "PUBLISH render P --out P/page.html --summaries <tmp>/missing.json"),
    ]
    for r in runs:
        assert_exit(r, 1)
        assert_stdout(r, "")
        assert_stderr(r, "refused: --out is inside the PRD folder\n")
    assert not (tmp / P_REL / "page.html").exists()
    assert snapshot(tmp / P_REL) == before_p
    assert set(snapshot(tmp)) == before_tmp


@steps(S0, WRITE("bad.json", "{not json"))
def test_publish_cli_summaries_unreadable(built):
    """@prd T-467.1"""
    tmp = built
    r1 = run(tmp, "PUBLISH render P --out <tmp>/page.html --summaries <tmp>/missing.json")
    r2 = run(tmp, "PUBLISH render P --out <tmp>/page.html --summaries <tmp>/bad.json")
    for r in (r1, r2):
        assert_exit(r, 2)
        assert_stdout(r, "")
    assert_stderr(r1, sub(tmp, "prd_publish: cannot read <tmp>/missing.json: [Errno 2] No such file or directory: "
                               "'<tmp>/missing.json'\n"))
    assert_stderr_single_line_starts(r2, sub(tmp, "prd_publish: cannot read <tmp>/bad.json: "))
    assert not (tmp / "page.html").exists()


@steps(S0, WRITE("old.html", "stale\n"))
def test_publish_cli_writes_the_page(built):
    """@prd T-469.1"""
    tmp = built
    r1 = run(tmp, "PUBLISH render P --out <tmp>/out/deep/page.html")
    r2 = run(tmp, "PUBLISH render P --out page2.html")
    r3 = run(tmp, "PUBLISH render P --out <tmp>/old.html")
    for r in (r1, r2, r3):
        assert_exit(r, 0)
        assert_stderr(r, NOTE)
    assert_stdout(r1, sub(tmp, "wrote <tmp>/out/deep/page.html\n"))
    assert_stdout(r2, "wrote page2.html\n")
    assert_stdout(r3, sub(tmp, "wrote <tmp>/old.html\n"))
    for f in (tmp / "out" / "deep" / "page.html", tmp / "page2.html", tmp / "old.html"):
        text = f.read_bytes().decode("utf-8")
        assert text.startswith("<!doctype html>\n<html lang=\"en\">"), f"{f} starts {text[:40]!r}"
    assert "stale" not in (tmp / "old.html").read_bytes().decode("utf-8")


@steps(S0, WRITE("f", "x\n"))
def test_publish_cli_cannot_write(built):
    """@prd T-469.2"""
    tmp = built
    r = run(tmp, "PUBLISH render P --out <tmp>/f/page.html")
    assert_exit(r, 2)
    assert_stdout(r, "")
    assert_stderr_first_line_starts(r, "prd_publish: diagram at prd.md:45 shown as source: ")
    assert_stderr_contains(r, sub(tmp, "\nprd_publish: cannot write <tmp>/f/page.html: "))
    assert (tmp / "f").is_file()
    assert (tmp / "f").read_bytes() == b"x\n"


@steps(S0, WRITE("s.json", "{\"version\": \"1.0.0\", \"areas\": {\"área\": {\"text\": \"x\"}}}"))
def test_publish_cli_utf8_whatever_the_locale(built):
    """@prd T-469.3"""
    tmp = built
    r = run(tmp, "PUBLISH render P --out <tmp>/page.html --summaries <tmp>/s.json",
            env={"LC_ALL": "C", "LANG": "C", "PYTHONCOERCECLOCALE": "0", "PYTHONUTF8": "0"})
    assert_exit(r, 1)
    assert_stdout(r, "")
    assert_stderr(r, "refused: summaries: area 'área' does not exist\n")
    assert not (tmp / "page.html").exists()
