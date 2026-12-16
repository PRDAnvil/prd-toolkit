#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0", "sqlglot>=25", "openapi-spec-validator>=0.7", "markdown-it-py>=3.0"]
# ///
"""Scope, check, render and collect a requester brief, briefs/<scope>.md. Exit 0 done, 1 a finding or refused, 2 usage or error."""
import argparse
import html
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent))

from prdlint import deps  # noqa: E402

for _module, _package in (("yaml", "pyyaml"), ("sqlglot", "sqlglot"), ("openapi_spec_validator", "openapi-spec-validator"),
                          ("markdown_it", "markdown-it-py")):
    deps.require(_module, _package)

from prdlint import brief, interface, model  # noqa: E402

PROG = "prd_brief"
TEMPLATE = Path(__file__).resolve().parent.parent / "templates/brief/page.html"
BANNERS = {  # AC-362.4
    "proposed": "This describes a change that is still being decided. Some figures come from real data, but nothing here "
                "exists yet; don't use it for decisions.",
    "in-development": "This is being built. Some figures come from real data, but it isn't finished; don't use it for "
                      "decisions until it's live.",
    "live": "This describes what is live today. Figures are as of the dates shown.",
}
DEVELOPING = ("approved", "built", "verified")  # AC-360.2


class Stop(Exception):
    """Exit 2 with one stderr line."""


def _err(line: str) -> None:
    print(line, file=sys.stderr)


def _brief_file(arg: str) -> Path:
    """The brief file `arg` names (AC-368.3), or Stop."""
    p = Path(arg)
    a = p.absolute()
    if not (p.is_file() and p.name.endswith(".md") and a.parent.name == brief.BRIEFS_DIR and (a.parent.parent / "prd.md").is_file()):
        raise Stop(f"{PROG}: {arg}: not a brief file; a brief is briefs/<name>.md in a PRD folder")
    return p


def _own(path: Path):
    return model.load(path.absolute().parent.parent)


# ---------------------------------------------------------------- check

def _finding_lines(arg: str, b: brief.Brief, own) -> list[str]:
    return [f"{arg}:{f.line}: {f.rule}: {f.message}" for f in brief.findings(b, own)]


def _cited(b: brief.Brief) -> list[str]:
    """Each cited token of the brief once, as written, in the order of first citation."""
    seen: list[str] = []
    for mk in brief.markers(b):
        for tok in mk.tokens:
            if tok not in seen and brief.split_cited(tok):
                seen.append(tok)
    return seen


def _resolve(c, tok: str):
    """(member, ID) of a cited token, or None when its prefix names no member (that is a lint finding)."""
    prefix, ident = brief.split_cited(tok)
    if prefix is not None and prefix != c.slug and c.area:
        return None
    m = c.member(prefix)
    return (m, ident) if m is not None else None


def _vtuple(v: str):
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", v.strip())
    return tuple(int(x) for x in m.groups()) if m else None


LEVEL_CELLS = ("(patch)", "(minor)", "(major)")  # a format-2 Version cell of a change not landed (AC-358.6, AC-359.5)


def _changelog(prd) -> list[tuple[str, str | None, set[str]]]:
    """(Version cell, change number of its Change no. cell, the IDs its IDs cell names) of each section 14 row of a
    loaded Prd: on a format-2 PRD the columns its header row names (AC-358.6), else Version | Date | Change | IDs."""
    from prdlint.change import CHANGE_NO, cell_at, change_number, format_2, log_columns
    from prdlint.markdown import tables
    s14 = next((s for s in prd.sections if s.number == 14), None)
    fmt2 = format_2(prd)
    out = []
    for t in tables(s14.body) if s14 else []:
        cols = log_columns(t.header, fmt2)
        if cols["Version"] is None or cols["IDs"] is None:
            continue
        for r in t.rows:
            if len(r.cells) <= max(cols["Version"], cols["IDs"]):
                continue
            number = change_number(cell_at(r.cells, cols[CHANGE_NO])) if cols[CHANGE_NO] is not None else None
            out.append((r.cells[cols["Version"]].strip("` "), number,
                        set(brief.tokens(r.cells[cols["IDs"]].replace("`", "")))))
    return out


