<!-- Format: references/prd-format.md, "practices.md". -->

# Practices

## Sources

| ID | Title | Location | Covers | Read | Decision |
|---|---|---|---|---|---|
| S-01 | Claude Code plugin manifest reference | https://code.claude.com/docs/en/plugins/manifest-reference | the plugin manifest, `plugin.json` | 2026-11-26 | approved |
| S-02 | Claude Code marketplace reference | https://code.claude.com/docs/en/plugins/marketplace-reference | the marketplace file, `marketplace.json` | 2026-11-26 | approved |
| S-03 | Semantic Versioning 2.0.0 | https://semver.org/ | release version numbers | 2026-11-26 | approved |
| S-04 | GitHub Docs: Organizing information with tables | https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-tables | Markdown tables | 2026-11-28 | approved |
| S-05 | GitHub Docs: Basic writing and formatting syntax | https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax | Markdown links and section anchors | 2026-11-28 | approved |
| S-06 | EARS: Easy Approach to Requirements Syntax (Alistair Mavin) | https://alistairmavin.com/ears/ | the EARS requirement patterns | 2026-11-28 | approved |

## Practices

| ID | Source | Object (glob) | Applies to | Practice |
|---|---|---|---|---|
| P-01 | S-01 | `prd-toolkit/.claude-plugin/**` | code | `prd-toolkit/.claude-plugin/` holds no file other than `plugin.json`. |
| P-02 | S-01 | `prd-toolkit/.claude-plugin/plugin.json` | code | The plugin manifest's `license` value is an SPDX license identifier. |
| P-03 | S-02 | `.claude-plugin/marketplace.json` | code | The marketplace's `prd-toolkit` entry has a relative-path `source` that starts with `./`. |
| P-04 | S-03 | `prd-toolkit/.claude-plugin/plugin.json` | code | The plugin manifest's `version` has no leading zero in any of its three numbers. |
| P-05 | S-03 | `prd-toolkit/.claude-plugin/plugin.json` | code | A pull request that changes a file under `prd-toolkit/skills/`, `prd-toolkit/commands/`, `prd-toolkit/agents/`, `prd-toolkit/hooks/`, `prd-toolkit/scripts/` or `prd-toolkit/templates/` also changes `version` in `prd-toolkit/.claude-plugin/plugin.json`. |
| P-06 | S-04 | `prd-toolkit/references/*.md` | code | Every pipe character that is content of a table cell in the file has a backslash before it. |
| P-07 | S-04 | `prd-toolkit/templates/prd/**/*.md` | code | Every pipe character that is content of a table cell in the file has a backslash before it. |
| P-08 | S-05 | `prd-toolkit/references/*.md` | code | Every link from the file to another file of this repository is a relative link. |
| P-09 | S-05 | `prd-toolkit/references/*.md` | code | The text of every Markdown link in the file sits on one line. |
| P-10 | S-05 | `prd-toolkit/references/*.md` | code | Every link in the file with a `#` fragment points at an anchor that a heading of its target file generates by GitHub's anchor rules. |
| P-11 | S-06 | `prd-toolkit/references/ears.md` | code | The file's guidance on combining patterns puts the `While` clause before the `When` clause. |
| P-12 | S-06 | - | prd | Each AC whose text before its first `shall` holds both a `While` clause and a `When` clause has the `While` clause first. |
| P-13 | S-06 | - | prd | Each AC's text before its first `shall` holds at most one `When` clause. |
