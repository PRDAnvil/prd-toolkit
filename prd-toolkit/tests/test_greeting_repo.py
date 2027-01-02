"""The greeting_repo eval scaffold's refusals. Building a state needs `uv` and the network, so each case's own scaffold.sh checks its state."""
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "evals/scaffolds/greeting_repo.py"


def _run(*args):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), *map(str, args)], capture_output=True, text=True)


def test_greeting_repo_refuses_a_non_empty_destination(tmp_path):
    (tmp_path / "x.txt").write_text("x", encoding="utf-8")
    r = _run(tmp_path)
    assert r.returncode != 0 and "refusing a non-empty destination" in r.stderr
    assert [p.name for p in tmp_path.iterdir()] == ["x.txt"]


def test_greeting_repo_refuses_an_unknown_state_and_names_them_all(tmp_path):
    r = _run(tmp_path / "new", "--state", "nope")
    assert r.returncode != 0 and not (tmp_path / "new").exists()
    assert r.stderr == ("usage: greeting_repo.py <dst> [--state python-verified|stack-added|version-pinned|reader-verified|"
                        "reader-misfit|page-asked|sources-added|tool-missing|format-1|reader-gap|version-stated|version-waits]\n")
