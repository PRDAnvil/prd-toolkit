#!/usr/bin/env python3
"""ci_local_narrow.py <base> - the integration test files a branch's changes call for (ci-local.sh --narrow).

Run from the repository root. Reads the branch's changed files against <base> (committed, staged,
unstaged and untracked), maps each one to an adopted area of docs/prd/prd-toolkit/adoption.md, and
prints the test files to run, relative to prd-toolkit/, one a line:

- tests/prd/test_<area>_*.py for every area a changed file belongs to: a file its Boundary claims,
  its features/<area>.md or test-cases/<area>.yaml, or one of its own test or support files;
- tests/prd/test_site_docs_*.py always;
- tests/prd/test_nfr_*.py when nfr.md or an nfr test changes.

A changed shared file prints the single line `tests/prd` (the whole suite) instead: anything under
contracts/, testing.md, the toolkit's pyproject.toml or uv.lock, a non-test file under
prd-toolkit/tests/ (conftest.py, fixtures, helpers), a <area>_support.py another area's tests
import, or a file under prd-toolkit/scripts/ that no adopted area's Boundary claims.

Every other changed file selects nothing: the vendored .prd-toolkit/ copy (test_vendored_copy.py keeps
it equal to the plugin, whose own files are mapped), unit tests, docs and the like.

stderr gets one line saying why: `narrowed: <areas>` or `full: <path> (<reason>)`.
"""
import re
import subprocess
import sys
from pathlib import Path

PRD = "docs/prd/prd-toolkit"
TESTS = "prd-toolkit/tests"
SUITE = f"{TESTS}/prd"
ALWAYS = "site-docs"
SHARED_FILES = {f"{PRD}/testing.md", "prd-toolkit/pyproject.toml", "prd-toolkit/uv.lock"}


def changed_files(base: str) -> list[str]:
    def git(*args):
        return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.splitlines()
    return sorted(set(git("diff", "--name-only", base)) | set(git("ls-files", "--others", "--exclude-standard")))


def adopted_areas(root: Path) -> dict[str, list[str]]:
    """Area name -> Boundary patterns, for every adopted row of adoption.md."""
    areas = {}
    for line in (root / PRD / "adoption.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[1] == "adopted":
            areas[cells[0]] = re.findall(r"`([^`]+)`", cells[2])
    return areas


def claims(pattern: str, path: str) -> bool:
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-2])
    return path == pattern


def file_area(stem: str, names: list[str]) -> str | None:
    """The area a tests/prd file belongs to: the longest area slot its name starts with (status-next before status)."""
    stem = stem.removeprefix("test_")
    best = None
    for name in names:
        slot = name.replace("-", "_")
        if (stem == slot or stem.startswith(slot + "_")) and (best is None or len(slot) > len(best.replace("-", "_"))):
            best = name
    return best


def shared_supports(suite: Path, names: list[str]) -> set[str]:
    """Support files (`<area>_support.py`) a file of another area imports."""
    shared = set()
    for f in suite.glob("*.py"):
        mine = file_area(f.stem.removesuffix("_support"), names)
        for mod in re.findall(r"^\s*(?:from|import)\s+(\w+_support)\b", f.read_text(encoding="utf-8"), re.M):
            if file_area(mod.removesuffix("_support"), names) != mine:
                shared.add(mod + ".py")
    return shared


def select(root: Path, changed: list[str]) -> tuple[list[str], str]:
    areas = adopted_areas(root)
    names = [*areas, "nfr"]
    suite = root / SUITE
    shared = shared_supports(suite, names)
    chosen = {ALWAYS}

    def full(path, why):
        return ["tests/prd"], f"full: {path} ({why})"

    for path in changed:
        if path.startswith(".prd-toolkit/"):
            continue
        if path.startswith(f"{PRD}/contracts/") or path in SHARED_FILES:
            return full(path, "shared file")
        m = re.fullmatch(rf"{PRD}/(features/(.+)\.md|test-cases/(.+)\.yaml|nfr\.md)", path)
        if m:
            area = m.group(2) or m.group(3) or "nfr"
            if area in names:
                chosen.add(area)
            continue
        if path.startswith(f"{SUITE}/"):
            name = path[len(SUITE) + 1:]
            if "/" not in name and name.endswith("_support.py") and name in shared:
                return full(path, "support file other areas import")
            area = file_area(Path(name).stem.removesuffix("_support"), names) if "/" not in name else None
            if area is None or not (name.startswith("test_") or name.endswith("_support.py")):
                return full(path, "shared test file")
            chosen.add(area)
            continue
        if path.startswith(f"{TESTS}/"):
            if re.fullmatch(rf"{TESTS}/test_[^/]*\.py", path):
                continue  # a unit test: test-unit runs it
            return full(path, "shared test file")
        owners = [a for a, pats in areas.items() if any(claims(p, path) for p in pats)]
        if owners:
            chosen.update(owners)
        elif path.startswith("prd-toolkit/scripts/"):
            return full(path, "no adopted area claims it")

    files = sorted(f"tests/prd/{f.name}" for f in suite.glob("test_*.py") if file_area(f.stem, names) in chosen)
    return files, "narrowed: " + " ".join(sorted(chosen))


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        sys.stderr.write("usage: ci_local_narrow.py <base>\n")
        return 2
    files, why = select(Path.cwd(), changed_files(argv[0]))
    sys.stderr.write(why + "\n")
    sys.stdout.write("".join(f + "\n" for f in files))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
