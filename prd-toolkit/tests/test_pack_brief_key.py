"""A pack's optional `brief:` key: a guide for briefs, and an optional renderer command (briefs spec section 4)."""
from pathlib import Path

import pytest
from packs_fixture import write_pack

from prdlint import packs

TOOLKIT_PACKS = Path(packs.__file__).resolve().parents[2] / "packs"


@pytest.fixture(autouse=True)
def toolkit_080(monkeypatch):
    monkeypatch.setattr(packs, "toolkit_version", lambda: "0.8.0")


def _pack(tmp_path, brief, guide=True):
    folder = write_pack(tmp_path, "demo", "1.0.0", brief=brief)
    if guide:
        (folder / "brief.md").write_text("# How to brief a demo area\n", encoding="utf-8")
    return folder


def _error(folder):
    with pytest.raises(packs.ManifestError) as e:
        packs.load_manifest(folder, "demo@test")
    return str(e.value), e.value.key


def test_brief_key_accepted(tmp_path):
    folder = _pack(tmp_path, {"guide": "brief.md", "render": "uv run --script ${PACK}/r.py"})
    pack = packs.load_manifest(folder, "demo@test")
    assert pack.brief == (folder / "brief.md", "uv run --script ${PACK}/r.py")


def test_brief_guide_only(tmp_path):
    folder = _pack(tmp_path, {"guide": "brief.md"})
    assert packs.load_manifest(folder, "demo@test").brief == (folder / "brief.md", None)


def test_no_brief_key(tmp_path):
    folder = write_pack(tmp_path, "demo", "1.0.0")
    assert packs.load_manifest(folder, "demo@test").brief == (None, None)


def test_brief_must_be_a_mapping(tmp_path):
    assert _error(_pack(tmp_path, "brief.md")) == ("pack demo: pack.yaml: brief must be a mapping", "brief")


def test_brief_guide_required(tmp_path):
    assert _error(_pack(tmp_path, {"render": "x"})) == ("pack demo: pack.yaml: brief: guide is required", "brief")


def test_brief_guide_missing_file(tmp_path):
    assert _error(_pack(tmp_path, {"guide": "nope.md"})) == (
        "pack demo: pack.yaml: brief: nope.md is not a file in the pack", "brief")


def test_brief_guide_outside_the_pack(tmp_path):
    (tmp_path / "outside.md").write_text("x", encoding="utf-8")
    assert _error(_pack(tmp_path, {"guide": "../outside.md"})) == (
        "pack demo: pack.yaml: brief: ../outside.md is not a file in the pack", "brief")


def test_brief_render_must_be_string(tmp_path):
    assert _error(_pack(tmp_path, {"guide": "brief.md", "render": ["a"]})) == (
        "pack demo: pack.yaml: brief: render must be a string", "brief")


def test_brief_unknown_subkey(tmp_path):
    assert _error(_pack(tmp_path, {"guide": "brief.md", "colour": "red"})) == (
        "pack demo: pack.yaml: brief: 'colour' is not a brief key", "brief")


@pytest.mark.parametrize("name", ["service", "document"])
def test_builtin_packs_have_brief_guide(name):
    pack = packs.load_manifest(TOOLKIT_PACKS / name, "prd-toolkit")
    guide, render = pack.brief
    assert guide == TOOLKIT_PACKS / name / "brief.md" and guide.is_file() and render is None