def _rows_above(prd, made: str) -> list[set[str]]:
    """The IDs cells of the section 14 rows above a member's made-from value (AC-358.2, AC-358.6)."""
    from prdlint.change import format_2
    rows = _changelog(prd)
    base = _vtuple(made)
    if not format_2(prd):
        return [ids for v, _, ids in rows if base is not None and (t := _vtuple(v)) is not None and t > base]
    if brief.CHANGE_NO.fullmatch(made):
        at = next((i for i, (_, number, _) in enumerate(rows) if number == made), None)
        return [ids for _, _, ids in rows[at + 1 if at is not None else 0:]]
    return [ids for v, _, ids in rows if v in LEVEL_CELLS or ((t := _vtuple(v)) is not None and t > base)]


def _report_lines(b: brief.Brief, own) -> list[str]:
    """The stale, unchecked and jargon lines of check (AC-358.2 to AC-358.4)."""
    c = brief._Ctx(b, own)
    lines: list[str] = []
    made = b.fm.get("made-from") if b.fm else None
    stale: list[str] = []
    unchecked: list[str] = []
    for tok in _cited(b):
        hit = _resolve(c, tok)
        if hit is None:
            continue
        m, ident = hit
        if not m.found:
            unchecked.append(tok)
            continue
        if not brief.made_from_ok(made):
            continue
        if m.prd not in made:
            stale.append(tok)
            continue
        prd = brief.load_member(m)
        found = brief.lookup(prd, ident)
        names = {ident} | ({found[0].id} if found and ident.startswith("AC-") else set())
        if any(names & ids for ids in _rows_above(prd, made[m.prd])):
            stale.append(tok)
    if stale:
        lines.append("stale: " + ", ".join(stale))
    lines += [f"unchecked: {tok} (member checkout not found)" for tok in unchecked]
    lines += [f"jargon: {word} at {n}" for n, _, word in _jargon(b, c)]
    return lines


def _vocabulary(c) -> list[str]:
    from prdlint import packs
    words: dict[str, str] = {}
    for m in c.members:
        if not m.found:
            continue
        prd = brief.load_member(m)
        for area in brief.member_areas(m, c.scope):
            pack = packs.pack_for(prd, area)
            for w in pack.vocabulary if pack else []:
                words.setdefault(w.lower(), w)
    return list(words.values())


def prose_lines(b: brief.Brief) -> dict[int, str]:
    """Body line -> its prose text: outside pack blocks, fenced code and the section Answers, HTML comments blanked."""
    code = brief.fenced(b)
    packed = brief.in_pack_lines(b)
    secs = brief.section_of(b)
    rows = brief.body_lines(b)
    kept = [(n, "" if n in code or n in packed or secs.get(n) == brief.ANSWERS or t.rstrip() == brief.ANSWERS else t)
            for n, t in rows]
    joined = "\n".join(t for _, t in kept)
    blanked = brief._COMMENT.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), joined).split("\n")
    return {n: t for (n, _), t in zip(kept, blanked)}


def _jargon(b: brief.Brief, c) -> list[tuple[int, int, str]]:
    words = _vocabulary(c)
    found = []
    for n, t in prose_lines(b).items():
        for w in words:
            for m in re.finditer(rf"(?<!\w){re.escape(w)}(?!\w)", t, re.I):
                found.append((n, m.start(), w))
    return sorted(found)


def cmd_check(args) -> int:
    path = _brief_file(args.brief)
    own = _own(path)
    b = brief.read(path)
    found = _finding_lines(args.brief, b, own)
    for line in found + _report_lines(b, own):
        print(line)
    return 1 if found else 0


# ---------------------------------------------------------------- scope

