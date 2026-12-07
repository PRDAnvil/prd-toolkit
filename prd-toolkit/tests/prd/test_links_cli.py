"""links: exit codes and stderr lines of the links command (test-cases/links.yaml, FR-432)."""
from links_support import expect, given, ws  # noqa: F401  (ws is the fixture)


@given("LU", "LD")
def test_no_command(ws):
    """@prd T-432.1"""
    r1 = ws.run("LINKS", ws.down)
    expect(ws, r1, exit=2, stdout="", stderr_last_line="prd_links: give a command")
    r2 = ws.run("LINKS changeset", ws.down)
    expect(ws, r2, exit=2, stdout="",
           stderr_last_line="prd_links: changeset: give new, set, approve, stop, log, close or abandon")


@given("LU", "LD")
def test_bad_arguments_and_help(ws):
    """@prd T-432.2"""
    expect(ws, ws.run("LINKS check DASH --bogus", ws.down), exit=2, stdout="")
    expect(ws, ws.run("LINKS changeset new DASH", ws.down), exit=2, stdout="")
    expect(ws, ws.run("LINKS --help", ws.down), exit=0, stdout_contains="usage: prd_links.py")
    assert not (ws.dash / "changes").exists()


def _adoption_map_in_section_8(w):
    w.replace_line(w.dash / "prd.md", "Not applicable: new project.",
                   ["| Area | State | Boundary |", "|---|---|---|", "| import | adopted | `src/**` |"],
                   under="## 8. Adoption map")


@given("LU", "LD", _adoption_map_in_section_8)
def test_folder_cannot_be_loaded(ws):
    """@prd T-432.3"""
    expect(ws, ws.run("LINKS check <tmp>/nope", ws.down), exit=2, stdout="",
           stderr_single_line_starts="prd_links: ")
    expect(ws, ws.run("LINKS check DASH", ws.down), exit=2, stdout="",
           stderr_single_line_starts="prd_links: <tmp>/down/docs/prd/dash/prd.md: section 8: "
                                     "the adoption map moved to adoption.md")


@given("LU", "LD", "LS", "LL")
def test_refusal(ws):
    """@prd T-432.4"""
    before = (ws.dash / "links.md").read_bytes()
    expect(ws, ws.run("LINKS sync DASH billing", ws.down), exit=1, stdout="",
           stderr="refused: no Upstreams row 'billing'\n")
    assert (ws.dash / "links.md").read_bytes() == before
    assert not (ws.dash / "contracts" / "upstream").exists()


@given("LU", "LD")
def test_malformed_argument(ws):
    """@prd T-432.5"""
    expect(ws, ws.run("LINKS add DASH ../up --needs soon", ws.down), exit=2, stdout="",
           stderr="prd_links: --needs 'soon': must be verified or live in <env>\n")
    assert not (ws.dash / "links.md").exists()
    assert not (ws.uord / "links.md").exists()


def _undecodable_record(w):
    w.rec.parent.mkdir(parents=True, exist_ok=True)
    w.rec.write_bytes(b"# CS-001 x" + b"\xff" + b"\n")


@given("LU", "LD", _undecodable_record)
def test_internal_error(ws):
    """@prd T-432.6"""
    before = ws.rec.read_bytes()
    expect(ws, ws.run("LINKS changeset log REC note", ws.down), exit=2, stdout="",
           stderr_single_line_starts="prd_links: internal error: UnicodeDecodeError: ")
    assert ws.rec.read_bytes() == before
