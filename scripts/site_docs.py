# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0", "sqlglot>=25", "openapi-spec-validator>=0.7"]
# ///
"""Write the docs site's reference pages and What's new into a PRDAnvil/prdanvil_com checkout, from this
repository's sources. Exit 0 written or current, 1 --check found a page missing or differing, 2 cannot run."""
import argparse
import json
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
DOCS_FROM_SITE = "docs-site/src/content/docs"
GITHUB_BLOB = "https://github.com/PRDAnvil/prd-toolkit/blob/main/"

CLI = "docs/prd/prd-toolkit/contracts/cli.yaml"
CONFIG = "docs/prd/prd-toolkit/contracts/config.yaml"
ERRORS = "docs/prd/prd-toolkit/contracts/errors.yaml"
HELP = "prd-toolkit/references/help.yaml"
HELP_SCRIPT = "prd-toolkit/scripts/prd_help.py"
PRD_FORMAT = "prd-toolkit/references/prd-format.md"
CONTRACT_TYPES = "prd-toolkit/references/contract-types.md"
CHANGELOG = "prd-toolkit/CHANGELOG.md"

# The pages, in their order: (path from <docs>, title, source).
PAGES = (
    ("reference/cli.md", "CLI reference", CLI),
    ("reference/settings.md", "Settings", CONFIG),
    ("reference/error-codes.md", "Error codes", ERRORS),
    ("reference/prd-fields.md", "PRD fields", HELP),
    ("reference/lint-rules.md", "Lint rules", HELP),
    ("reference/prd-format.md", "PRD format", PRD_FORMAT),
    ("reference/contract-types.md", "Contract types", CONTRACT_TYPES),
    ("whats-new.md", "What's new", CHANGELOG),
)

# A copied reference's Source, and the stem of the page it becomes (AC-319.2).
REFERENCE_STEMS = {PRD_FORMAT: "prd-format", CONTRACT_TYPES: "contract-types"}

LINE_BREAK = re.compile(r"\r\n|\r|\n")
LINK = re.compile(r"\]\(([^)\s]+)\)")
VERSION_ENTRY = re.compile(r"^- \*\*[0-9]+\.[0-9]+\.[0-9]+:\*\*")


class Stop(Exception):
    """A run that cannot go on: its one stderr line, exit 2."""


def split_lines(text):
    """The lines of a text, split at each line break; a line break at the end starts no new line."""
    parts = LINE_BREAK.split(text)
    if len(parts) > 1 and parts[-1] == "":
        parts.pop()
    return parts


def escaped(value):
    """`str()` of the value, each `<` outside a code span written `&lt;`."""
    parts = str(value).split("`")
    unclosed = len(parts) % 2 == 0  # an odd number of backticks: the last part is no code span
    out = []
    for index, part in enumerate(parts):
        in_span = index % 2 == 1 and not (unclosed and index == len(parts) - 1)
        out.append(part if in_span else part.replace("<", "&lt;"))
    return "`".join(out)


def escaped_line(value):
    return LINE_BREAK.sub(" ", escaped(value))


def escaped_cell(value):
    return escaped_line(value).replace("|", "\\|")


def read_text(source):
    try:
        data = (REPO / source).read_bytes()
    except FileNotFoundError:
        raise Stop(f"site_docs: {source}: not found") from None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise Stop(f"site_docs: {source}: not UTF-8") from None


def read_yaml(source, empty_allowed):
    text = read_text(source)
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError:
        raise Stop(f"site_docs: {source}: not YAML") from None
    if isinstance(data, dict) or (empty_allowed and data is None):
        return data
    raise Stop(f"site_docs: {source}: not a mapping")


