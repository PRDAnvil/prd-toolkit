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


@given("B0", r'I 28: ["", "<svg><image title=\"a>b\" href=\"https://example.com/x.png\"/></svg>"]')
def test_svg_quoted_gt_does_not_end_tag(case_tmp):
    """@prd T-357.6"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:30: brief-pack-block: svg is not self-contained: external reference https://example.com/x.png",
    ])


@given("B0", r'I 28: ["", "<svg><scr<!-- -->ipt>x</scr<!-- -->ipt></svg>", "", '
       r'"<svg><image href=\"#a\" on<!-- -->load=\"x()\"/></svg>"]')
def test_svg_names_split_by_comments(case_tmp):
    """@prd T-357.7"""
    tmp = case_tmp
    for command in ("BRIEF check R", "BRIEF render R --out out.html"):
        assert_lines(run(tmp, command), 1, [
            "R:30: brief-pack-block: svg is not self-contained: script element",
            "R:32: brief-pack-block: svg is not self-contained: event attribute onload",
        ])
    assert not (tmp / "out.html").exists()


@given("B0", r'I 28: ["", "<svg><style>@import \"https://example.com/x.css\";</style></svg>", "", '
       r'"<svg><rect style=\"fill:red;background-image:image-set(&quot;https://example.com/x.png&quot; 1x)\"/></svg>", '
       r'"", "<svg><image href=\"#a\"><set attributeName=\"href\" to=\"https://example.com/x.png\"/></image></svg>"]')
def test_svg_loads_without_script_or_href(case_tmp):
    """@prd T-357.8"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:30: brief-pack-block: svg is not self-contained: import rule",
        "R:32: brief-pack-block: svg is not self-contained: image-set function",
        "R:34: brief-pack-block: svg is not self-contained: animated reference href",
    ])


@given("B0", r'I 28: ["", "<svg><p>x</p><style>a{}</style></svg>", "", '
       r'"<svg><meta http-equiv=\"refresh\" content=\"0;url=https://example.com/\"></svg>", "", "<svg><BR></svg>", '
       r'"", "<svg><path d=\"M0 0\"/></svg>"]')
def test_svg_html_breakout_elements(case_tmp):
    """@prd T-357.9"""
    tmp = case_tmp
    for command in ("BRIEF check R", "BRIEF render R --out out.html"):
        assert_lines(run(tmp, command), 1, [
            "R:30: brief-pack-block: svg is not self-contained: html element p",
            "R:32: brief-pack-block: svg is not self-contained: html element meta",
            "R:34: brief-pack-block: svg is not self-contained: html element br",
        ])
    assert not (tmp / "out.html").exists()


@given("B0", r'I 28: ["", "<svg><style>@&#105;mport \"https://example.com/x.css\";</style></svg>", "", '
       r'"<svg><rect style=\"background-image:image&#x2d;set(&quot;#a&quot; 1x)\"/></svg>", "", '
       r'"<svg><text>&lt;p&gt;</text></svg>"]')
def test_svg_character_references_decoded(case_tmp):
    """@prd T-357.10"""
    assert_lines(run(case_tmp, "BRIEF check R"), 1, [
        "R:30: brief-pack-block: svg is not self-contained: import rule",
        "R:32: brief-pack-block: svg is not self-contained: image-set function",
    ])
