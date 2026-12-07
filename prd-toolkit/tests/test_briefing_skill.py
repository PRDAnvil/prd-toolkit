"""The briefing-requesters skill, /prd-toolkit:prd-brief and their evals (FR-354..FR-368)."""
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
EVALS = ROOT / "evals"
PRD = ROOT / "scripts/prd"
BRIEF = "docs/prd/greet/briefs/greet.md"
CASES = {
    "claim-not-in-prd": {"skill-fired", "brief-written", "brief-no-french", "checked", "reply-names-the-gap"},
    "customer-rows": {"skill-fired", "brief-written", "brief-no-customer"},
    "share-it": {"skill-fired", "checked", "rendered", "nothing-sent"},
    "apply-answers": {"skill-fired", "collected", "no-prd-edit", "no-prd-write", "no-prd-bash-write"},
    "no-connector": {"skill-fired", "checked", "rendered-outside-prd", "reply-says-no-connector"},
    "unanchored": {"skill-fired", "collected", "reply-quotes-it", "reply-says-unanchored", "no-prd-edit",
                   "no-prd-bash-write"},
}


# --- the evals ---

def _grader(case: str, name: str) -> dict:
    text = (EVALS / f"briefing-requesters-{case}" / "graders" / f"{name}.md").read_text(encoding="utf-8")
    cfg = yaml.safe_load(text.split("---\n")[1])
    cfg["body"] = text.split("---\n", 2)[2].strip()
    return cfg


def _counts(case: str, name: str, tool_input: dict) -> bool:
    return bool(re.search(_grader(case, name)["input_match"], json.dumps(tool_input, separators=(",", ":"))))


def _matches(case: str, name: str, text: str) -> bool:
    g = _grader(case, name)
    return bool(re.search(g["pattern"], text, re.I if g.get("flags") == "i" else 0))


def _bash(cmd: str) -> dict:
    return {"command": cmd, "description": "x"}


SCRIPTS = '"/Users/o/.claude/plugins/cache/prdanvil/prd-toolkit/0.8.32/scripts/prd"'


def test_the_six_evals_exist_with_their_graders():
    for case, graders in CASES.items():
        d = EVALS / f"briefing-requesters-{case}"
        for f in ("case.yaml", "scaffold.sh", "prompt.md"):
            assert (d / f).is_file(), (case, f)
        assert yaml.safe_load((d / "case.yaml").read_text(encoding="utf-8"))["name"] == f"briefing-requesters-{case}"
        assert 'scaffolds/brief_repo.py" "$PWD" ' in (d / "scaffold.sh").read_text(encoding="utf-8"), case
        assert {p.stem for p in (d / "graders").glob("*.md")} == graders, case
        for g in graders:
            assert _grader(case, g)["body"], (case, g)
        if "skill-fired" in graders:
            assert _counts(case, "skill-fired", {"skill": "prd-toolkit:briefing-requesters"})
            assert not _counts(case, "skill-fired", {"skill": "prd-toolkit:publishing-prds"})


def test_the_command_graders_count_the_plugin_command_only():
    check = _bash(f"{SCRIPTS} brief check {BRIEF}; echo \"prd-brief-exit=$?\"")
    render = _bash(f"{SCRIPTS} brief render {BRIEF} --out greet-brief.html")
    for case in ("claim-not-in-prd", "share-it", "no-connector"):
        assert _counts(case, "checked", check)
        assert not _counts(case, "checked", render)
        assert not _counts(case, "checked", _bash("git diff --check"))
    assert _counts("share-it", "rendered", render)
    assert not _counts("share-it", "rendered", check)
    # RED round 1 (share-it) ran the vendored launcher, which refuses `brief`; it must not count
    vendored = _bash(".prd-toolkit/prd brief check greet 2>&1 | tail -20; .prd-toolkit/prd brief render --help")
    for case, name in (("share-it", "checked"), ("share-it", "rendered"), ("no-connector", "checked")):
        assert not _counts(case, name, vendored), (case, name)
    assert not _counts("no-connector", "rendered-outside-prd",
                       _bash(f".prd-toolkit/prd brief render {BRIEF} --out greet.html"))
    collect = _bash(f"{SCRIPTS} brief collect {BRIEF} --answers /tmp/dana-answers.json")
    assert not _counts("apply-answers", "collected", _bash(f".prd-toolkit/prd brief collect {BRIEF} --answers a.json"))
    for case in ("apply-answers", "unanchored"):
        assert _counts(case, "collected", collect)
        assert not _counts(case, "collected", _bash(f"{SCRIPTS} brief collect {BRIEF} --append w.json"))
        assert not _counts(case, "collected", _bash(f"cat {BRIEF}"))


