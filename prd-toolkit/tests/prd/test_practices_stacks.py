"""The practices of a pack in a PRD with two stacks (test-cases/practices.yaml, AC-055.2 and AC-055.6)."""
from practices_support import CONTEXT, ORDERS_REL, P0, PA1, PG, PGR, PGT, check, run, setup

P01 = "P-01 (S-01): Each public function has a docstring."
P02 = "P-02 (S-01): Each test names the case it proves in its docstring."
P04 = "P-04 (S-01): Each exported function of the importer has a comment."
P05 = "P-05 (S-01): Each Go test is table-driven."
P06 = "P-06 (S-01): Each note is dated."
P07 = "P-07 (S-01): Each report type has a String method."


def _check_practices(tmp_path, runs, practices):
    """Each run: exit 0, an empty stderr and the Practices part holding exactly `practices`."""
    part = ["## Practices", ""]
    for line in practices:
        part += [line, ""]
    for args in runs:
        r = run(tmp_path, CONTEXT, ORDERS_REL, *args, "--for", "implement")
        check(r, exit=0, stderr="", pack_part_lines={"Practices": part})


def test_listed_area_takes_the_paths_of_its_stack_row(tmp_path):
    """@prd T-055.7"""
    setup(tmp_path, P0, PG)
    _check_practices(tmp_path, [("--area", "import", "--stack", "go")], [P04, P05, P06])


def test_born_area_takes_the_paths_of_its_stack_row(tmp_path):
    """@prd T-055.8"""
    setup(tmp_path, P0, PA1, PG, PGT, PGR)
    _check_practices(tmp_path, [
        ("--area", "reports"),
        ("--area", "reports", "--stack", "go"),
    ], [P05, P07])


def test_main_stack_pack_takes_the_adoption_boundary(tmp_path):
    """@prd T-055.9"""
    setup(tmp_path, P0, PG)
    _check_practices(tmp_path, [
        ("--area", "import"),
        ("--area", "import", "--stack", "python"),
    ], [P01, P02])


def test_no_adoption_map_and_no_row_takes_every_path(tmp_path):
    """@prd T-055.10"""
    setup(tmp_path, P0, PA1, PG, PGT)
    _check_practices(tmp_path, [
        ("--area", "reports"),
        ("--area", "import"),
    ], [P01, P04, P05, P07])
