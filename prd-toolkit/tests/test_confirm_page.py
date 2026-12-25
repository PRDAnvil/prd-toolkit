"""The confirmation form page: one self-contained file that loads nothing and inserts item text only as text."""
import json
import re
import shutil
import subprocess
import threading
import urllib.request
from pathlib import Path

import pytest
from confirm_fixture import make_confirm_repo
from prdlint import confirm, formserver, model

PAGE_FILE = Path(__file__).parent.parent / "templates/confirm/form.html"
HOSTILE = "<script>alert(1)</script>"


def page() -> str:
    return formserver.assemble(PAGE_FILE)


def test_panel_is_included():
    raw = PAGE_FILE.read_text(encoding="utf-8")
    assert "<!-- include: panel.html -->" in raw.splitlines()
    assert "<script>" not in raw and "<!-- include:" not in page()
    assert "<script>" in page()


def scripts() -> str:
    js = "\n".join(re.findall(r"<script>(.*?)</script>", page(), re.S))
    assert js.strip(), "the page has no inline script"
    return js


# Each HTML or code sink the page must not use, with a snippet that proves the pattern can fail.
BANNED_JS = {
    r"outerHTML": "el.outerHTML = t;",
    r"insertAdjacentHTML": "el.insertAdjacentHTML('beforeend', t);",
    r"createContextualFragment": "range.createContextualFragment(t);",
    r"\bDOMParser\b": "new DOMParser().parseFromString(t, 'text/html');",
    r"document\.write": "document.writeln(t);",
    r"\beval\s*\(": "eval(t);",
    r"\bFunction\s*\(": "new Function(t)",
    r"setTimeout\s*\(\s*['\"`]": "setTimeout('go()', 1);",
    r"\.setAttribute\s*\(\s*['\"](?:on|href|src|srcdoc|action)": "b.setAttribute('onclick', t)",
    r"\.(?:href|src|action)\s*=(?!=)(?!\s*(?:''|\"\")\s*;)": "a.href = item.where;",
    r"\.srcdoc\s*=": "frame.srcdoc = t;",
}


def unsafe_html(js: str) -> list[str]:
    """Every innerHTML use that is not a literal empty string, and every other HTML or code sink."""
    bad = [js[m.start():m.end() + 40] for m in re.finditer(r"innerHTML", js)
           if not re.match(r"innerHTML\s*=\s*(''|\"\")\s*[;\n]", js[m.start():])]
    return bad + [b for b in BANNED_JS if re.search(b, js)]


def function(name: str) -> str:
    """The source of one top-level function of the page's script, up to the closing brace at column 0."""
    m = re.search(rf"^(?:async )?function {name}\(.*?^}}$", scripts(), re.S | re.M)
    assert m, name
    return m.group(0)


def test_loads_nothing():
    text = page()
    for banned in (r"<script\s+[^>]*src", r"<link\b", r"@import", r"url\s*\(", r"<img\b", r"<iframe\b", r"https?://"):
        assert not re.search(banned, text, re.I), banned


def test_one_inline_script_and_style():
    text = page()
    assert text.lower().startswith("<!doctype html>")
    assert len(re.findall(r"<script>", text)) == 1 and len(re.findall(r"<style>", text)) == 1
    assert len(text.splitlines()) <= 900


def test_unsafe_html_check_can_fail():
    assert unsafe_html("el.innerHTML = '';\nx.innerHTML = \"\";\nif (a.href === b) x = 1;") == []
    for bad in ("el.innerHTML = item.title;", "el.innerHTML += '<b>';", "el.innerHTML = '' + t;",
                "el.innerHTML = `${t}`;", "x = el.innerHTML;"):
        assert unsafe_html(bad), bad
    for pattern, bad in BANNED_JS.items():
        assert pattern in unsafe_html(bad), pattern
    assert r"\.(?:href|src|action)\s*=(?!=)(?!\s*(?:''|\"\")\s*;)" in unsafe_html("img.src = data.url;")


def test_inner_html_only_with_literals():
    assert unsafe_html(scripts()) == []


def test_no_inline_handlers_in_markup():
    markup = re.sub(r"<script>.*?</script>", "", page(), flags=re.S)
    assert not re.search(r"\son[a-z]+\s*=", markup, re.I)


def test_names_every_request_and_decision():
    js = scripts()
    for path in ("/items", "/answer", "/undo", "/done"):
        assert f"'{path}'" in js, path
    assert "X-Prd-Token" in js and "URLSearchParams" in js
    for kind, decisions in confirm.ALLOWED.items():
        assert f"{kind}:" in js, kind
        for d in decisions:
            assert f"'{d}'" in js, d


