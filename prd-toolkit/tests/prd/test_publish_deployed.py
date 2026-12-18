"""The publish cases of the Business tab's Running in each environment part (test-cases/publish.yaml, AC-474.7)."""

from __future__ import annotations

from publish_support import (BU, COPY, REPLACE, S0, assert_exit, built, holds, page, run, steps,  # noqa: F401
                             tmp)


@steps(S0, COPY("s"),
       REPLACE("s/docs/prd/orders/operations.md",
               "| production | 1.0.0 | 3f2c1a9 | 2026-11-02 | 20261102T103000Z-production |",
               "| production | CH-004 | 3f2c1a9 | 2026-11-02 | 20261102T103000Z-production |"))
def test_publish_deployed_change_number_version(built):
    """@prd T-474.8"""
    tmp = built
    runs = [run(tmp, "PUBLISH render s/docs/prd/orders --out <tmp>/s.html")]
    for r in runs:
        assert_exit(r, 0)
    holds(BU(page(tmp / "s.html")),
          "<tbody><tr><td>production</td><td>CH-004</td><td>3f2c1a9</td><td>2026-11-02</td></tr></tbody>",
          "BU of <tmp>/s.html")