def _status_value(blk) -> str | None:
    for _, t in blk.lines:
        if t.startswith("Status:"):
            return t[len("Status:"):].strip()
    return None


def _block_text(prd, blk) -> list[str]:
    lines = prd.docs[blk.file].split("\n")
    end = max([blk.line] + [n for n, t in blk.lines if t.strip()])
    return lines[blk.line - 1:end]


def _glossary(prd) -> list[dict]:
    from prdlint.markdown import tables
    s3 = next((s for s in prd.sections if s.number == 3), None)
    return [{"term": r.cells[0].strip(), "meaning": r.cells[1].strip() if len(r.cells) > 1 else ""}
            for t in (tables(s3.body) if s3 else []) for r in t.rows if r.cells]


def _questions(prd) -> list[str]:
    out: list[str] = []
    s13 = next((s for s in prd.sections if s.number == 13), None)
    cur: list[str] | None = None
    for _, t in s13.body if s13 else []:
        if t.startswith("- "):
            cur = [t[2:].strip()]
            out.append(cur)
        elif cur is not None and t.strip() and t[:1] in (" ", "\t"):
            cur.append(t.strip())
        else:
            cur = None
    items = [" ".join(x for x in parts if x) for parts in out]
    for r in prd.assumptions:
        c = [x.strip() for x in r.cells]
        if len(c) >= 3 and (c[2] == "open" or c[2].startswith("awaiting")):
            items.append(f"{c[0].strip('`')}: {c[1]} ({c[2]})")
    return items


def _cited_part(prd, area: str) -> str:
    from prdlint import context
    items = context.build_pack(prd, area, None, "decide", 20, model.repo_root(prd.root), prd.root.as_posix())
    lines = context.render_text(items).split("\n")
    try:
        start = lines.index("## Cited")
    except ValueError:
        return ""
    rest = lines[start + 1:]
    stop = next((i for i, t in enumerate(rest) if t.startswith("## ")), len(rest))
    part = rest[:stop]
    while part and not part[0].strip():
        part.pop(0)
    while part and not part[-1].strip():
        part.pop()
    return "\n".join(part)


def _pack_of(prd, area: str) -> dict:
    from prdlint import packs
    ref = packs.profile(prd, area)[0]
    pack = packs.pack_for(prd, area)
    if pack is None:
        return {"name": ref.name, "version": ref.version, "source": ref.source, "guide": None, "render": None}, None
    guide, render = pack.brief
    return {"name": pack.name, "version": pack.version, "source": pack.source,
            "guide": str(guide.resolve()) if guide else None, "render": render}, pack


def _git_branch(path: Path) -> str:
    try:
        r = subprocess.run(["git", "branch", "--show-current"], cwd=path, capture_output=True, text=True, encoding="utf-8")
    except OSError:
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def _approval_waiting(prd) -> bool:
    from prdlint import gates
    gate = f"approval:{_git_branch(prd.root)}"
    try:
        return any(g.id == gate for g in gates.list_gates(prd, model.repo_root(prd.root)))
    except Exception:
        return False


def _state(c, b: brief.Brief | None, member_list) -> str:
    """AC-360.1 to AC-360.4."""
    for m in member_list:
        prd = brief.load_member(m)
        if prd.frontmatter.get("status") in ("Draft", "In review") or _approval_waiting(prd):
            return "proposed"
    blocks = []
    if b is not None:
        for tok in _cited(b):
            hit = _resolve(c, tok)
            if hit is None or not hit[0].found:
                continue
            found = brief.lookup(brief.load_member(hit[0]), hit[1])
            if found:
                blocks.append(found[0])
    else:
        for m in member_list:
            prd = brief.load_member(m)
            for area in brief.member_areas(m, c.scope):
                blocks += [blk for blk in prd.blocks if blk.file == f"features/{area}.md"]
    if any(blk.status in DEVELOPING for blk in blocks if blk.status != "removed"):
        return "in-development"
    return "live"


