from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from PIL import Image  # noqa: E402

import gh_theme as gt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PILLOW = pytest.importorskip("PIL", reason="需要 Pillow")


# --------------------------------------------------------------------------- #
# 主题
# --------------------------------------------------------------------------- #
def test_parse_color_accepts_all_forms() -> None:
    assert gt.parse_color("#fff") == (255, 255, 255)
    assert gt.parse_color("#176b70") == (23, 107, 112)
    assert gt.parse_color("176b70") == (23, 107, 112)


def test_parse_color_rejects_garbage() -> None:
    with pytest.raises(ValueError):
        gt.parse_color("#12")
    with pytest.raises(ValueError):
        gt.parse_color("teal")


def test_theme_merges_partial_json() -> None:
    theme = gt.Theme.from_dict({"name": "x", "colors": {"accent": "#000000"}})
    assert theme.name == "x"
    assert theme.color("accent") == (0, 0, 0)
    # 没写的字段沿用默认，而不是 KeyError
    assert theme.color("paper") == gt.parse_color(gt.DEFAULT_THEME["colors"]["paper"])
    assert theme.canvas["grid_step"] == 34


def test_theme_unknown_color_names_the_key() -> None:
    """写错颜色名要报出键名，而不是 KeyError('x') 让人猜。"""
    theme = gt.Theme.from_dict({})
    with pytest.raises(KeyError) as exc:
        theme.color("acccent")
    assert "acccent" in str(exc.value)
    assert "accent" in str(exc.value)  # 列出可用键


def test_bundled_presets_load() -> None:
    presets = sorted((ROOT / "presets").glob("*.json"))
    assert presets, "presets/ 里至少要有主题"
    for path in presets:
        theme = gt.Theme.load(path)
        for key in ("paper", "ink", "grid", "accent"):
            assert theme.color(key) is not None


# --------------------------------------------------------------------------- #
# 字体
# --------------------------------------------------------------------------- #
def test_cjk_ratio_detects_chinese() -> None:
    assert gt._cjk_ratio("是什么") == 1.0
    assert gt._cjk_ratio("dot-icon") == 0.0
    assert 0 < gt._cjk_ratio("dot-icon 是什么") < 1


def test_missing_font_raises_with_instruction(monkeypatch) -> None:
    monkeypatch.setattr(gt, "DISPLAY_CANDIDATES", [("/nope/x.ttf", 0)])
    monkeypatch.setattr(gt, "GLOB_CANDIDATES", [])
    with pytest.raises(FileNotFoundError) as exc:
        gt.FontBook()
    assert "DOT_GH_THEME_FONT" in str(exc.value)


def test_title_font_switches_on_cjk(monkeypatch) -> None:
    fonts = gt.FontBook()
    latin = fonts.title(40, "dot-icon")
    cjk = fonts.title(40, "dot-icon 是什么")
    assert latin.getname() != cjk.getname()


def test_fit_size_shrinks_long_titles() -> None:
    fonts = gt.FontBook()
    wide = gt.fit_size(fonts, "dot-iconpack-apk", 96, 400)
    roomy = gt.fit_size(fonts, "dot-icon", 96, 900)
    assert wide < roomy <= 96
    assert wide >= 40


# --------------------------------------------------------------------------- #
# 画布元素
# --------------------------------------------------------------------------- #
def test_paper_grid_is_opaque(tmp_path: Path) -> None:
    """网格线必须是浅色，不能是半透明后被丢 Alpha 变成黑格。"""
    theme = gt.Theme.from_dict({})
    img = gt.paper(theme, (120, 120))
    assert img.size == (120, 120)
    grid = theme.color("grid")
    # 第 34 列就是一条网格线
    assert img.getpixel((34, 10))[:3] == grid
    assert img.getpixel((12, 10))[:3] == theme.color("paper")


