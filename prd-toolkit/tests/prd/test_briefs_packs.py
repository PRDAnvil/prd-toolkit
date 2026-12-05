"""Characterization tests of pack blocks and SVGs (features/briefs.md FR-357; test-cases/briefs.yaml)."""
from briefs_support import assert_lines, case_tmp, given, run  # noqa: F401


@given("B0", 'I 71: ["", "<!-- pack: service area=reports -->"]',
       'I 37: ["", "<!-- pack: service area=reports -->", "<!-- pack: service area=reports -->", "<!-- /pack -->", '
       '"<!-- /pack -->"]')
def test_blocks_not_flat_or_closed(case_tmp):
    """@prd T-357.1"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:40: brief-pack-block: pack block opened inside the pack block at line 39",
        "R:42: brief-pack-block: <!-- /pack --> closes no pack block",
        "R:78: brief-pack-block: pack block is not closed",
    ])


@given("B0", 'I 37: ["", "<!-- pack: drawn area=reports -->", "<!-- /pack -->", "", '
       '"<!-- pack: service area=import -->", "<!-- /pack -->"]')
def test_block_wrong_pack_or_area(case_tmp):
    """@prd T-357.2"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:39: brief-pack-block: pack block names pack 'drawn', but area 'reports' uses pack 'service'",
        "R:42: brief-pack-block: pack block names area 'import', which is not a member area",
    ])


@given("BCS", 'CI 18: ["", "<!-- pack: service area=billing:import -->", "<!-- /pack -->", "", '
       '"<!-- pack: service area=billing:nope -->", "<!-- /pack -->"]')
def test_block_member_area(case_tmp):
    """@prd T-357.3"""
    tmp = case_tmp
    assert_lines(run(tmp, "BRIEF check C", cwd=tmp / "up"), 1, [
        "C:23: brief-pack-block: pack block names area 'billing:nope', which is not a member area",
    ])


@given("B0", r'I 37: ["", "<!-- pack: service area=reports -->", "<svg><image href=\"https://example.com/x.png\"/></svg>", '
       r'"<svg onload=\"x()\"></svg>", "<svg><script>x</script></svg>", "<svg><use href=\"#a\"/></svg>", '
       r'"<svg><foreignObject/></svg>", "<!-- /pack -->"]')
def test_svg_not_self_contained(case_tmp):
    """@prd T-357.4"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:40: brief-pack-block: svg is not self-contained: external reference https://example.com/x.png",
        "R:41: brief-pack-block: svg is not self-contained: event attribute onload",
        "R:42: brief-pack-block: svg is not self-contained: script element",
        "R:44: brief-pack-block: svg is not self-contained: foreignObject element",
    ])


@given("B0", 'I 28: ["", "<svg><script>x</script></svg>"]')
def test_svg_outside_a_block(case_tmp):
    """@prd T-357.5"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, ["R:30: brief-pack-block: svg is not self-contained: script element"])