class RendererFailed(Exception):
    pass


def _run_renderer(pack, m: brief.Member, area: str, render: str, figures) -> dict:
    root = brief.repository_root(m.dir)
    words = [w.replace("${PACK}", str(pack.root.resolve())) for w in shlex.split(render)]  # a spaced folder stays one word
    words += ["--prd", Path(os.path.relpath(m.dir, root)).as_posix(), "--area", area]
    tmp = None
    try:
        if figures is not None:
            fd, tmp = tempfile.mkstemp(prefix="prd-brief-figures-", suffix=".json")
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(figures, fh, ensure_ascii=False)
            words += ["--figures", tmp]
        r = subprocess.run(words, cwd=root, capture_output=True)
    finally:
        if tmp:
            Path(tmp).unlink(missing_ok=True)
    why = lambda reason: RendererFailed(f"{PROG}: scope: pack {pack.name} renderer failed for area {area}: {reason}")  # noqa: E731
    if r.returncode == 1:
        return {"blocks": [], "figure_slots": []}
    if r.returncode != 0:
        raise why(f"exit {r.returncode}")
    try:
        obj = json.loads(r.stdout.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        obj = None
    if not (isinstance(obj, dict) and isinstance(obj.get("blocks"), list) and isinstance(obj.get("figure_slots"), list)):
        raise why("not a JSON object with blocks and figure_slots")
    for n, blk in enumerate(obj["blocks"], 1):
        if isinstance(blk, dict) and blk.get("kind") == "svg":
            problem = brief.svg_problem(str(blk.get("svg", "")))
            if problem:
                raise why(f"svg block {n} is not self-contained: {problem}")
    return {"blocks": obj["blocks"], "figure_slots": obj["figure_slots"]}


def block_lines(blocks: list) -> list[str]:
    """A pack block's lines from its renderer's blocks (AC-361.5)."""
    out: list[str] = []
    for i, blk in enumerate(blocks):
        if i:
            out.append("")
        kind = blk.get("kind")
        if kind == "svg":
            out += [f"**{blk.get('title', '')}**", "", *str(blk.get("svg", "")).rstrip("\n").split("\n")]
        elif kind == "table":
            head = f"**{blk.get('title', '')}**" + (" *(sample)*" if blk.get("placeholder") is True else "")
            cols = [str(c) for c in blk.get("columns") or []]
            out += [head, "", "| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
            out += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in blk.get("rows") or []]
        elif kind == "markdown":
            out += str(blk.get("markdown", "")).rstrip("\n").split("\n")
    return out


def _flow(made: dict) -> str:
    return "{" + ", ".join(f"{k}: {v}" for k, v in made.items()) + "}"


def _rewrite(b: brief.Brief, state: str, made: dict, rendered: dict[str, list]) -> str:
    """The brief with its state and made-from lines and its rendered pack blocks rewritten (AC-361.4)."""
    lines = list(b.lines)
    blocks, _ = brief.pack_blocks(b)
    for p in sorted((p for p in blocks if p.end is not None), key=lambda p: p.line, reverse=True):
        key = (p.pack, p.area)
        if key in rendered:
            lines[p.line:p.end - 1] = block_lines(rendered[key])
    if b.fm is not None:
        fm = lines[1:b.fm_end - 1]
        for key, value in (("state", state), ("made-from", _flow(made))):
            at = next((i for i, t in enumerate(fm) if re.match(rf"{re.escape(key)}\s*:", t)), None)
            if at is None:
                fm.append(f"{key}: {value}")
                continue
            end = at + 1
            while end < len(fm) and fm[end][:1] in (" ", "\t") and fm[end].strip():
                end += 1
            fm[at:end] = [f"{key}: {value}"]
        lines[1:b.fm_end - 1] = fm
    return "\n".join(lines)


def _made_from_value(prd) -> str | None:
    """A found member's made-from value: its `version`, or on a format-2 PRD whose section 14 holds a row whose Version
    cell is a level, the Change no. cell of the last such row (AC-359.5)."""
    from prdlint.change import format_2
    pending = [number for v, number, _ in _changelog(prd) if v in LEVEL_CELLS] if format_2(prd) else []
    return pending[-1] if pending and pending[-1] else prd.frontmatter.get("version")


def cmd_scope(args) -> int:
    prd_dir = Path(args.prd_dir)
    if not (prd_dir / "prd.md").is_file():
        raise Stop(f"{PROG}: scope: {args.prd_dir}: no prd.md")
    own = model.load(prd_dir)
    slug = own.frontmatter.get("prd", own.root.name)
    scope = args.scope
    if brief.is_area_scope(scope):
        if not (own.root / "features" / f"{scope}.md").is_file():
            raise Stop(f"{PROG}: scope: no area '{scope}' in {slug}")
    elif not (own.root / "changes" / f"{scope}.md").is_file() or scope not in own.change_sets:
        raise Stop(f"{PROG}: scope: no change-set record changes/{scope}.md in {slug}")
    member_list = brief.members(own, scope)
    for m in member_list:
        if not m.found:
            where = m.dir if m.dir is not None else Path(m.prd)
            raise Stop(f"{PROG}: scope: member {m.prd} not found at {where}")
    path = own.root / brief.BRIEFS_DIR / f"{scope}.md"
    exists = path.is_file()
    b = brief.read(path) if exists else None
    c = brief._Ctx(b if b is not None else brief.Brief(path, f"{brief.BRIEFS_DIR}/{scope}.md", "", []), own)
    c.scope, c.area = scope, brief.is_area_scope(scope)
    c._members = member_list
    state = _state(c, b, member_list)
    made = {}
    for m in member_list:
        made.setdefault(m.prd, _made_from_value(brief.load_member(m)))
    figures = b.fm.get("figures") if b is not None and b.fm is not None and "figures" in b.fm else None
    out_members = []
    rendered: dict[tuple[str, str], list] = {}
    for m in member_list:
        prd = brief.load_member(m)
        for area in brief.member_areas(m, scope):
            pack_info, pack = _pack_of(prd, area)
            blocks = [{"id": blk.id, "title": blk.title, "status": _status_value(blk), "text": "\n".join(_block_text(prd, blk))}
                      for blk in prd.blocks if blk.file == f"features/{area}.md"]
            entry = {"prd": m.prd, "dir": str(m.dir.resolve()), "version": prd.frontmatter.get("version"), "area": area,
                     "pack": pack_info, "blocks": blocks, "glossary": _glossary(prd), "questions": _questions(prd),
                     "cited": _cited_part(prd, area)}
            if pack is not None and pack_info["render"]:
                entry["renderer"] = _run_renderer(pack, m, area, pack_info["render"], figures)
                rendered[(pack_info["name"], area if m.own else f"{m.prd}:{area}")] = entry["renderer"]["blocks"]
            out_members.append(entry)
    if b is not None:
        text = _rewrite(b, state, made, rendered)
        if text != b.text:
            path.write_text(text, encoding="utf-8")
    sys.stdout.write(interface.dump("brief-scope", {"scope": scope, "brief": f"{brief.BRIEFS_DIR}/{scope}.md",
                                                    "exists": exists, "state": state, "made-from": made,
                                                    "members": out_members}))
    return 0


# ---------------------------------------------------------------- render

def _md():
    import markdown_it
    md = markdown_it.MarkdownIt("commonmark", {"html": False}).enable("table").disable("image")
    md.add_render_rule("link_open", lambda self, tokens, idx, options, env: "")  # a page that loads nothing: no href
    md.add_render_rule("link_close", lambda self, tokens, idx, options, env: "")
    return md


def _figure_html(item) -> str:
    if "rows" not in item:
        return html.escape(str(item.get("value", "")), quote=False)
    rows = item["rows"] if isinstance(item["rows"], dict) else {}
    cols = [str(c) for c in rows.get("columns") or []]
    width = max(len(cols), 1)
    out = ["<table>", "<thead><tr>" + "".join(f"<th>{html.escape(c, quote=False)}</th>" for c in cols) + "</tr></thead>", "<tbody>"]
    for row in rows.get("data") or []:
        out.append("<tr>" + "".join(f"<td>{html.escape(str(cell), quote=False)}</td>" for cell in row) + "</tr>")
    more = rows.get("more", item.get("more"))
    total = rows.get("total", item.get("total"))

    def summary(label: str, value) -> str:
        cells = [label] + [""] * (width - 2) + [str(value)] if width > 1 else [f"{label} {value}"]
        return "<tr>" + "".join(f"<td>{html.escape(c, quote=False)}</td>" for c in cells) + "</tr>"

    if isinstance(more, dict):
        out.append(summary(f"{more.get('rows')} more", more.get("total")))
    if total is not None:
        out.append(summary("Total", total))
    out += ["</tbody>", "</table>"]
    return "\n".join(out)


def _section_markdown(b: brief.Brief) -> list[tuple[str, str]]:
    """(heading text, Markdown source) of each of the seven sections, each comment and pack marker replaced by the line
    breaks it held: the text brief-pack-block judges (brief.page_parts)."""
    return [(h[3:], text) for _, h, text in brief.page_parts(b) if h in brief.SECTIONS]


def render_page(b: brief.Brief) -> str:
    md = _md()
    figures = {it["id"]: it for _, it, _ in brief.figure_items(b) if isinstance(it, dict) and isinstance(it.get("id"), str)}
    order: list[str] = []
    svg_store: list[str] = []

    def hold_svgs(text: str) -> str:
        for s in reversed(brief.svgs(text)):
            token = f"BRIEFSVGSLOT{len(svg_store)}X"
            svg_store.append(s.text)
            text = text[:s.at] + token + text[s.at + len(s.text):]
        return text

    def figure(m: re.Match) -> str:
        fid = m.group(1) or m.group(2)
        if fid not in order:
            order.append(fid)
        return f"{_figure_html(figures[fid])}<sup>{order.index(fid) + 1}</sup>"

    body = [f'<p class="state">{html.escape(BANNERS.get(str(b.fm.get("state")), ""), quote=False)}</p>']
    for heading, source in _section_markdown(b):
        rendered = md.render(hold_svgs(source))
        # one pass, left to right: footnotes number in the order of first reference (AC-362.6)
        rendered = re.sub(r"<p>\{\{(F\d+)\}\}</p>|\{\{(F\d+)\}\}", figure, rendered)
        for k, svg in enumerate(svg_store):
            token = f"BRIEFSVGSLOT{k}X"
            rendered = rendered.replace(f"<p>{token}</p>", svg).replace(token, svg)
        body.append(f"<section>\n<h2>{html.escape(heading, quote=False)}</h2>\n{rendered}</section>")
    if order:
        items = []
        for fid in order:
            it = figures[fid]
            text = f"{it['label']}: as of {it.get('as-of')}" + (f"; {it['source']}" if "source" in it else "")
            items.append(f"<li>{html.escape(str(text), quote=False)}</li>")
        body.append('<ol class="figures">\n' + "\n".join(items) + "\n</ol>")
    title = html.escape(str(b.fm.get("title", "")), quote=False)
    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(title=title, body="\n".join(body))


def cmd_render(args) -> int:
    path = _brief_file(args.brief)
    own = _own(path)
    out = Path(args.out).resolve()
    if out == own.root or own.root in out.parents:
        _err("refused: --out is inside the PRD folder")
        return 1
    b = brief.read(path)
    found = _finding_lines(args.brief, b, own)
    if found:
        for line in found:
            print(line)
        return 1
    page = render_page(b)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"wrote {args.out}")
    return 0


