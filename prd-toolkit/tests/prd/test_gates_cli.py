"""The gates command's own arguments (features/gates.md FR-520; test-cases/gates.yaml)."""
from gates_support import case, given, one_json_line  # noqa: F401  (case is a fixture)


def test_interface(case):
    """@prd T-520.1"""
    r = case.run("python GATES --interface", cwd=case.tmp)
    assert r.exit == 0, r.err
    assert r.stdout == b"1\n"


@given("IC0")
def test_unsupported_interface(case):
    """@prd T-520.2"""
    msg = "unsupported interface 2; this toolkit speaks 1"
    # run_1: exit 2, the whole stderr, and the one-line JSON document on stdout.
    r1 = case.run("python GATES list PRD --json=2", cwd=case.main)
    assert r1.exit == 2, (r1.out, r1.err)
    assert r1.stderr == b"prd_gates: unsupported interface 2; this toolkit speaks 1\n", r1.err
    assert one_json_line(r1.stdout) == {"interface": 1, "kind": "gates", "error": msg}
    # run_2: exit 2 and the one-line JSON document; its stderr is not asserted.
    r2 = case.run("python GATES wait PRD error-class:E-001 --json=2", cwd=case.main)
    assert r2.exit == 2, (r2.out, r2.err)
    assert one_json_line(r2.stdout) == {"interface": 1, "kind": "gates.outcome", "error": msg}


def test_no_subcommand(case):
    """@prd T-520.3"""
    r = case.run("python GATES", cwd=case.tmp)
    assert r.exit == 2
    assert r.stdout == b""
    assert r.err.splitlines()[0].startswith("usage: prd_gates.py"), r.err


def test_no_prd_md(case):
    """@prd T-520.4"""
    (case.tmp / "nowhere").mkdir()
    r = case.run("python GATES list <tmp>/nowhere", cwd=case.tmp)
    assert r.exit == 2
    assert r.stdout == b""
    lines = r.err.splitlines()
    assert len(lines) == 1 and lines[0].startswith("prd_gates: "), r.err
