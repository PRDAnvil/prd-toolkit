"""The links command's git time limit (FR-433), read without waiting it out."""
import pytest

from prdlint import links


@pytest.mark.parametrize("value", [None, "", "soon"], ids=["unset", "empty", "not-a-number"])
def test_limit_is_60_seconds_when_unset_empty_or_not_a_number(monkeypatch, value):
    """@prd T-433.6: PRD_LINKS_TIMEOUT unset, empty or `soon` gives a limit of 60."""
    if value is None:
        monkeypatch.delenv("PRD_LINKS_TIMEOUT", raising=False)
    else:
        monkeypatch.setenv("PRD_LINKS_TIMEOUT", value)
    assert links._timeout() == 60