def test_labels_and_states():
    text = page()
    for label in ("Confirm", "Correct…", "It's a bug…", "Someone else decides…", "Real bug — it should…",
                  "Intended — keep it", "Keep it as it is", "Change it…", "Answer in my own words", "Answer",
                  "Show the code", "edit the criteria", "What should it do instead?", "Who decides?",
                  "Requirements", "Bugs", "Questions", "Settings", " of ", "Change", "Undo", "Done",
                  "changed since you answered", "you can close this tab", "resumes where you left off"):
        assert label in text, label
    for state in ("✓", "✎", "🐞", "⟳"):
        assert state in text, state


def test_keys_and_text_guard():
    js = scripts()
    for key in ("'c'", "'r'", "'b'", "'s'", "'ArrowLeft'", "'ArrowRight'"):
        assert key in js, key
    assert "TEXTAREA" in js and "INPUT" in js
    assert "textContent" in js


def test_calm_theme():
    text = page()
    assert "prefers-color-scheme: dark" in text and "--bg" in text and ":focus-visible" in text
    assert "system-ui" in text and "@media (max-width" in text
    assert "overflow-wrap" in text and "max-height" in text  # long words and a 200-line excerpt


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_script_parses(tmp_path):
    src = tmp_path / "form.js"
    src.write_text(scripts(), encoding="utf-8")
    out = subprocess.run(["node", "--check", str(src)], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr


def test_served_page_is_the_file_and_items_are_json_text(tmp_path):
    repo, prd_dir = make_confirm_repo(tmp_path)
    features = prd_dir / "features/notes.md"
    text = features.read_text(encoding="utf-8")
    old = "- AC-001.2 The id shall grow by one for each note."
    assert text.count(old) == 1
    features.write_text(text.replace(old, f"- AC-001.2 The id shall grow {HOSTILE} by one."), encoding="utf-8")
    prd = model.load(prd_dir)
    items = confirm.build_items(prd, "notes")
    raw_page = page()
    server, token = confirm.make_server(prd, "notes", items, {}, raw_page)
    thread = threading.Thread(target=lambda: confirm.run(server))
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        with urllib.request.urlopen(f"{base}/?token={token}", timeout=10) as r:
            body = r.read()
            assert r.headers["Content-Type"].startswith("text/html")
        assert body == page().encode("utf-8")
        assert b"alert(1)" not in body
        req = urllib.request.Request(base + "/items", headers={"X-Prd-Token": token})
        with urllib.request.urlopen(req, timeout=10) as r:
            assert r.headers["Content-Type"].startswith("application/json")
            listing = json.loads(r.read())
        fr1 = next(i for i in listing["items"] if i["id"] == "FR-001")
        assert ["AC-001.2", f"The id shall grow {HOSTILE} by one."] in fr1["acs"]
    finally:
        server.shutdown()
        thread.join(10)
        server.server_close()


def test_notice_cleared_on_every_move():
    for name in ("go", "undo", "change"):
        assert "S.notice = '';" in function(name), name
    assert "S.notice" not in function("save").replace("S.notice = '';", "")


def test_everything_answered_said_once():
    assert page().count("Everything is answered") == 1


def test_typing_clears_the_card_error():
    assert "clearError()" in function("textarea")
    body = function("clearError")
    assert "error = ''" in body and "card-error" in body
    assert "id: 'card-error'" in function("cardView")


def test_long_ids_wrap():
    css = re.search(r"<style>(.*?)</style>", page(), re.S).group(1)
    for selector in (".acid", ".said", "label.prompt", ".criteria label"):
        rule = re.search(rf"(?:^|\}})\s*{re.escape(selector)}\s*\{{([^}}]*)\}}", css)
        assert rule, selector
        assert "overflow-wrap: anywhere" in rule.group(1) and "nowrap" not in rule.group(1), selector


def test_no_stale_aria_expanded():
    assert "aria-expanded" not in page()


DONE_RUN = r"""
const vm = require('node:vm');
const js = require('node:fs').readFileSync(process.argv[2], 'utf8');
class El {
  constructor() { this.style = {}; this.classList = { toggle() {} }; this.children = []; this.hidden = false; }
  setAttribute() {} addEventListener() {} append(...k) { this.children.push(...k); }
  replaceChildren(...k) { this.children = k; } focus() {} scrollIntoView() {} remove() {}
  querySelector() { return null; } set textContent(v) { this.text = v; }
}
const fixed = { shell: new El(), list: new El(), card: new El(), end: new El() };
const item = { id: 'FR-001', kind: 'requirement', title: 't', text: 't', acs: [], excerpts: [], where: 'w', summary: null };
const listing = { area: 'notes', items: [item], answers: { 'FR-001': { decision: 'confirm' } }, open: [], changed: [] };
const ctx = {
  console, URLSearchParams, setInterval: () => 0, location: { search: '?token=abc' }, window: { matchMedia: () => ({ matches: false }) },
  document: { title: '', createElement: () => new El(), createTextNode: (t) => ({ t }),
              getElementById: (id) => fixed[id] || null, addEventListener() {} },
  fetch: async (path) => {
    if (path === '/items') return { status: 200, json: async () => listing };
    throw new TypeError('Failed to fetch');
  },
};
vm.createContext(ctx);
vm.runInContext(js + '\n;globalThis.__S = S; globalThis.__finish = finish;', ctx);
setTimeout(async () => {
  const before = ctx.__S.ended;
  await ctx.__finish();
  console.log(JSON.stringify({ before, after: ctx.__S.ended }));
}, 50);
"""


def test_no_closing_flag():
    assert "closing" not in scripts()


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_done_without_a_reply_shows_stopped(tmp_path):
    src, js = tmp_path / "run.js", tmp_path / "form.js"
    src.write_text(DONE_RUN, encoding="utf-8")
    js.write_text(scripts(), encoding="utf-8")
    run = subprocess.run(["node", str(src), str(js)], capture_output=True, text=True, timeout=60)
    assert run.returncode == 0, run.stderr
    assert json.loads(run.stdout) == {"before": None, "after": "stopped"}


def test_escape_leaves_the_note_box():
    js = scripts()
    esc = js[js.index("e.key === 'Escape'"):]
    esc = esc[:esc.index("return;")]
    assert "t.id !== 'note'" not in esc and "t.blur()" in esc


def test_builder_refuses_url_and_code_props():
    assert "/^(?:on|href|src|srcdoc|action|formaction)/i.test(k)" in function("h")


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_builder_refusals_run(tmp_path):
    src = tmp_path / "h.js"
    src.write_text(
        "const document = { createElement: (t) => ({ tagName: t, attrs: {}, kids: [], "
        "setAttribute(k, v) { this.attrs[k] = v; }, addEventListener() {}, append(k) { this.kids.push(k); } }), "
        "createTextNode: (t) => ({ text: t }) };\n" + function("h") + "\n"
        "const out = {};\n"
        "for (const k of ['href', 'src', 'srcdoc', 'action', 'onclick', 'ONLOAD', 'formaction']) {\n"
        "  try { h('a', { [k]: 'x' }); out[k] = 'allowed'; } catch (e) { out[k] = 'refused'; }\n"
        "}\n"
        "out.title = h('a', { title: '<b>' }).attrs.title;\n"
        "console.log(JSON.stringify(out));\n", encoding="utf-8")
    run = subprocess.run(["node", str(src)], capture_output=True, text=True, timeout=60)
    assert run.returncode == 0, run.stderr
    assert json.loads(run.stdout) == {"href": "refused", "src": "refused", "srcdoc": "refused", "action": "refused",
                                      "onclick": "refused", "ONLOAD": "refused", "formaction": "refused",
                                      "title": "<b>"}


# ---- final-review fix ----

def test_the_card_names_the_entries_that_touch_it_under_the_title():
    card = function("cardView")
    assert "it.related" in card and "Touched by " in card
    assert card.index("id: 'card-title'") < card.index("Touched by ") < card.index("it.summary")


RELATED_RUN = DONE_RUN.split("const ctx = {")[0].replace(
    "acs: [], excerpts: [], where: 'w', summary: null",
    "acs: [], excerpts: [], where: 'w', summary: null, related: ['E-001', '<b>E-002</b>']") + r"""
const ctx = {
  console, URLSearchParams, setInterval: () => 0, location: { search: '?token=abc' }, window: { matchMedia: () => ({ matches: false }) },
  document: { title: '', createElement: () => new El(), createTextNode: (t) => ({ t }),
              getElementById: (id) => fixed[id] || null, addEventListener() {} },
  fetch: async () => ({ status: 200, json: async () => listing }),
};
vm.createContext(ctx);
vm.runInContext(js, ctx);
setTimeout(() => {
  const texts = fixed.card.children.map((c) => c.text).filter((t) => t !== undefined);
  console.log(JSON.stringify(texts));
}, 50);
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_touched_by_renders_as_text(tmp_path):
    src, js = tmp_path / "run.js", tmp_path / "form.js"
    src.write_text(RELATED_RUN, encoding="utf-8")
    js.write_text(scripts(), encoding="utf-8")
    run = subprocess.run(["node", str(src), str(js)], capture_output=True, text=True, timeout=60)
    assert run.returncode == 0, run.stderr
    texts = json.loads(run.stdout)
    assert texts[:2] == ["t", "Touched by E-001, <b>E-002</b>"]


def test_the_stopped_view_asks_for_a_new_form():
    end = function("endView")
    stopped = end[end.rindex("The form has stopped"):]
    assert "Ask the session to start a new form" in stopped and "new link" in stopped
    assert "Run serve again" not in end


def test_every_text_box_has_a_hint():
    # 0.7.1 proof F-3: the owner had to ask what to type for a bug and for a question
    js = scripts()
    actions = js[js.index("const ACTIONS = {"):js.index("const NOTE_PROMPT")]
    for obj in re.findall(r"\{ decision: [^{}]*\}", actions):
        if "prompt:" in obj:
            assert "hint:" in obj, obj
    assert "BUG_HINT = 'The behaviour you want, in plain words, not the code fix. The bug stays open until a later change fixes it.'" in js
    assert actions.count("hint: BUG_HINT") == 2
    for kind in ("question", "marker"):
        assert re.search(r"const NOTE_HINT = \{[^}]*" + kind + ":", js), kind
    assert "Change it needs what it should do instead" in js and "answer both" in js
    assert "NOTE_HINT[it.kind]" in js[js.index("function decideView"):js.index("function boxView")]


# ---- 0.8.2 ----

def test_the_page_pings_every_minute_outside_the_inbox():
    js = scripts()
    assert "setInterval" in js and "60000" in js and "'/ping'" in js
    guard = re.search(r"if \(!HOST\) \{\s*(?://[^\n]*\n\s*)*setInterval\(", js)
    assert guard, "the ping must run only outside the inbox host"


def test_the_choice_labels_say_what_they_do():
    text = page()
    for label in ("Keep it as it is", "Change it…", "Answer in my own words", "What should it do instead?"):
        assert label in text, label
    for old in ("Yes, intended", "No, fix it", "In my own words"):
        assert old not in text.replace("Answer in my own words", ""), old
    js = scripts()
    fix = re.search(r"\{ decision: 'fix'[^\n]*\n?[^\n]*\}", js).group(0)
    assert "needs: true" in fix
    assert "decision: 'intended', label: 'Keep it as it is'" in js


def test_a_confirmed_bug_shows_its_reply_and_no_choice_keys():
    js = scripts()
    assert "Confirmed in errors.md; change it through /prd-toolkit:prd-error" in js
    assert "it.confirmed" in js


def test_panel_awaits_before_done_only_when_it_is_a_function():
    js = scripts()
    assert 'if (HOST && typeof HOST.beforeDone === "function") await HOST.beforeDone();' in js
    assert "if (HOST) await HOST.beforeDone()" not in js


# ---- recommendations (FR-566) ----

REC_RUN = r"""
const vm = require('node:vm');
const fs = require('node:fs');
const js = fs.readFileSync(process.argv[2], 'utf8');
let focused = null;
class El {
  constructor(tag) { this.tag = tag; this.attrs = {}; this.kids = []; this.on = {}; this.style = {}; this.own = ''; this.value = ''; this.className = ''; this.classList = { toggle() {} }; }
  setAttribute(k, v) { this.attrs[k] = v; }
  addEventListener(ev, fn) { this.on[ev] = fn; }
  append(...k) { this.kids.push(...k); }
  replaceChildren(...k) { this.own = ''; this.kids = k; }
  set textContent(v) { this.kids = []; this.own = String(v); }
  get textContent() { return this.own + this.kids.map((k) => k.textContent).join(''); }
  focus() { focused = this; } blur() {} scrollIntoView() {} remove() {} querySelector() { return null; }
  all() { return [this, ...this.kids.flatMap((k) => k.all())]; }
}
const text = (t) => Object.assign(new El('#text'), { own: t });
const fixed = { shell: new El('div'), list: new El('aside'), card: new El('main'), end: new El('div') };
const nodes = () => [...fixed.list.all(), ...fixed.card.all()];
const listing = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const sent = [];
const ctx = {
  console, URLSearchParams, setInterval: () => 0, location: { search: '?token=abc' }, window: { matchMedia: () => ({ matches: false }) },
  document: { title: '', createElement: (t) => new El(t), createTextNode: text, addEventListener() {},
              getElementById: (id) => fixed[id] || nodes().find((n) => n.attrs.id === id) || null },
  fetch: async (path, opts) => { sent.push(`${opts.method} ${path}`); return { status: 200, json: async () => listing }; },
};
vm.createContext(ctx);
vm.runInContext(js + '\n;globalThis.__go = go; globalThis.__change = () => change(cur());', ctx);

const buttons = (label) => fixed.card.all().filter((n) => n.tag === 'button' && n.textContent.includes(label));
const press = (label) => {
  const found = buttons(label);
  if (found.length !== 1) throw new Error(`${found.length} buttons read ${label}`);
  found[0].on.click();
};
const box = () => fixed.card.all().find((n) => n.tag === 'textarea') || null;
const type = (words) => { const b = box(); b.value = words; b.on.input({ target: b }); };
const look = () => {
  const rec = fixed.card.all().find((n) => n.tag === 'section' && n.className === 'rec');
  const order = fixed.card.all();
  const controls = order.find((n) => n.className === 'actions' && !(rec && rec.all().includes(n)));
  const b = box();
  return {
    section: rec ? rec.kids.filter((k) => k.tag !== 'div').map((k) => k.textContent) : null,
    markup: rec ? rec.all().filter((n) => n.tag === 'b').length : 0,
    above: rec && controls ? order.indexOf(rec) < order.indexOf(controls) : null,
    use: rec ? rec.all().filter((n) => n.tag === 'button').map((n) => n.textContent) : [],
    box: b ? b.value : null,
    prompt: b ? order.find((n) => n.tag === 'label' && n.attrs.for === b.attrs.id).textContent : null,
    pressed: order.filter((n) => n.attrs['aria-pressed'] === 'true').map((n) => n.textContent),
    focus: focused && order.includes(focused) ? focused.attrs.id || focused.textContent : null,
    focusText: focused && order.includes(focused) ? focused.textContent : null,
  };
};
setTimeout(() => {
  const out = { rows: fixed.list.all().filter((n) => n.className === 'row').map((r) => r.all().some((n) => n.className === 'rmark')) };
  sent.length = 0;
  const steps = { look, press, type, box, go: (i) => ctx.__go(i), change: () => ctx.__change() };
  out.result = new Function('s', process.argv[4])(steps);
  setTimeout(() => { out.sent = sent; console.log(JSON.stringify(out)); }, 20);
}, 50);
"""


def rec_item(iid: str, kind: str, recommendation: dict | None) -> dict:
    return {"id": iid, "kind": kind, "title": f"{iid} title", "text": f"{iid} title", "acs": [], "excerpts": [], "where": "w",
            "related": [], "confirmed": None, "summary": None, "recommendation": recommendation}


CORRECT = {"decision": "correct", "text": "<b>One</b> invoice per day.", "reason": "Two were sent."}
FIX = {"decision": "fix", "text": "Skip cancelled orders.", "reason": "FR-012 does."}
SILENT = {"decision": None, "text": None, "reason": "The log does not say."}
REC_ITEMS = [rec_item("FR-001", "requirement", CORRECT), rec_item("FR-002", "requirement", None),
             rec_item("E-001", "bug", SILENT), rec_item("Q-01", "question", FIX)]  # in the panel's own order


def run_recommendations(tmp_path, steps: str, items: list[dict] = REC_ITEMS, answers: dict | None = None) -> dict:
    """The panel's script over `items`, driven by `steps`; no step may send a request."""
    answers = answers or {}
    listing = {"area": "notes", "items": items, "answers": answers, "changed": [],
               "open": [i["id"] for i in items if i["id"] not in answers]}
    src, js, data = tmp_path / "run.js", tmp_path / "form.js", tmp_path / "items.json"
    src.write_text(REC_RUN, encoding="utf-8")
    js.write_text(scripts(), encoding="utf-8")
    data.write_text(json.dumps(listing), encoding="utf-8")
    run = subprocess.run(["node", str(src), str(js), str(data), steps], capture_output=True, text=True, timeout=60)
    assert run.returncode == 0, run.stderr
    out = json.loads(run.stdout)
    assert out["sent"] == []
    return out


needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")


@needs_node
def test_a_recommended_correction_is_shown_as_text_and_opens_its_box(tmp_path):
    """@prd T-566.6"""
    out = run_recommendations(tmp_path, "const a = s.look(); s.press('Use this'); return [a, s.look()];")
    before, after = out["result"]
    assert before["section"] == ["Recommended: Correct", "<b>One</b> invoice per day.", "Why: Two were sent."]
    assert before["markup"] == 0 and before["above"] is True
    assert before["use"] == ["Use this"] and before["box"] is None
    assert after["box"] == "<b>One</b> invoice per day." and after["prompt"] == "What should it do instead?"
    assert after["focus"] == "answer-text" and after["use"] == ["Use this"]
    assert len(after["pressed"]) == 1 and "Correct…" in after["pressed"][0]


@needs_node
def test_a_recommended_fix_fills_the_note_and_marks_its_button(tmp_path):
    """@prd T-566.6"""
    out = run_recommendations(tmp_path, "s.go(3); const a = s.look(); s.press('Use this'); return [a, s.look()];")
    before, after = out["result"]
    assert before["section"] == ["Recommended: Change it", "Skip cancelled orders.", "Why: FR-012 does."]
    assert before["use"] == ["Use this"] and before["box"] == "" and before["pressed"] == []
    assert after["box"] == "Skip cancelled orders."
    assert len(after["pressed"]) == 1 and "Change it…" in after["pressed"][0]
    assert "Change it…" in after["focusText"]


@needs_node
def test_a_reason_alone_has_no_button_and_no_recommendation_has_no_section(tmp_path):
    """@prd T-566.6"""
    out = run_recommendations(tmp_path, "s.go(2); const a = s.look(); s.go(1); return [a, s.look()];")
    silent, none = out["result"]
    assert silent["section"] == ["No recommendation", "Why: The log does not say."]
    assert silent["use"] == [] and none["section"] is None


@needs_node
def test_the_button_says_when_it_replaces_the_owners_words(tmp_path):
    """@prd T-566.6"""
    steps = ("s.press('Correct…'); s.type('my own'); const a = s.look(); s.press('Replace my words with this'); const b = s.look();"
             "s.go(3); s.type('my own'); const c = s.look(); s.type(''); const d = s.look(); s.type('my own');"
             "s.press('Replace my words with this'); return [a, b, c, d, s.look()];")
    a, b, c, d, e = run_recommendations(tmp_path, steps)["result"]
    assert a["box"] == "my own" and a["use"] == ["Replace my words with this"]
    assert b["box"] == "<b>One</b> invoice per day." and b["use"] == ["Use this"]
    assert c["use"] == ["Replace my words with this"] and d["use"] == ["Use this"]
    assert e["box"] == "Skip cancelled orders." and e["use"] == ["Use this"]


@needs_node
def test_the_list_marks_only_requirements_with_a_recommended_decision(tmp_path):
    """@prd T-566.6"""
    items = [*REC_ITEMS, rec_item("FR-003", "requirement", SILENT)]
    # the panel lists requirements first: FR-001, FR-002, FR-003, E-001, Q-01
    assert run_recommendations(tmp_path, "return null;", items)["rows"] == [True, False, False, False, False]


@needs_node
def test_an_answered_item_offers_the_button_only_after_change(tmp_path):
    """@prd T-566.6"""
    answers = {"FR-001": {"decision": "confirm"}}
    out = run_recommendations(tmp_path, "s.go(0); const a = s.look(); s.change(); return [a, s.look()];", answers=answers)
    before, after = out["result"]
    assert before["section"][0] == "Recommended: Correct" and before["use"] == [] and before["above"] is True
    assert after["use"] == ["Use this"]


@needs_node
def test_a_decision_with_no_box_of_its_own_closes_the_open_one(tmp_path):
    """@prd T-566.6"""
    items = [rec_item("E-001", "bug", {"decision": "intended", "text": None, "reason": "The owner asked for it."})]
    steps = "s.press('Real bug'); const a = s.look(); s.press('Use this'); return [a, s.look()];"
    before, after = run_recommendations(tmp_path, steps, items)["result"]
    assert before["section"] == ["Recommended: Intended — keep it", "Why: The owner asked for it."]
    assert before["box"] == "" and after["box"] is None
    assert len(after["pressed"]) == 1 and "Intended — keep it" in after["pressed"][0]
    assert "Intended — keep it" in after["focusText"]