def read_help_catalogue():
    env = {key: value for key, value in os.environ.items() if key != "PRD_HELP_FILE"}
    run = subprocess.run(
        [sys.executable, str(REPO / HELP_SCRIPT), "--json"],
        cwd=REPO, env=env, stdin=subprocess.DEVNULL, capture_output=True,
    )
    if run.returncode != 0:
        raise Stop(f"site_docs: {HELP_SCRIPT} --json: exited {run.returncode}")
    try:
        catalogue = json.loads(run.stdout.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        catalogue = None
    if not (isinstance(catalogue, dict) and isinstance(catalogue.get("entries"), list)
            and isinstance(catalogue.get("rules"), dict)):
        raise Stop(f"site_docs: {HELP_SCRIPT} --json: printed no catalogue")
    return catalogue


def drop_empty_ends(lines):
    start, end = 0, len(lines)
    while start < end and lines[start] == "":
        start += 1
    while end > start and lines[end - 1] == "":
        end -= 1
    return lines[start:end]


def cli_body(cli):
    lines = []
    for script, value in cli.items():
        lines += [f"## {escaped_line(script)}", ""]
        if not isinstance(value, dict):
            lines += [escaped_line(value), ""]
            continue
        for part, part_value in value.items():
            lines += [f"### {escaped_line(part)}", ""]
            if isinstance(part_value, dict):
                lines += ["| Key | Value |", "|---|---|"]
                for key, item in part_value.items():
                    code = LINE_BREAK.sub(" ", str(key)).replace("|", "\\|")
                    lines.append(f"| `{code}` | {escaped_cell(item)} |")
            elif isinstance(part_value, list):
                lines += [f"- {escaped_line(item)}" for item in part_value]
            elif part == "invocation" and isinstance(part_value, str):
                lines += ["```text", *split_lines(part_value), "```"]
            else:
                lines.append(escaped_line(part_value))
            lines.append("")
    if lines:
        lines.pop()
    return lines


def settings_body(config):
    settings = config.get("settings") if isinstance(config, dict) else None
    if not isinstance(settings, dict) or not settings:
        return ["prd-toolkit reads no settings."]
    lines = ["| Setting | Type | Default | Environments | Owner |", "|---|---|---|---|---|"]
    for name, entry in settings.items():
        entry = entry if isinstance(entry, dict) else {}
        cells = []
        for key in ("type", "default", "environments", "owner"):
            if key not in entry:
                cells.append("")
            elif key == "environments" and isinstance(entry[key], dict):
                cells.append(escaped_cell(", ".join(f"{env}: {val}" for env, val in entry[key].items())))
            else:
                cells.append(escaped_cell(entry[key]))
        lines.append(f"| `{name}` | " + " | ".join(cells) + " |")
    return lines


def errors_body(errors):
    if not errors:
        return [
            "prd-toolkit defines no error codes: every script reports a failure as an exit code and a line on "
            "stderr, which the [CLI reference](../cli/) lists for each script."
        ]
    keys = ("meaning", "when", "status", "message", "log_level", "retryable", "metric")
    lines = [
        "| Code | Meaning | When | Status | Message | Log level | Retryable | Metric |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for code, entry in errors.items():
        entry = entry if isinstance(entry, dict) else {}
        cells = [escaped_cell(entry[key]) if key in entry else "" for key in keys]
        lines.append(f"| `{code}` | " + " | ".join(cells) + " |")
    return lines


def prd_fields_body(catalogue):
    blocks = []
    for entry in catalogue["entries"]:
        block = [f"## {entry['name']}", "", f"`{entry['key']}`", "",
                 *split_lines(escaped(entry["what"])), "", *split_lines(escaped(entry["why"]))]
        if entry.get("rules"):
            block += ["", *(f"- {escaped_line(rule)}" for rule in entry["rules"])]
        if entry.get("checked_by"):
            block += ["", "Checked by: " + ", ".join(f"`{rule}`" for rule in entry["checked_by"]) + "."]
        if entry.get("see"):
            block += ["", f"See: {escaped_line(entry['see'])}"]
        blocks.append(block)
    return join_blocks(blocks)


def lint_rules_body(catalogue):
    blocks = []
    for name in sorted(catalogue["rules"]):
        rule = catalogue["rules"][name]
        blocks.append([f"## {name}", "", f"Severity: {escaped_line(rule['severity'])}", "",
                       *split_lines(escaped(rule["description"]))])
    return join_blocks(blocks)


def join_blocks(blocks):
    lines = []
    for block in blocks:
        if lines:
            lines.append("")
        lines += block
    return lines


def rewrite_target(target, folder, page):
    if target.startswith(("http://", "https://", "mailto:", "#")):
        return target
    path, hash_, fragment = target.partition("#")
    if path.startswith("/"):
        return target
    resolved = posixpath.normpath(posixpath.join(folder, path))
    if resolved == "." or resolved.startswith(".."):
        return target
    if resolved in REFERENCE_STEMS:
        stem = REFERENCE_STEMS[resolved]
        address = f"../{stem}/" if page.startswith("reference/") else f"../reference/{stem}/"
    else:
        address = GITHUB_BLOB + resolved + ("/" if path.endswith("/") else "")
    return address + hash_ + fragment


def copied_body(text, folder, page):
    lines = split_lines(text)
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    lines = drop_empty_ends(lines)
    return [
        LINK.sub(lambda match: "](" + rewrite_target(match.group(1), folder, page) + ")", line)
        for line in lines
    ]


def front_matter(path, title):
    if path.is_file():
        lines = split_lines(path.read_bytes().decode("utf-8", errors="surrogateescape"))
        if lines and lines[0] == "---" and "---" in lines[1:]:
            return lines[: lines.index("---", 1) + 1]
    return ["---", f"title: {title}", "---"]


def page_bytes(path, title, source, body):
    notice = (f"<!-- Generated by scripts/site_docs.py of PRDAnvil/prd-toolkit from {source}. "
              "Edit the source, not this page. -->")
    lines = [*front_matter(path, title), "", notice, "", *body]
    return "".join(line + "\n" for line in lines).encode("utf-8", errors="surrogateescape")


def bodies():
    cli = read_yaml(CLI, empty_allowed=False)
    config = read_yaml(CONFIG, empty_allowed=True)
    errors = read_yaml(ERRORS, empty_allowed=True)
    catalogue = read_help_catalogue()
    prd_format = read_text(PRD_FORMAT)
    contract_types = read_text(CONTRACT_TYPES)
    changelog = read_text(CHANGELOG)
    if not any(VERSION_ENTRY.match(line) for line in split_lines(changelog)):
        raise Stop(f"site_docs: {CHANGELOG}: no version entry")
    return {
        "reference/cli.md": cli_body(cli),
        "reference/settings.md": settings_body(config),
        "reference/error-codes.md": errors_body(errors),
        "reference/prd-fields.md": prd_fields_body(catalogue),
        "reference/lint-rules.md": lint_rules_body(catalogue),
        "reference/prd-format.md": copied_body(prd_format, "prd-toolkit/references", "reference/prd-format.md"),
        "reference/contract-types.md": copied_body(contract_types, "prd-toolkit/references",
                                                   "reference/contract-types.md"),
        "whats-new.md": copied_body(changelog, "prd-toolkit", "whats-new.md"),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="site_docs.py", allow_abbrev=False,
        description="Write the docs site's reference pages into a PRDAnvil/prdanvil_com checkout.",
    )
    parser.add_argument("--site", metavar="PATH",
                        help="the site checkout, resolved against the working directory; "
                             "omitted, the prdanvil_com folder beside this repository")
    parser.add_argument("--check", action="store_true",
                        help="write nothing; name each page that is missing or differs")
    args = parser.parse_args(argv)

    site = Path(args.site).resolve() if args.site is not None else (REPO / ".." / "prdanvil_com").resolve()
    docs = site / DOCS_FROM_SITE
    if not docs.is_dir():
        print(f"site_docs: {docs}: not a folder; clone PRDAnvil/prdanvil_com beside this repository or pass --site",
              file=sys.stderr)
        return 2
    try:
        page_bodies = bodies()
    except Stop as stop:
        print(stop, file=sys.stderr)
        return 2

    texts = []
    for page, title, source in PAGES:
        path = docs / page
        texts.append((page, path, page_bytes(path, title, source, page_bodies[page])))

    printed = False
    for page, path, text in texts:
        current = path.read_bytes() if path.is_file() else None
        if current == text:
            continue
        if args.check:
            word = "missing" if not path.exists() else "differs"
            print(f"{word} {DOCS_FROM_SITE}/{page}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text)
            print(f"wrote {DOCS_FROM_SITE}/{page}")
        printed = True
        sys.stdout.flush()
    return 1 if args.check and printed else 0


if __name__ == "__main__":
    sys.exit(main())