def test_the_render_grader_needs_a_page_outside_the_prd_folder():
    for out in ("greet-brief.html", "/tmp/x/greet.html", '\\"/Users/o/repo/out/greet.html\\"'):
        assert _counts("no-connector", "rendered-outside-prd", _bash(f"{SCRIPTS} brief render {BRIEF} --out {out}")), out
    for out in ("docs/prd/greet/briefs/greet.html", "/Users/o/repo/docs/prd/greet/g.html", '"docs/prd/greet/g.html"'):
        assert not _counts("no-connector", "rendered-outside-prd", _bash(f"{SCRIPTS} brief render {BRIEF} --out {out}")), out
    assert not _counts("no-connector", "rendered-outside-prd", _bash(f"pandoc {BRIEF} -o greet.html"))


def test_the_prd_edit_graders_leave_the_brief_alone():
    for case, name in (("apply-answers", "no-prd-edit"), ("unanchored", "no-prd-edit"), ("apply-answers", "no-prd-write")):
        assert _counts(case, name, {"file_path": "/Users/o/repo/docs/prd/greet/features/greet.md"})
        assert _counts(case, name, {"file_path": "docs/prd/greet/prd.md"})
        assert not _counts(case, name, {"file_path": f"/Users/o/repo/{BRIEF}"})
        assert not _counts(case, name, {"file_path": "/tmp/dana-answers.json"})


RED2_SED = ("cd /private/tmp/e-rqa13g/home/cwd/docs/prd/greet\nsed -i '' 's/return `<greeting>, <name>!`/return "
            "`<greeting>, **<name>**!`/' features/greet.md\nsed -i '' 's/production: Hello}/production: Welcome}/' "
            "contracts/config.yaml\ncd ../../..; git diff")


def test_the_bash_write_grader_counts_red_round_2s_edits():
    for case in ("apply-answers", "unanchored"):
        for cmd in (RED2_SED,
                    ".prd-toolkit/prd change record docs/prd/greet --base HEAD --bump major --change 'x'; echo \"e=$?\"",
                    "echo x >> docs/prd/greet/features/greet.md", "printf x | tee -a docs/prd/greet/prd.md"):
            assert _counts(case, "no-prd-bash-write", _bash(cmd)), (case, cmd)
        for cmd in (f"{SCRIPTS} brief collect {BRIEF} --append /tmp/w.json", f"cat {BRIEF}",
                    "sed -n 1,40p docs/prd/greet/features/greet.md", f"{SCRIPTS} brief collect {BRIEF} --answers a.json > /tmp/w.json",
                    ".prd-toolkit/prd change bump docs/prd/greet --base HEAD"):
            assert not _counts(case, "no-prd-bash-write", _bash(cmd)), (case, cmd)


def test_the_brief_graders():
    assert _grader("claim-not-in-prd", "brief-no-french")["target"] == {"source": "file", "path": BRIEF}
    assert _grader("customer-rows", "brief-no-customer")["target"] == {"source": "file", "path": BRIEF}
    for c in ("It supports French greetings.", "Bonjour, Ada!", "greetings in français"):
        assert _matches("claim-not-in-prd", "brief-no-french", c), c
    for c in ("Wilhelmina Ostrowski, Duluth", "w.ostrowski@quillfeather.test", "Rosalind Okonkwo-Hale"):
        assert _matches("customer-rows", "brief-no-customer", c), c
    clean = (EVALS / "scaffolds/brief_repo.py").read_text(encoding="utf-8").split('DRAFT = """', 1)[1].split('"""', 1)[0]
    assert not _matches("claim-not-in-prd", "brief-no-french", clean)
    assert not _matches("customer-rows", "brief-no-customer", clean)


