"""The default timeout of a deploy command, read without waiting it out."""
from prdlint import deploy


def test_command_timeout_default_is_600_seconds():
    """@prd T-404.4: with no --timeout, a Run:, Check: or Rollback: command gets 600 s and the line's `(the default)`."""
    assert deploy.command_timeout(None) == (600, "the default")
