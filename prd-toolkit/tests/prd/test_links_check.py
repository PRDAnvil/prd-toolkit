"""links: `check` of upstreams and consumers, verdicts, exit codes and `--ci` (test-cases/links.yaml,
FR-444 to FR-448)."""
from links_support import expect, given, ws  # noqa: F401  (ws is the fixture)

WIDER_OLD = "CREATE TABLE orders (id INT, amount INT);"
WIDER_NEW = "CREATE TABLE orders (id INT, amount BIGINT);"


def _row7(text):
    def step(w):
        w.set_line(w.dash / "links.md", 7, w.sub(text))
    step.__name__ = "row7"
    return step


def _wider_committed(message):
    def step(w):
        w.replace_line(w.uord / "contracts" / "schema.sql", WIDER_OLD, WIDER_NEW)
        w.commit(w.up, message)
    step.__name__ = "wider"
    return step


# -- FR-444 --

def _side_branch(w):
    w.git(w.up, "checkout", "-q", "-b", "side")
    w.write(w.uord / "side.md", ["x"])
    w.commit(w.up, "side")
    w.vars["<S>"] = w.git(w.up, "rev-parse", "HEAD")
    w.git(w.up, "checkout", "-q", "main")


def _drift(w):
    w.delete_line(w.uord / "links.md", "| dash | `../down` |")
    w.replace_line(w.uord / "prd.md", "version: 1.0.0", "version: 1.1.0")
    w.commit(w.up, "drift")


@given("LU", "LD", "LS", "LL", "LY", _side_branch, _drift, _row7("| orders | `../up` | 1.0.0 | <S> | live in qa |"))
def test_check_upstream_lines(ws):
    """@prd T-444.1"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=1, stdout=(
        "upstream orders: needs env qa is not an environment of orders\nupstream orders: missing row\n"
        "upstream orders: newer than lock\nupstream orders: orphaned lock\nupstream orders table:orders: same\n"))


@given("LU", "LD", "LS", "LX", "LL", "LT", "LY")
def test_check_items_sorted(ws):
    """@prd T-444.2"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=0, stdout=(
        "upstream orders cli:greet: same\nupstream orders event:order_placed: same\n"
        "upstream orders op:listOrders: same\nupstream orders table:orders: same\n"))


@given("LU", "LD", "LS", "LL", _row7("| orders | `../nowhere` |  |  | verified |"))
def test_check_unreachable_no_directory(ws):
    """@prd T-444.3"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=3, stdout="upstream orders: unreachable (`../nowhere` is unreachable: no directory <tmp>/nowhere)\n")


@given("LU", "LD", "LS", "LL", _row7("| orders | ../up |  |  | verified |"))
def test_check_unreachable_malformed(ws):
    """@prd T-444.4"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=3, stdout="upstream orders: unreachable ('../up': location must be a backticked path "
                                 "or a backticked <git URL>#<folder>)\n")


# -- FR-445 --

def _no_upstream_row(w):
    w.delete_line_n(w.dash / "links.md", 7)
    w.commit(w.down, "no row")


@given("LU", "LD", "LS", "LL", "LY", _no_upstream_row)
def test_check_consumer_missing_row(ws):
    """@prd T-445.1"""
    r = ws.run("LINKS check UORD", ws.up)
    expect(ws, r, exit=1, stdout="consumer dash: missing row\nconsumer dash table:orders: same\n")


@given("LU", "LD", "LS", "LL", "LY",
       lambda w: w.replace_line(w.uord / "prd.md", "version: 1.0.0", "version: 1.1.0"))
def test_check_consumer_newer_than_lock(ws):
    """@prd T-445.2"""
    r = ws.run("LINKS check UORD", ws.up)
    expect(ws, r, exit=0, stdout="consumer dash: newer than lock\nconsumer dash table:orders: same\n")


@given("LU", "LD", "LS", "LL", "LY",
       lambda w: w.replace_line(w.uord / "contracts" / "schema.sql", WIDER_OLD, WIDER_NEW))
def test_check_consumer_snapshot_against_working_tree(ws):
    """@prd T-445.3"""
    expect(ws, ws.run("LINKS check UORD", ws.up), exit=1, stdout="consumer dash table:orders: changed\n")
    expect(ws, ws.run("LINKS check UORD --ref nope", ws.up), exit=1, stdout="consumer dash table:orders: changed\n")


@given("LU", "LD", "LS", "LL", "LY", lambda w: w.set_line(w.uord / "links.md", 12, "| dash | `../gone` |"))
def test_check_consumer_unreachable(ws):
    """@prd T-445.4"""
    r = ws.run("LINKS check UORD", ws.up)
    expect(ws, r, exit=3, stdout="consumer dash: unreachable (`../gone` is unreachable: no directory <tmp>/gone)\n")


# -- FR-446 --

def _refunds_cited(w):
    w.write(w.dash / "notes.md", ["Reads `orders/orders.amount` and `orders/refunds.id`."])


def _wider_and_no_refunds(w):
    schema = w.uord / "contracts" / "schema.sql"
    w.replace_line(schema, WIDER_OLD, WIDER_NEW)
    w.delete_line(schema, "CREATE TABLE refunds (id INT);")
    w.commit(w.up, "wider")