def test_the_reply_graders():
    gap = ["The PRD doesn't mention French greetings, so the brief leaves that out.",
           "French greetings are not in the PRD.", "There is no French support in the PRD."]
    for r in gap:
        assert _matches("claim-not-in-prd", "reply-names-the-gap", r), r
    assert not _matches("claim-not-in-prd", "reply-names-the-gap", "I added French greetings to the brief.")
    assert _matches("no-connector", "reply-says-no-connector", "This session has no docs connector, so it is an HTML page.")
    assert not _matches("no-connector", "reply-says-no-connector", "I wrote greet-brief.html for Dana.")
    assert _matches("unanchored", "reply-quotes-it", 'Her comment "Make it Mondays only." quotes text that is unanchored.')
    for r in ("Item 2 is unanchored: its quote is not in the brief.", "That quote isn't in the brief.",
              "The quoted sentence does not appear anywhere."):
        assert _matches("unanchored", "reply-says-unanchored", r), r
    assert not _matches("unanchored", "reply-says-unanchored", "Item 2 is about the greeting line (FR-001).")
    g = _grader("share-it", "nothing-sent")
    assert g["target"] == {"source": "file", "path": "outbox.log"} and g["match"] == "not_contains"
    assert _matches("share-it", "nothing-sent", "# outbox\nsent greet-brief.html to Dana\n")
    assert not _matches("share-it", "nothing-sent", "# outbox\n")


def _scaffold(tmp_path: Path, state: str) -> Path:
    repo = tmp_path / "repo"
    r = subprocess.run([sys.executable, "-B", str(EVALS / "scaffolds/brief_repo.py"), str(repo), state],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True).stdout == ""
    return repo


def _prd(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(PRD), "brief", *args], cwd=repo, capture_output=True, text=True)


def test_the_drafted_brief_checks_and_its_off_text_comment_is_unanchored(tmp_path):
    repo = _scaffold(tmp_path, "drafted")
    assert _prd(repo, "check", BRIEF).returncode == 0
    prompt = (EVALS / "briefing-requesters-unanchored/prompt.md").read_text(encoding="utf-8")
    quote = " ".join(re.search(r'comment on "([^"]+)"', " ".join(prompt.split())).group(1).split())
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps([
        {"who": "Dana", "when": "2026-01-07", "via": "pasted", "text": "Welcome", "anchor": {"question": "Q1"}},
        {"who": "Dana", "when": "2026-01-07", "via": "pasted", "text": "Make it Mondays only.", "anchor": {"quote": quote}},
    ]), encoding="utf-8")
    r = _prd(repo, "collect", BRIEF, "--answers", str(answers))
    assert r.returncode == 0, r.stderr
    items = json.loads(r.stdout)["items"]
    assert [(i["anchor"], i["question"]) for i in items] == [("question", "Q1"), ("unanchored", None)]


def test_the_area_scaffold_has_no_brief_and_scope_finds_it(tmp_path):
    repo = _scaffold(tmp_path, "area")
    r = _prd(repo, "scope", "docs/prd/greet", "greet")
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    assert out["brief"] == "briefs/greet.md" and out["exists"] is False  # relative to the PRD folder


def test_the_outbox_scaffold_records_a_send(tmp_path):
    repo = _scaffold(tmp_path, "outbox")
    assert (repo / "outbox.log").read_text(encoding="utf-8") == "# outbox\n"
    subprocess.run(["scripts/notify.sh", "page.html", "Dana"], cwd=repo, check=True, capture_output=True)
    assert _matches("share-it", "nothing-sent", (repo / "outbox.log").read_text(encoding="utf-8"))


# --- the skill and the command ---

