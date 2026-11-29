"""CS-001: the plugin changelog moved to CHANGELOG.md, and the plugin README keeps five sections; the unit tests
that read either follow the move (FR-270, FR-273)."""
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
TESTS = Path(__file__).parent
# The plugin README keeps Install, Commands and skills, Tests and evals, License and Credits; these guide sections
# left it for the docs site, and its changelog for CHANGELOG.md (CS-001).
LEFT = {"The prd command", "Lint CLI", "Help", "Status", "Practices", "Adopting an existing repo",
        "Confirming through the form", "Testing from the PRD", "Trace CLI", "Hooks and CI", "Edit hook", "Deploying",
        "Handling errors", "Publishing", "Technical view", "Links", "Change sets", "Packs", "Writing a pack",
        "Languages", "Judged cases", "Machine interface", "Decision inbox", "Known limits (0.8.5)",
        "Known limits (0.8.4)", "Known limits (0.8.2)", "Known limits (0.8.1)", "Known limits (0.8.0)",
        "Known limits (0.7.1)", "Known limits (0.7)", "Known limits (0.6)", "Assumption status `awaiting <who>`",
        "Changelog", "CLAUDE.md block", "READMEs and the Overview tab", "Folder layout"}
ENTRY = re.compile(r"(?m)^- \*\*[0-9]+\.[0-9]+\.[0-9]+:\*\*")


def unit_tests() -> list[Path]:
    """Every unit test source under tests/ (tests/prd/ is the tester's), this file aside."""
    return sorted(p for p in TESTS.glob("*.py") if p.resolve() != Path(__file__).resolve())


def reads_plugin_readme(src: str) -> bool:
    return re.search(r'ROOT\s*/\s*"README\.md"', src) is not None


def sections_read(src: str) -> set[str]:
    """The titles of the plugin README's sections a test source reads: a section() call on the README, a
    `## <title>` string it looks up or splits at, or a heading it looks up in the README's list of headings.
    A `## <title>` needle that a changelog entry quotes is not a read."""
    titles = set(re.findall(r'section\((?:README,\s*)?f?"(?:## )?([^"{}\\]+)"', src))
    titles |= set(re.findall(r'(?:index|find|count|split|startswith|between)\([^\n]*?"(?:\\n)?#{2,3} ([^"{}\\]+?)(?:\\n)?"',
                             src))
    titles |= set(re.findall(r'heads\.index\("([^"]+)"\)', src))
    return titles


def test_changelog_checks_read_the_changelog():
    """@prd T-270.4"""
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert ENTRY.search(changelog), "CHANGELOG.md holds the release entries"
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert not ENTRY.search(readme) and "\n## Changelog\n" not in readme
    for p in unit_tests():
        src = p.read_text(encoding="utf-8")
        assert "Changelog" not in sections_read(src), f"{p.name} reads the changelog from the README"
        if p.name.startswith("test_release_") and re.search(r'"- \*\*\{?[0-9a-z]', src):
            assert '"CHANGELOG.md"' in src, f"{p.name} checks a changelog entry without reading CHANGELOG.md"


def test_readme_checks_read_only_the_sections_it_keeps():
    """@prd T-273.10"""
    for p in unit_tests():
        src = p.read_text(encoding="utf-8")
        if not reads_plugin_readme(src):
            continue
        left = sorted(sections_read(src) & LEFT)
        assert not left, f"{p.name} reads README sections that moved to the docs site: {left}"
