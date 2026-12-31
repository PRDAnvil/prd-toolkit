"""Running a project's own programs (prdlint/projectrun.py)."""
from prdlint import projectrun


def test_run_gives_the_exit_code_of_a_command_run_from_the_repository_root(tmp_path, monkeypatch):
    """@prd T-599.13"""
    root, elsewhere = tmp_path / "repo", tmp_path / "elsewhere"
    root.mkdir()
    elsewhere.mkdir()
    here = root / "here"
    here.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    here.chmod(0o755)
    monkeypatch.chdir(elsewhere)

    commands = [["sh", "-c", "exit 0"], ["sh", "-c", "exit 3"], ["sh", "-c", "kill -TERM $$"], ["./here"],
                ["no-such-program-xyz"]]
    assert [projectrun.run(words, root) for words in commands] == [0, 3, 143, 0, None]