# ---------------------------------------------------------------- collect

def _collapse(text: str) -> str:
    return " ".join(text.split())


def _question_ids(b: brief.Brief, qid: str) -> list[str] | None:
    """The IDs of question `qid`'s open marker ([] for a noticed one or none), or None when the brief holds no `### qid`."""
    for q in brief.questions(b):
        if q.qid == qid:
            return brief.tokens(q.rest) if q.kind == "open" else []
    return None


def _cells(row: str) -> list[str]:
    """The cells of a table row, split at each `|` that no backslash escapes."""
    body = row.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", body)]


def page_text(b: brief.Brief, u: brief.Unit, md=None) -> str:
    """A paragraph, list item or table row's text as the page shows it (AC-363.3), white space collapsed: comments
    removed, Markdown formatting removed as render's Markdown reads it, a `value` figure's reference as its value with no
    footnote number, a `rows` figure's as nothing, and a table row's cells joined by one space."""
    md = md or _md()
    figures = {it["id"]: it for _, it, _ in brief.figure_items(b) if isinstance(it, dict) and isinstance(it.get("id"), str)}

    def figure(m: re.Match) -> str:
        it = figures.get(m.group(1))
        if it is None:
            return m.group(0)
        return "" if "rows" in it else html.escape(str(it.get("value", "")), quote=False)

    text = brief.without_comments(u.text)
    pieces = [md.renderInline(c) for c in _cells(text)] if u.kind == "table row" else [md.render(text)]
    shown = [html.unescape(re.sub(r"<[^>]*>", "", re.sub(r"\{\{(F\d+)\}\}", figure, p))) for p in pieces]
    return _collapse(" ".join(shown))