def test_tilt_keeps_content_visible() -> None:
    img = Image.new("RGBA", (100, 100), (10, 20, 30, 255))
    out = gt.tilt(img, 8)
    assert out.size[0] > 100 and out.size[1] > 100
    assert out.getpixel((out.width // 2, out.height // 2))[3] == 255


def test_tile_panel_rejects_empty() -> None:
    theme = gt.Theme.from_dict({})
    with pytest.raises(ValueError):
        gt.tile_panel([], theme)


def test_demo_tiles_are_self_contained(tmp_path: Path) -> None:
    theme = gt.Theme.from_dict({})
    tiles = gt.demo_tiles(6, theme, cell=64, out_dir=tmp_path)
    assert len(tiles) == 6
    for p in tiles:
        assert p.is_file()
        with Image.open(p) as im:
            assert im.size == (64, 64)
            assert im.mode == "RGBA"


# --------------------------------------------------------------------------- #
# hero
# --------------------------------------------------------------------------- #
def test_hero_panels_layout(tmp_path: Path) -> None:
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    tiles = gt.demo_tiles(6, theme, cell=64, out_dir=tmp_path)
    img = gt.render_hero(
        theme, fonts,
        kicker="KICKER", title="demo", subtitles=["第一行", "第二行"],
        tag="TAG", tiles=tiles, layout="panels",
    )
    assert img.size == (1200, 1200)
    assert img.getpixel((30, 30))[:3] == theme.color("paper")


def test_hero_device_layout(tmp_path: Path) -> None:
    theme = gt.Theme.from_dict({"canvas": {"height": 900}})
    fonts = gt.FontBook()
    tiles = gt.demo_tiles(12, theme, cell=64, out_dir=tmp_path)
    img = gt.render_hero(
        theme, fonts, kicker="K", title="demo", subtitles=["x"], tag="", tiles=tiles, layout="device",
    )
    assert img.size == (1200, 900)


def test_hero_none_layout_has_no_panels(tmp_path: Path) -> None:
    theme = gt.Theme.from_dict({"canvas": {"height": 600}})
    fonts = gt.FontBook()
    img = gt.render_hero(
        theme, fonts, kicker="K", title="demo", subtitles=["x"], tag="", tiles=[], layout="none",
    )
    # 只有纸和字，底部不该出现白色面板
    assert img.getpixel((600, 560))[:3] == theme.color("paper")


def test_hero_unknown_layout_raises() -> None:
    theme = gt.Theme.from_dict({})
    with pytest.raises(ValueError):
        gt.render_hero(theme, gt.FontBook(), "k", "t", [], "", [], layout="carousel")


def test_title_fits_beside_swatch(tmp_path: Path) -> None:
    """带色板时标题必须缩到不重叠：取标题右端与色板左边之间的像素。"""
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    img = gt.render_hero(
        theme, fonts, kicker="K", title="a-very-long-repo-name-here", subtitles=["x"],
        tag="", tiles=gt.demo_tiles(2, theme, cell=64, out_dir=tmp_path), layout="none",
        swatch_keys=["accent", "rule", "extra", "rule"],
    )
    # 色板白底从 x=922 起，标题最多画到 84+772=856；860..918 必须是纸色
    for x in range(862, 918, 4):
        assert img.getpixel((x, 200))[:3] == theme.color("paper")


# --------------------------------------------------------------------------- #
# section SVG
# --------------------------------------------------------------------------- #
def test_section_svg_is_valid_xml_and_sized() -> None:
    theme = gt.Theme.from_dict({})
    svg = gt.section_svg(theme, "02", "WHAT IT IS", "这是什么")
    assert svg.startswith("<svg") and svg.rstrip().endswith("</svg>")
    assert 'width="1200"' in svg and 'height="138"' in svg
    assert "这是什么" in svg
    assert 'stroke-opacity=".05"' in svg  # 网格


def test_section_svg_escapes_markup() -> None:
    theme = gt.Theme.from_dict({})
    svg = gt.section_svg(theme, "03", "A & B", 'x < y "z"')
    assert "A &amp; B" in svg
    assert "x &lt; y &quot;z&quot;" in svg
    assert "< y" not in svg.replace("&lt; y", "")


def test_section_svg_uses_theme_colors() -> None:
    theme = gt.Theme.from_dict({"colors": {"accent": "#123456"}})
    svg = gt.section_svg(theme, "02", "K", "T")
    assert "#123456" in svg
    assert re.search(r'fill="#[0-9a-f]{6}"', svg)


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def run(argv: list[str]) -> int:
    return gt.main(argv)


def test_cli_hero_and_section(tmp_path: Path) -> None:
    theme_path = tmp_path / "t.json"
    theme_path.write_text(json.dumps({"colors": {"accent": "#176b70"}}), encoding="utf-8")
    out = tmp_path / "hero.png"
    assert run([
        "hero", "--theme", str(theme_path), "--kicker", "K", "--title", "demo",
        "--subtitle", "x", "--demo", "--out", str(out),
    ]) == 0
    assert out.is_file() and out.stat().st_size > 10_000

    sec = tmp_path / "s.svg"
    assert run([
        "section", "--theme", str(theme_path), "--index", "02", "--kicker", "K",
        "--title", "这是什么", "--out", str(sec),
    ]) == 0
    assert sec.is_file()


def test_cli_hero_without_tiles_errors(tmp_path: Path) -> None:
    theme_path = tmp_path / "t.json"
    theme_path.write_text("{}", encoding="utf-8")
    assert run([
        "hero", "--theme", str(theme_path), "--kicker", "K", "--title", "demo", "--out", str(tmp_path / "h.png"),
    ]) == 2


def test_cli_bad_theme_reports_error(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text('{"colors": {"accent": "not-a-color"}}', encoding="utf-8")
    assert run([
        "check", "--theme", str(bad),
    ]) == 2


def test_cli_check_prints_fonts(capsys) -> None:
    assert run(["check", "--theme", str(ROOT / "presets" / "paper-teal.json")]) == 0
    out = capsys.readouterr().out
    assert "paper-teal" in out
    assert "字体" in out
