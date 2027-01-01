"""Running a project's own programs (prdlint/projectrun.py)."""
import os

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


def test_environment_is_the_one_the_launcher_was_called_in_when_it_handed_that_on(monkeypatch):
    """@prd T-599.15"""
    monkeypatch.setenv("PATH", "/x")
    monkeypatch.setenv("VIRTUAL_ENV", "/y")
    monkeypatch.setenv("PRD_CALLER_PATH", "/a:/b")
    others = {name: value for name, value in os.environ.items()
              if name not in ("PATH", "VIRTUAL_ENV", "PRD_CALLER_PATH", "PRD_CALLER_VIRTUAL_ENV")}

    for given, expected in (("/c", {"VIRTUAL_ENV": "/c"}), ("", {}), (None, {})):
        if given is None:
            monkeypatch.delenv("PRD_CALLER_VIRTUAL_ENV")
        else:
            monkeypatch.setenv("PRD_CALLER_VIRTUAL_ENV", given)
        before = dict(os.environ)

        assert projectrun.environment() == {**others, "PATH": "/a:/b", **expected}
        assert dict(os.environ) == before