def _anchor(b: brief.Brief, units, anchor) -> tuple[str, str | None, list[str]]:
    """`units`: (unit, its page text) of each paragraph, list item and table row of the seven sections, in file order."""
    if isinstance(anchor, dict) and isinstance(anchor.get("question"), str) and "quote" not in anchor:
        ids = _question_ids(b, anchor["question"])
        if ids is not None:
            return "question", anchor["question"], ids
    elif isinstance(anchor, dict) and isinstance(anchor.get("quote"), str) and "question" not in anchor:
        quote = _collapse(anchor["quote"])
        for u, shown in units:
            if quote in shown:
                if u.question is not None:
                    ids = _question_ids(b, u.question)
                    return "question", u.question, ids or []
                return "claim", None, u.marker_ids() or []
    return "unanchored", None, []


def cmd_collect_answers(args, path: Path) -> int:
    shown = args.answers
    try:
        raw = Path(args.answers).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise Stop(f"{PROG}: collect: {shown}: cannot read")
    try:
        answers = json.loads(raw)
    except ValueError:
        raise Stop(f"{PROG}: collect: {shown}: not JSON")
    if not isinstance(answers, list):
        raise Stop(f"{PROG}: collect: {shown}: not a list")
    for n, a in enumerate(answers, 1):
        if not (isinstance(a, dict) and all(isinstance(a.get(k), str) for k in ("who", "when", "via", "text"))):
            raise Stop(f"{PROG}: collect: {shown}: answer {n} needs who, when, via and text as strings")
    b = brief.read(path)
    md = _md()
    units = [(u, page_text(b, u, md)) for u in brief.units(b) if u.section in brief.SECTIONS]
    items = []
    for n, a in enumerate(answers, 1):
        kind, question, ids = _anchor(b, units, a.get("anchor"))
        items.append({"n": n, "who": a["who"], "when": a["when"], "via": a["via"], "text": a["text"], "anchor": kind,
                      "question": question, "ids": ids})
    sys.stdout.write(interface.dump("brief-worklist", {"brief": b.scope(), "items": items}))
    return 0