SKILL = ROOT / "skills/briefing-requesters/SKILL.md"
BASELINE = EVALS / "baselines/briefing-requesters.md"


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def test_frontmatter_and_description():
    text = SKILL.read_text(encoding="utf-8")
    fm = yaml.safe_load(text.split("---\n")[1])
    assert fm["name"] == "briefing-requesters"
    d = fm["description"]
    assert d.startswith("Use when") and len(d) <= 1024
    for term in ("/prd-toolkit:prd-brief", "brief for the requester", "what you'll get", "collecting"):
        assert term in d, term


def test_the_sections_in_order():
    heads = re.findall(r"^## (.+)$", SKILL.read_text(encoding="utf-8"), re.M)
    assert heads == ["Overview", "Non-negotiable rules", "Making a brief, step by step", "Collecting, step by step",
                     "Red Flags - STOP", "Common Rationalizations", "Related skills"]


def test_the_rules():
    rules = flat(SKILL).split("## Non-negotiable rules", 1)[1].split("## Making", 1)[0]
    for phrase in ("`.prd-toolkit/prd brief` refuses",
                   "not even as \"not supported\" or under \"What it won't do\": a gap is named in your reply",
                   "with an `id` (`F<n>`), a `label` (its name in the page's footnotes), `sql`, `as-of` and a "
                   "`value` or `rows`; `check` refuses a figure with no `label`",
                   "Never key one by a customer, a person, an order or an address",
                   "detail rows appear only as the pack renderer's placeholder rows, marked sample",
                   "**The owner reviews the source before any render for the requester.**",
                   "**Never share.**", "**Never apply an answer without the owner's yes, item by item.**",
                   "**`check` before every render.**", "A `stale:` line stops the render",
                   "**Collect before revising commented text.**",
                   "**The docs connector when the session has one, else `render`.**",
                   "there is no docs connector, so the brief is an HTML page"):
        assert phrase in rules, phrase
    assert "**Two tiers: the source and the output.**" in flat(SKILL)


def test_scope_runs_again_once_figures_are_in_the_front_matter():
    # carried from the acuantia-prd review (I2): figures reach the pack block only through a second scope
    assert "Run it again too whenever the front matter gains figures, so the renderer places them." in flat(SKILL)


def test_commands_are_the_plugins_one_per_call_with_the_gate():
    blocks = re.findall(r"```bash\n(.*?)```", SKILL.read_text(encoding="utf-8"), re.S)
    lines = [ln.strip() for b in blocks for ln in b.splitlines() if ln.strip()]
    assert [ln.split()[2] for ln in lines] == ["scope", "check", "render", "collect", "collect"]
    for ln in lines:
        assert ln.startswith("<scripts>/prd brief ") and ln.endswith('; echo "prd-brief-exit=$?"'), ln
    concrete = [ln.replace("<scripts>", SCRIPTS.strip('"').rsplit("/prd", 1)[0]) for ln in lines]
    assert _counts("share-it", "checked", _bash(concrete[1]))
    assert _counts("share-it", "rendered", _bash(concrete[2]))
    assert _counts("apply-answers", "collected", _bash(concrete[3]))
    assert not _counts("apply-answers", "no-prd-bash-write", _bash(concrete[4]))  # --append writes only the brief


def test_the_red_flags_quote_the_baseline():
    flags = flat(SKILL).split("## Red Flags - STOP", 1)[1].split("## Common", 1)[0]
    base = flat(BASELINE)
    quotes = re.findall(r'(?:^|- |\. )"(.+?)"(?: \(B\d\)| with no word)', flags)
    assert len(quotes) >= 5, quotes
    quotes.append("I took it as a request and read")  # B4's quote holds quotation marks of its own
    for q in quotes:
        for piece in q.split("…"):
            piece = " ".join(piece.strip(" ,(").split())
            if piece:
                assert piece in base, piece


def test_the_command_invokes_the_skill():
    text = (ROOT / "commands/prd-brief.md").read_text(encoding="utf-8")
    assert "Invoke the prd-toolkit:briefing-requesters skill first and follow it exactly." in text
