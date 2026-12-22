"""Move a scaffolded format-1 repository to format 2, with the ID ledger on a bare remote inside `.git/`.

Usage (inside the repository, on `main`, with a clean tree; never write into the plugin tree):
    python3 -B <this file> <repo> <prd dir> <landed|unreachable|unlanded-branch|main-moved>

landed           a bare remote `.git/origin.git` as `origin`; `prd change migrate`, its row approved as
                 `docs(prd): approve <slug> CH-001` and landed; main pushed. Format 2, one patch up, lint clean.
unreachable      `landed`, then `origin` repointed to `.git/gone.git`, which does not exist: every claim refuses
                 `cannot reach the remote origin: …; retry when it is reachable`.
unlanded-branch  `landed`, then the branch `prd/wording` (checked out) holding one approved wording change, its
                 §14 row `(patch)` under CH-002, not landed; main and origin/main untouched.
main-moved       `unlanded-branch`, then a second wording change (CH-003) landed from `prd/other` and pushed to
                 origin's main; `prd/wording` is checked out again, so its row lands one patch above CH-003's.

The remote lives inside `.git/`, so it is in no tree and `git status` never shows it. The repository's own git
config names the author `Eval <eval@example.com>`, so `prd change land` commits on a runner with no identity.
Every command runs the plugin's own `scripts/prd`; the scaffold's commits skip the repository's hooks, as
deploy_repo.commit does.

It first installs a uv-managed CPython 3.14 into the run's home. In an eval sandbox's fresh home the launcher's
`uv python find --system ">=3.11"` can settle on an interpreter for which uv builds the toolkit's
requirements from source (pydantic-core has no cp315 wheel), and `land`, whose commit runs the repository's
hooks, then fails, as does the session's every `prd` call. A managed 3.14 is the one it finds instead.
"""
import re
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2]
PRD = PLUGIN / "scripts" / "prd"
STATES = ("landed", "unreachable", "unlanded-branch", "main-moved")
IDENTITY = ("-c", "user.name=Eval", "-c", "user.email=eval@example.com")


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", *IDENTITY, *args], cwd=repo, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"git {' '.join(args)} failed:\n{r.stdout}{r.stderr}")
    return r.stdout


def prd(repo: Path, *args: str) -> str:
    r = subprocess.run(["sh", str(PRD), *args], cwd=repo, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"prd {' '.join(args)} failed ({r.returncode}):\n{r.stdout}{r.stderr}")
    return r.stdout


def commit(repo: Path, message: str, *paths: str) -> None:
    git(repo, "add", *paths)
    git(repo, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", message, "-m", "Refs: none (no behaviour change)")


def approve(repo: Path, prd_dir: str) -> str:
    """Put a dry-run record in place of the last row's `pending` and commit the approval; return its CH-nnn."""
    p = repo / prd_dir / "prd.md"
    text = p.read_text(encoding="utf-8")
    rows = re.findall(r"^\| \((?:patch|minor|major)\) \| (CH-\d{3,}) \|.*; pending \|", text, re.M)
    assert len(rows) == 1, rows
    p.write_text(text.replace("; pending |", "; no dry run (wording only) |"), encoding="utf-8")
    commit(repo, f"docs(prd): approve {Path(prd_dir).name} {rows[0]}", prd_dir)
    return rows[0]


def wording(repo: Path, prd_dir: str, heading: str, line: str, change: str) -> str:
    """Add one sentence under a prd.md heading, record it as a patch and approve it; return its CH-nnn."""
    p = repo / prd_dir / "prd.md"
    text = p.read_text(encoding="utf-8")
    m = re.search(rf"^{re.escape(heading)}.*\n\n", text, re.M)
    assert m, heading
    p.write_text(text[: m.end()] + line + "\n\n" + text[m.end():], encoding="utf-8")
    prd(repo, "change", "record", prd_dir, "--base", "HEAD", "--bump", "patch", "--change", change)
    return approve(repo, prd_dir)


def land_and_push(repo: Path, prd_dir: str) -> None:
    prd(repo, "change", "land", prd_dir)
    git(repo, "push", "-q", "origin", "HEAD:main")


def main(repo: Path, prd_dir: str, state: str) -> None:
    r = subprocess.run(["uv", "python", "install", "-q", "3.14"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"uv python install 3.14 failed:\n{r.stdout}{r.stderr}")
    assert git(repo, "branch", "--show-current").strip() == "main"
    assert not git(repo, "status", "--porcelain").strip()
    # The repository's own identity, for the commits `prd change land` makes here, the scaffold's and any later
    # one: a runner with no git identity cannot guess one (E-204). An ID claim sets its own author.
    git(repo, "config", "user.name", "Eval")
    git(repo, "config", "user.email", "eval@example.com")
    git(repo, "init", "-q", "--bare", ".git/origin.git")
    git(repo, "remote", "add", "origin", str(repo / ".git" / "origin.git"))
    git(repo, "push", "-q", "origin", "main")
    git(repo, "branch", "-q", "--set-upstream-to=origin/main", "main")
    prd(repo, "change", "migrate", prd_dir)
    approve(repo, prd_dir)
    land_and_push(repo, prd_dir)
    if state == "unreachable":
        git(repo, "remote", "set-url", "origin", str(repo / ".git" / "gone.git"))
        return
    if state in ("unlanded-branch", "main-moved"):
        git(repo, "checkout", "-q", "-b", "prd/wording")
        wording(repo, prd_dir, "## 2. ", "Every requirement here cites the ID it was claimed under.",
                "say that requirements cite their claimed IDs")
    if state == "main-moved":
        git(repo, "checkout", "-q", "-b", "prd/other", "main")
        wording(repo, prd_dir, "## 4. ", "The architecture below is the one deployed today.",
                "say that the architecture is the deployed one")
        land_and_push(repo, prd_dir)
        git(repo, "checkout", "-q", "prd/wording")
        git(repo, "branch", "-q", "-D", "prd/other")
    assert not git(repo, "status", "--porcelain").strip()


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[3] not in STATES:
        sys.exit(f"usage: ledger_repo.py <repo> <prd dir> <{'|'.join(STATES)}>")
    main(Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3])