def _where(item: dict) -> str:
    if item["anchor"] == "question":
        return str(item["question"])
    if item["anchor"] == "claim":
        return f"claim ({', '.join(str(i) for i in item['ids'])})" if item["ids"] else "claim"
    return "unanchored"


def cmd_collect_append(args, path: Path) -> int:
    shown = args.append
    try:
        raw = Path(args.append).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise Stop(f"{PROG}: collect: {shown}: cannot read")
    try:
        work = json.loads(raw)
    except ValueError:
        work = None
    if not (isinstance(work, dict) and isinstance(work.get("items"), list)):
        raise Stop(f"{PROG}: collect: {shown}: not a worklist")
    b = brief.read(path)
    scope = b.scope()
    if work.get("brief") != scope:
        raise Stop(f"{PROG}: collect: {shown}: the worklist is for {work.get('brief')}, not {scope}")
    for n, it in enumerate(work["items"], 1):
        if not (isinstance(it, dict) and isinstance(it.get("outcome"), str)):
            raise Stop(f"{PROG}: collect: {shown}: item {n} has no outcome")
    new = [f"- {_where(it)}, {it['who']}, {it['when']} ({it['via']}): {json.dumps(it['text'], ensure_ascii=False)} → {it['outcome']}"
           for it in work["items"]]
    lines = list(b.lines)
    heads = brief.headings(b)
    at = next((i for i, (_, h) in enumerate(heads) if h == brief.ANSWERS), None)
    if at is None:
        text = b.text + ("" if b.text.endswith("\n") or not b.text else "\n")
        text += "\n" + "\n".join([brief.ANSWERS, "", *new]) + "\n"
    else:
        start = heads[at][0]
        end = heads[at + 1][0] - 1 if at + 1 < len(heads) else len(lines)
        last = max(k for k in range(start, end + 1) if lines[k - 1].strip())
        lines[last:last] = new
        text = "\n".join(lines)
    path.write_text(text, encoding="utf-8")
    print(f"appended {len(new)} answers to {args.brief}")
    return 0