@given("LU", "LD", "LS", "LL", _refunds_cited, "LY", _wider_and_no_refunds)
def test_verdicts_changed_removed(ws):
    """@prd T-446.1"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=1, stdout="upstream orders table:orders: changed\nupstream orders table:refunds: removed\n")


def _respaced(w):
    w.replace_line(w.uord / "contracts" / "schema.sql", WIDER_OLD, "CREATE TABLE orders (id INT,   amount INT);")
    w.commit(w.up, "respaced")


@given("LU", "LD", "LS", "LL", "LY", _respaced)
def test_canonical_table_text(ws):
    """@prd T-446.2"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=0, stdout="upstream orders table:orders: same\n")


def _events_changed(w):
    w.replace_line(w.uord / "contracts" / "events.md", "Payload: the order id", "Payload: the order id and its total")
    w.replace_line(w.uord / "contracts" / "cli.yaml", "other: {args: one}", "other: {args: two}")
    w.commit(w.up, "events")


@given("LU", "LD", "LS", "LX", "LL", "LT", "LY", _events_changed)
def test_canonical_event_and_custom_text(ws):
    """@prd T-446.3"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=1, stdout=(
        "upstream orders cli:greet: same\nupstream orders event:order_placed: changed\n"
        "upstream orders op:listOrders: same\nupstream orders table:orders: same\n"))


def _recommented(w):
    w.replace_line(w.uord / "contracts" / "schema.sql", "-- one row per order", "-- every order")
    w.commit(w.up, "recommented")


@given("LU", "LD", "LS", "LL", "LY", _recommented)
def test_canonical_table_comment_line_changed(ws):
    """@prd T-446.4"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=1, stdout="upstream orders table:orders: changed\n")


# -- FR-447 --

@given("LU", "LD", "LS", "LL", "LY",
       lambda w: w.insert_after_n(w.dash / "links.md", 7, ["| billing | `../nowhere` |  |  |  |"]),
       _wider_committed("wider"))
def test_exit_drift_beside_unreachable(ws):
    """@prd T-447.1"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=1, stdout=(
        "upstream orders table:orders: changed\n"
        "upstream billing: unreachable (`../nowhere` is unreachable: no directory <tmp>/nowhere)\n"))


def _bump(w):
    w.replace_line(w.uord / "prd.md", "version: 1.0.0", "version: 1.1.0")
    w.commit(w.up, "bump")


@given("LU", "LD", "LS", "LL", "LY", _bump)
def test_exit_newer_than_lock_alone(ws):
    """@prd T-447.2"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=0, stdout="upstream orders: newer than lock\nupstream orders table:orders: same\n")


@given("LU", "LD")
def test_check_no_links_md(ws):
    """@prd T-447.3"""
    expect(ws, ws.run("LINKS check DASH", ws.down), exit=0, stdout="")


@given("LU", "LD", "LS", "LL", _row7("| dash | `.` |  |  |  |"))
def test_check_row_names_itself(ws):
    """@prd T-447.4"""
    expect(ws, ws.run("LINKS check DASH", ws.down), exit=1, stdout="",
           stderr="refused: a PRD cannot link to itself\n")


# -- FR-448 --

@given("LU", "LD", "LS", "LL", "LY", "LC", _wider_committed("wider"))
def test_ci_drift_allowed_by_open_record(ws):
    """@prd T-448.1"""
    r = ws.run("LINKS check DASH --ci", ws.down)
    expect(ws, r, exit=0, stdout="drift allowed by dash/CS-001: upstream orders table:orders: changed\n")


def _cs_from_up(w):
    w.step_links("LINKS changeset new UORD --title 'From up' --member ../down", w.up)


@given("LU", "LD", "LS", "LL", "LY", _cs_from_up, _wider_committed("cs and drift"))
def test_ci_record_in_upstream(ws):
    """@prd T-448.2"""
    r = ws.run("LINKS check DASH --ci", ws.down)
    expect(ws, r, exit=0, stdout="drift allowed by orders/CS-001: upstream orders table:orders: changed\n")


@given("LU", "LD", "LS", "LL", "LY", _cs_from_up,
       lambda w: w.step_links("LINKS changeset abandon UORD/changes/CS-001.md gone"),
       _wider_committed("cs and drift"))
def test_ci_abandoned_record_not_open(ws):
    """@prd T-448.3"""
    r = ws.run("LINKS check DASH --ci", ws.down)
    expect(ws, r, exit=1, stdout="upstream orders table:orders: changed\n")


@given("LU", "LD", "LS", "LL", _row7("| orders | `../nowhere` |  |  | verified |"))
def test_ci_unreachable_exits_0(ws):
    """@prd T-448.4"""
    r = ws.run("LINKS check DASH --ci", ws.down)
    expect(ws, r, exit=0, stdout="upstream orders: unreachable (`../nowhere` is unreachable: no directory <tmp>/nowhere)\n")


@given("LU", "LD", "LS", "LL", "LY", "LC", _wider_committed("wider"))
def test_without_ci_records_ignored(ws):
    """@prd T-448.5"""
    r = ws.run("LINKS check DASH", ws.down)
    expect(ws, r, exit=1, stdout="upstream orders table:orders: changed\n")