def cmd_collect(args) -> int:
    path = _brief_file(args.brief)
    if (args.answers is None) == (args.append is None):
        raise Stop(f"{PROG}: collect needs exactly one of --answers or --append")
    return cmd_collect_answers(args, path) if args.answers is not None else cmd_collect_append(args, path)


# ---------------------------------------------------------------- the command line

class _Parser(argparse.ArgumentParser):
    """Every usage error, a subcommand's included, ends with a `prd_brief.py: error:` line (AC-368.1)."""

    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, f"prd_brief.py: error: {message}\n")


def _parser() -> argparse.ArgumentParser:
    parser = _Parser(prog="prd_brief.py", description="Scope, check, render and collect a requester brief.")
    sub = parser.add_subparsers(dest="cmd", required=True, metavar="{scope,check,render,collect}")
    s = sub.add_parser("scope", help="print what a brief of an area or CS-nnn may say, and refresh an existing brief")
    s.add_argument("prd_dir")
    s.add_argument("scope")
    c = sub.add_parser("check", help="lint one brief file and report stale, unchecked and jargon lines")
    c.add_argument("brief")
    r = sub.add_parser("render", help="write the brief as one HTML page outside the PRD folder")
    r.add_argument("brief")
    r.add_argument("--out", required=True)
    k = sub.add_parser("collect", help="match answers to the brief, or append an approved worklist to its Answers")
    k.add_argument("brief")
    k.add_argument("--answers", metavar="FILE")
    k.add_argument("--append", metavar="WORKLIST")
    return parser


def main(argv: list[str]) -> int:
    try:
        args = _parser().parse_args(argv)
    except SystemExit as e:
        return 0 if e.code in (0, None) else 2
    try:
        return {"scope": cmd_scope, "check": cmd_check, "render": cmd_render, "collect": cmd_collect}[args.cmd](args)
    except (Stop, RendererFailed) as e:
        _err(str(e))
        return 2
    except Exception as e:
        _err(f"{PROG}: internal error: {type(e).__name__}: {e}")
        return 2


if __name__ == "__main__":
    for _stream in (sys.stdout, sys.stderr):
        _stream.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
