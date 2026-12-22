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


def make_png(path: Path, size: tuple[int, int] = (400, 260), color=(30, 120, 140)) -> Path:
    Image.new("RGB", size, color).save(path)
    return path


# --------------------------------------------------------------------------- #
# 主题与品牌 token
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


def test_default_theme_matches_paper_tokens() -> None:
    colors = gt.DEFAULT_THEME["colors"]
    assert colors["paper"] == "#f4f2ec"
    assert colors["grid"] == "#e9e6df"
    assert colors["ink"] == "#1f2429"
    assert colors["ink_soft"] == "#565e66"
    assert colors["rule"] == "#f5d547"
    assert gt.DEFAULT_THEME["canvas"]["pattern"] == "grid"
    assert "extra" not in colors


def test_bundled_presets_load() -> None:
    presets = sorted((ROOT / "presets").glob("*.json"))
    names = {p.stem for p in presets}
    assert {
        "paper-teal", "paper-amber", "paper-blue",
        "editorial-paper", "sketch-dot", "mono-ink", "blueprint",
    } <= names
    for path in presets:
        theme = gt.Theme.load(path)
        for key in ("paper", "ink", "ink_soft", "grid", "accent", "rule"):
            assert theme.color(key) is not None
        assert "extra" not in theme.colors
        assert gt.pattern_kind(theme) in ("grid", "dots", "none")
    for old in ("paper-teal", "paper-amber", "paper-blue"):
        theme = gt.Theme.load(ROOT / "presets" / f"{old}.json")
        assert theme.color("paper") == gt.parse_color("#f4f2ec")
        assert theme.color("ink") == gt.parse_color("#1f2429")
        assert theme.color("rule") == gt.parse_color("#f5d547")
        assert gt.pattern_kind(theme) == "grid"
    accents = {gt.Theme.load(p).color("accent") for p in presets}
    assert gt.parse_color("#176b70") in accents
    assert gt.parse_color("#b0582a") in accents
    assert gt.parse_color("#2c5aa0") in accents


def test_editorial_base_presets_match_spec() -> None:
    editorial = gt.Theme.load(ROOT / "presets" / "editorial-paper.json")
    assert editorial.color("paper") == gt.parse_color("#f4f2ec")
    assert editorial.color("accent") == gt.parse_color("#176b70")
    assert gt.pattern_kind(editorial) == "grid"

    sketch = gt.Theme.load(ROOT / "presets" / "sketch-dot.json")
    assert sketch.color("paper") == gt.parse_color("#f7f4ed")
    assert sketch.color("ink") == gt.parse_color("#1f2429")
    assert sketch.color("rule") == gt.parse_color("#f5d547")
    assert gt.pattern_kind(sketch) == "dots"
    assert sketch.canvas["dot_step"] == 26

    mono = gt.Theme.load(ROOT / "presets" / "mono-ink.json")
    assert mono.color("paper") == gt.parse_color("#f5f4f0")
    assert mono.color("ink") == gt.parse_color("#1a1c1e")
    assert gt.pattern_kind(mono) == "none"

    blueprint = gt.Theme.load(ROOT / "presets" / "blueprint.json")
    assert blueprint.color("paper") == gt.parse_color("#f0f4f8")
    assert blueprint.color("accent") == gt.parse_color("#2c5aa0")
    assert gt.pattern_kind(blueprint) == "grid"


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


def test_title_font_switches_on_cjk() -> None:
    fonts = gt.FontBook()
    latin = fonts.title(40, "dot-icon")
    cjk = fonts.title(40, "dot-icon 是什么")
    assert latin.getname() != cjk.getname()


def test_code_font_has_mono_role() -> None:
    fonts = gt.FontBook()
    assert fonts.mono(20).getname()
    assert fonts.code(20, "gh_theme.py").getname()
    assert fonts.code(20, "含中文的命令") is fonts.body(20)


def test_fit_size_shrinks_long_titles() -> None:
    fonts = gt.FontBook()
    wide = gt.fit_size(fonts, "dot-iconpack-apk", 96, 400)
    roomy = gt.fit_size(fonts, "dot-icon", 96, 900)
    assert wide < roomy <= 96
    assert wide >= 40


# --------------------------------------------------------------------------- #
# 画布元素
# --------------------------------------------------------------------------- #
def test_paper_grid_is_opaque() -> None:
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


def test_round_corners_makes_corners_transparent_and_keeps_center() -> None:
    img = Image.new("RGB", (200, 120), (244, 242, 236))
    out = gt.round_corners(img, radius=20, border=(220, 215, 205))
    assert out.mode == "RGBA"
    assert out.getpixel((0, 0))[3] == 0
    assert out.getpixel((100, 60))[3] == 255
    assert out.getpixel((100, 60))[:3] == (244, 242, 236)


def test_fit_image_preserves_aspect_ratio() -> None:
    src = Image.new("RGB", (800, 400), (0, 0, 0))
    out = gt.fit_image(src, 400, 400)
    assert out.size == (400, 200)


def test_window_card_adds_header_bar() -> None:
    content = Image.new("RGBA", (300, 200), (255, 255, 255, 255))
    card = gt.window_card(content, radius=20, border=(220, 215, 205))
    assert card.size == (300, 238)
    # 顶栏是浅暖灰，不是纯白内容
    assert card.getpixel((150, 10))[:3] != (255, 255, 255)
    # 内容区保持原样
    assert card.getpixel((150, 120))[:3] == (255, 255, 255)


# --------------------------------------------------------------------------- #
# 画幅
# --------------------------------------------------------------------------- #
def test_resolve_canvas_defaults_per_layout() -> None:
    theme = gt.Theme.from_dict({})
    assert gt.resolve_canvas(theme, "image") == (1200, 760)
    assert gt.resolve_canvas(theme, "terminal") == (1200, 760)
    assert gt.resolve_canvas(theme, "text-only") == (1200, 480)
    assert gt.resolve_canvas(theme, "panels") == (1200, 1200)
    assert gt.resolve_canvas(theme, "image", width=1000, height=600) == (1000, 600)
    assert gt.resolve_canvas(theme, "image", width=1280, ratio="2:1") == (1280, 640)
    assert gt.resolve_canvas(theme, "image", ratio="16:9") == (1200, 675)


def test_resolve_canvas_rejects_bad_ratio() -> None:
    theme = gt.Theme.from_dict({})
    with pytest.raises(ValueError):
        gt.resolve_canvas(theme, "image", ratio="bogus")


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


def test_hero_text_only_compacts_and_has_no_panels() -> None:
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    img = gt.render_hero(
        theme, fonts, kicker="K", title="demo", subtitles=["x"], tag="", tiles=[], layout="text-only",
    )
    assert img.size == (1200, 480)
    # 只有纸和字，底部不该出现白色面板
    assert img.getpixel((600, 440))[:3] == theme.color("paper")


def test_hero_none_alias_matches_text_only() -> None:
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    img = gt.render_hero(
        theme, fonts, kicker="K", title="demo", subtitles=["x"], tag="", tiles=[], layout="none",
    )
    assert img.size == (1200, 480)


def test_hero_unknown_layout_raises() -> None:
    theme = gt.Theme.from_dict({})
    with pytest.raises(ValueError):
        gt.render_hero(theme, gt.FontBook(), "k", "t", [], "", [], layout="carousel")


def test_hero_image_layout_embeds_own_image(tmp_path: Path) -> None:
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    shot = make_png(tmp_path / "shot.png", size=(1000, 500))
    img = gt.render_hero(
        theme, fonts, kicker="K", title="demo", subtitles=["x"], tag="",
        tiles=[], layout="image", images=[shot],
    )
    assert img.size == (1200, 760)
    # 图片是纯青蓝，卡片应出现在下半区
    found = sum(1 for x in range(200, 1000, 20) for y in range(400, 720, 20)
                if img.getpixel((x, y))[:3] == (30, 120, 140))
    assert found > 20


def test_hero_image_auto_selected_when_only_image(tmp_path: Path) -> None:
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    shot = make_png(tmp_path / "shot.png", size=(600, 300))
    img = gt.render_hero(
        theme, fonts, kicker="K", title="demo", subtitles=[], tag="",
        tiles=[], layout=None, images=[shot],
    )
    assert img.size == (1200, 760)


def test_hero_image_window_frame_renders(tmp_path: Path) -> None:
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    shot = make_png(tmp_path / "shot.png", size=(800, 400))
    img = gt.render_hero(
        theme, fonts, kicker="K", title="demo", subtitles=[], tag="",
        tiles=[], layout="image", images=[shot], frame="window",
    )
    assert img.size == (1200, 760)
    # 顶栏底色 (236, 232, 224) 应出现
    header = sum(1 for x in range(100, 1100, 10) for y in range(300, 740, 2)
                 if img.getpixel((x, y))[:3] == (236, 232, 224))
    assert header > 5


def test_hero_image_requires_image() -> None:
    theme = gt.Theme.from_dict({})
    with pytest.raises(ValueError):
        gt.render_hero(theme, gt.FontBook(), "K", "demo", [], "", [], layout="image")


def test_hero_cards_layout(tmp_path: Path) -> None:
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    a = make_png(tmp_path / "a.png", size=(480, 300), color=(23, 107, 112))
    b = make_png(tmp_path / "b.png", size=(480, 300), color=(176, 88, 42))
    img = gt.render_hero(
        theme, fonts, kicker="K", title="demo", subtitles=[], tag="",
        tiles=[], layout="cards", images=[a, b],
    )
    assert img.size == (1200, 760)
    colors = {img.getpixel((x, y))[:3] for x in range(100, 1100, 12) for y in range(380, 720, 12)}
    assert (23, 107, 112) in colors
    assert (176, 88, 42) in colors


def test_hero_cards_requires_two_images(tmp_path: Path) -> None:
    theme = gt.Theme.from_dict({})
    a = make_png(tmp_path / "a.png")
    with pytest.raises(ValueError):
        gt.render_hero(theme, gt.FontBook(), "K", "demo", [], "", [], layout="cards", images=[a])


def test_hero_terminal_layout_has_highlighted_prompt() -> None:
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    img = gt.render_hero(
        theme, fonts, kicker="K", title="demo", subtitles=["x"], tag="",
        tiles=[], layout="terminal", commands=["$ gh_theme.py hero --image shot.png", "-> out/hero.png"],
    )
    assert img.size == (1200, 760)
    rule = theme.color("rule")
    # 终端卡里应有明黄荧光笔色的命令高亮
    hits = sum(1 for x in range(100, 1100, 4) for y in range(380, 720, 2)
               if img.getpixel((x, y))[:3] == rule)
    assert hits > 15
    # 墨色卡片底
    dark = sum(1 for x in range(100, 1100, 20) for y in range(380, 720, 20)
               if img.getpixel((x, y))[:3] == theme.color("ink"))
    assert dark > 5


def test_hero_terminal_requires_command() -> None:
    theme = gt.Theme.from_dict({})
    with pytest.raises(ValueError):
        gt.render_hero(theme, gt.FontBook(), "K", "demo", [], "", [], layout="terminal")


def test_hero_respects_width_height_ratio() -> None:
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    img = gt.render_hero(
        theme, fonts, kicker="K", title="demo", subtitles=[], tag="",
        tiles=[], layout="text-only", width=1280, height=640,
    )
    assert img.size == (1280, 640)
    img2 = gt.render_hero(
        theme, fonts, kicker="K", title="demo", subtitles=[], tag="",
        tiles=[], layout="text-only", width=1280, ratio="2:1",
    )
    assert img2.size == (1280, 640)


def test_swatch_is_optional(tmp_path: Path) -> None:
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    plain = gt.render_hero(theme, fonts, "K", "demo", [], "", [], layout="text-only")
    assert plain.getpixel((1105, 175))[:3] == theme.color("paper")
    with_swatch = gt.render_hero(
        theme, fonts, "K", "demo", [], "", [], layout="text-only",
        swatch_keys=["accent", "rule", "ink", "rule"],
    )
    # 色板区域应有 accent 色块
    accent = theme.color("accent")
    hits = sum(1 for x in range(900, 1120, 4) for y in range(80, 300, 4)
               if with_swatch.getpixel((x, y))[:3] == accent)
    assert hits > 20


def test_title_fits_beside_swatch(tmp_path: Path) -> None:
    """带色板时标题必须缩到不重叠：取标题右端与色板左边之间的像素。"""
    theme = gt.Theme.from_dict({})
    fonts = gt.FontBook()
    img = gt.render_hero(
        theme, fonts, kicker="K", title="a-very-long-repo-name-here", subtitles=["x"],
        tag="", tiles=gt.demo_tiles(2, theme, cell=64, out_dir=tmp_path), layout="text-only",
        swatch_keys=["accent", "rule", "ink", "rule"],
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
    assert "#f5d547" in svg  # 短线用明黄荧光笔色
    assert "#1f2429" in svg  # 墨色
    assert "<image" not in svg


def test_section_svg_can_disable_swatch() -> None:
    theme = gt.Theme.from_dict({})
    with_swatch = gt.section_svg(theme, "02", "K", "T", show_swatch=True)
    without = gt.section_svg(theme, "02", "K", "T", show_swatch=False)
    assert 'fill="{accent}"' in with_swatch or "<rect" in with_swatch
    assert "<rect x=\"46\" y=\"46\" width=\"38\" height=\"38\" rx=\"11\"" in with_swatch
    assert "<rect x=\"46\" y=\"46\"" not in without
    assert len(without) < len(with_swatch)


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
        "--subtitle", "x", "--layout", "panels", "--demo", "--out", str(out),
    ]) == 0
    assert out.is_file() and out.stat().st_size > 10_000

    sec = tmp_path / "s.svg"
    assert run([
        "section", "--theme", str(theme_path), "--index", "02", "--kicker", "K",
        "--title", "这是什么", "--out", str(sec),
    ]) == 0
    assert sec.is_file()


def test_cli_hero_without_tiles_no_longer_errors(tmp_path: Path) -> None:
    """旧痛点：不传图标就 exit 2；现在自动落到紧凑 text-only。"""
    theme_path = tmp_path / "t.json"
    theme_path.write_text("{}", encoding="utf-8")
    out = tmp_path / "h.png"
    assert run([
        "hero", "--theme", str(theme_path), "--kicker", "K", "--title", "demo", "--out", str(out),
    ]) == 0
    assert out.is_file()
    with Image.open(out) as im:
        assert im.size == (1200, 480)


def test_cli_hero_image_and_rounded_transparent_corners(tmp_path: Path) -> None:
    shot = make_png(tmp_path / "shot.png", size=(900, 480))
    out = tmp_path / "hero.png"
    assert run([
        "hero", "--theme", str(ROOT / "presets" / "paper-blue.json"),
        "--kicker", "DOT · DESKTOP", "--title", "dot-studio",
        "--subtitle", "一句话说清。", "--image", str(shot), "--out", str(out),
    ]) == 0
    assert out.is_file()
    with Image.open(out) as im:
        assert im.size == (1200, 760)
        rgba = im.convert("RGBA")
        assert rgba.getpixel((0, 0))[3] == 0


def test_cli_hero_image_window_frame(tmp_path: Path) -> None:
    shot = make_png(tmp_path / "shot.png", size=(900, 480))
    out = tmp_path / "hero.png"
    assert run([
        "hero", "--theme", str(ROOT / "presets" / "paper-blue.json"),
        "--kicker", "K", "--title", "demo", "--layout", "image",
        "--frame", "window", "--image", str(shot), "--out", str(out),
    ]) == 0
    assert out.is_file()


def test_cli_hero_cards_needs_two(tmp_path: Path) -> None:
    a = make_png(tmp_path / "a.png")
    out = tmp_path / "hero.png"
    assert run([
        "hero", "--theme", str(ROOT / "presets" / "paper-teal.json"),
        "--kicker", "K", "--title", "demo", "--layout", "cards",
        "--image", str(a), "--out", str(out),
    ]) == 2
    b = make_png(tmp_path / "b.png")
    assert run([
        "hero", "--theme", str(ROOT / "presets" / "paper-teal.json"),
        "--kicker", "K", "--title", "demo", "--layout", "cards",
        "--image", str(a), "--image", str(b), "--out", str(out),
    ]) == 0


def test_cli_hero_terminal(tmp_path: Path) -> None:
    out = tmp_path / "hero.png"
    assert run([
        "hero", "--theme", str(ROOT / "presets" / "paper-blue.json"),
        "--kicker", "DOT · SKILL", "--title", "dot-github-theme",
        "--layout", "terminal", "--command", "$ python3 scripts/gh_theme.py hero",
        "--command", "-> out/hero.png", "--out", str(out),
    ]) == 0
    assert out.is_file()


def test_cli_hero_text_only_and_none_alias(tmp_path: Path) -> None:
    out = tmp_path / "hero.png"
    assert run([
        "hero", "--theme", str(ROOT / "presets" / "paper-amber.json"),
        "--kicker", "K", "--title", "demo", "--layout", "text-only", "--out", str(out),
    ]) == 0
    assert out.is_file()
    assert run([
        "hero", "--theme", str(ROOT / "presets" / "paper-amber.json"),
        "--kicker", "K", "--title", "demo", "--layout", "none", "--out", str(out),
    ]) == 0


def test_cli_hero_panels_requires_tiles(tmp_path: Path) -> None:
    theme_path = tmp_path / "t.json"
    theme_path.write_text("{}", encoding="utf-8")
    assert run([
        "hero", "--theme", str(theme_path), "--kicker", "K", "--title", "demo",
        "--layout", "panels", "--out", str(tmp_path / "h.png"),
    ]) == 2


def test_cli_hero_ratio_and_demo_image(tmp_path: Path) -> None:
    out = tmp_path / "hero.png"
    assert run([
        "hero", "--theme", str(ROOT / "presets" / "paper-teal.json"),
        "--kicker", "K", "--title", "demo", "--layout", "image", "--demo",
        "--ratio", "2:1", "--out", str(out),
    ]) == 0
    with Image.open(out) as im:
        assert im.size == (1200, 600)


def test_cli_section_no_swatch(tmp_path: Path) -> None:
    sec = tmp_path / "s.svg"
    assert run([
        "section", "--theme", str(ROOT / "presets" / "paper-teal.json"),
        "--index", "02", "--kicker", "K", "--title", "T", "--no-swatch", "--out", str(sec),
    ]) == 0
    assert 'fill="#f5d547"' in sec.read_text(encoding="utf-8")
    assert sec.stat().st_size < 1400


def test_cli_bad_theme_reports_error(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text('{"colors": {"accent": "not-a-color"}}', encoding="utf-8")
    assert run(["check", "--theme", str(bad)]) == 2


def test_cli_check_prints_fonts(capsys) -> None:
    assert run(["check", "--theme", str(ROOT / "presets" / "paper-teal.json")]) == 0
    out = capsys.readouterr().out
    assert "paper-teal" in out
    assert "字体" in out


# --------------------------------------------------------------------------- #
# 底纹：grid / dots / none
# --------------------------------------------------------------------------- #
def test_paper_dots_pattern() -> None:
    theme = gt.Theme.from_dict({
        "canvas": {"pattern": "dots", "dot_step": 26},
        "colors": {"paper": "#f7f4ed", "grid": "#ded9cc"},
    })
    img = gt.paper(theme, (120, 120))
    # 26/2 = 13 处有点；相邻两点之间是纸色
    assert img.getpixel((13, 13))[:3] == theme.color("grid")
    assert img.getpixel((26, 13))[:3] == theme.color("paper")
    assert img.getpixel((39, 13))[:3] == theme.color("grid")


def test_paper_none_pattern_has_no_texture() -> None:
    theme = gt.Theme.from_dict({"canvas": {"pattern": "none"}})
    img = gt.paper(theme, (120, 120))
    assert img.getpixel((34, 10))[:3] == theme.color("paper")
    assert img.getpixel((60, 60))[:3] == theme.color("paper")


def test_paper_unknown_pattern_raises() -> None:
    theme = gt.Theme.from_dict({"canvas": {"pattern": "stripes"}})
    with pytest.raises(ValueError):
        gt.paper(theme, (40, 40))


def test_section_svg_patterns() -> None:
    grid = gt.Theme.from_dict({"canvas": {"pattern": "grid"}})
    dots = gt.Theme.from_dict({"canvas": {"pattern": "dots", "dot_step": 26}})
    none = gt.Theme.from_dict({"canvas": {"pattern": "none"}})
    grid_svg = gt.section_svg(grid, "02", "K", "T")
    dots_svg = gt.section_svg(dots, "02", "K", "T")
    none_svg = gt.section_svg(none, "02", "K", "T")
    assert 'stroke-opacity=".05"' in grid_svg
    assert "<circle" in dots_svg and 'fill-opacity=".10"' in dots_svg
    assert "<pattern" not in none_svg
    assert len(none_svg) < len(grid_svg) < 1600
    assert len(dots_svg) < 1600


# --------------------------------------------------------------------------- #
# 暗色派生与 --dual
# --------------------------------------------------------------------------- #
def test_dark_theme_derivation() -> None:
    light = gt.Theme.load(ROOT / "presets" / "paper-teal.json")
    dark = gt.dark_theme(light)
    assert dark.color("paper") == gt.parse_color("#16181a")
    assert dark.color("grid") == gt.parse_color("#23272c")
    assert dark.color("ink") == gt.parse_color("#edeae2")
    assert dark.color("ink_soft") == gt.parse_color("#a8adb5")
    assert dark.color("accent") != light.color("accent")  # 提亮以保持可读性
    assert gt.luminance(dark.color("accent")) > gt.luminance(light.color("accent"))
    assert dark.layout["border"] == "#2c3036"
    assert gt.is_dark(dark) and not gt.is_dark(light)
    # 不污染原主题
    assert light.color("paper") == gt.parse_color("#f4f2ec")


def test_picture_snippet_contains_both_modes() -> None:
    snippet = gt.picture_snippet("a/hero-light.png", "a/hero-dark.png", alt="demo")
    assert "<picture>" in snippet and "</picture>" in snippet
    assert 'media="(prefers-color-scheme: dark)"' in snippet
    assert 'media="(prefers-color-scheme: light)"' in snippet
    assert 'srcset="a/hero-dark.png"' in snippet
    assert 'srcset="a/hero-light.png"' in snippet
    assert 'src="a/hero-light.png"' in snippet
    assert 'alt="demo"' in snippet


def test_cli_hero_dual(tmp_path: Path, capsys) -> None:
    out = tmp_path / "hero.png"
    assert run([
        "hero", "--theme", str(ROOT / "presets" / "editorial-paper.json"),
        "--kicker", "K", "--title", "demo", "--layout", "text-only",
        "--dual", "--out", str(out),
    ]) == 0
    light = tmp_path / "hero-light.png"
    dark = tmp_path / "hero-dark.png"
    assert light.is_file() and dark.is_file()
    assert not out.exists()
    with Image.open(light) as im:
        rgba = im.convert("RGBA")
        assert im.size == (1200, 480)
        assert rgba.getpixel((600, 300))[:3] == gt.parse_color("#f4f2ec")
    with Image.open(dark) as im:
        rgba = im.convert("RGBA")
        assert rgba.getpixel((600, 300))[:3] == gt.parse_color("#16181a")
    stdout = capsys.readouterr().out
    assert "prefers-color-scheme: dark" in stdout
    assert "prefers-color-scheme: light" in stdout
    assert "hero-dark.png" in stdout and "hero-light.png" in stdout


def test_cli_section_dual(tmp_path: Path, capsys) -> None:
    out = tmp_path / "sec.svg"
    assert run([
        "section", "--theme", str(ROOT / "presets" / "sketch-dot.json"),
        "--index", "02", "--kicker", "K", "--title", "这是什么",
        "--dual", "--out", str(out),
    ]) == 0
    light = tmp_path / "sec-light.svg"
    dark = tmp_path / "sec-dark.svg"
    assert light.is_file() and dark.is_file()
    assert "#f7f4ed" in light.read_text(encoding="utf-8")
    assert "#16181a" in dark.read_text(encoding="utf-8")
    stdout = capsys.readouterr().out
    assert "<picture>" in stdout and "sec-dark.svg" in stdout


# --------------------------------------------------------------------------- #
# badges / footer SVG 组件
# --------------------------------------------------------------------------- #
def test_badges_svg_is_lightweight_and_uses_theme() -> None:
    theme = gt.Theme.load(ROOT / "presets" / "editorial-paper.json")
    svg = gt.badges_svg(theme, ["License:MIT", "Python:3.10+", "Style:Paper"])
    assert svg.startswith("<svg") and svg.rstrip().endswith("</svg>")
    assert len(svg.encode("utf-8")) < 2048
    assert "License" in svg and "MIT" in svg
    assert "Python" in svg and "3.10+" in svg
    assert "#176b70" in svg  # accent
    assert "#f4f2ec" in svg  # paper


def test_badges_svg_requires_items() -> None:
    theme = gt.Theme.from_dict({})
    with pytest.raises(ValueError):
        gt.badges_svg(theme, [])


def test_badges_svg_escapes_markup() -> None:
    theme = gt.Theme.from_dict({})
    svg = gt.badges_svg(theme, ["A & B:<x>"])
    assert "A &amp; B" in svg and "&lt;x&gt;" in svg


def test_cli_badges_dual(tmp_path: Path, capsys) -> None:
    out = tmp_path / "badges.svg"
    assert run([
        "badges", "--theme", str(ROOT / "presets" / "blueprint.json"),
        "--item", "License:MIT", "--item", "Style:Paper",
        "--dual", "--out", str(out),
    ]) == 0
    light = tmp_path / "badges-light.svg"
    dark = tmp_path / "badges-dark.svg"
    assert light.is_file() and dark.is_file()
    assert light.stat().st_size < 2048 and dark.stat().st_size < 2048
    assert "#f0f4f8" in light.read_text(encoding="utf-8")
    assert "#16181a" in dark.read_text(encoding="utf-8")
    stdout = capsys.readouterr().out
    assert "<picture>" in stdout and "badges-dark.svg" in stdout


def test_cli_badges_without_items_errors(tmp_path: Path) -> None:
    assert run(["badges", "--out", str(tmp_path / "b.svg")]) == 2


def test_footer_svg_text_and_plain() -> None:
    theme = gt.Theme.load(ROOT / "presets" / "editorial-paper.json")
    with_text = gt.footer_svg(theme, "Crafted with paper & ink")
    assert len(with_text.encode("utf-8")) < 1024
    assert "Crafted with paper &amp; ink" in with_text
    assert "#176b70" in with_text
    plain = gt.footer_svg(theme, "")
    assert len(plain.encode("utf-8")) < 1024
    assert "<circle" in plain and "<text" not in plain
    assert 'width="1200"' in plain


def test_cli_footer_dual(tmp_path: Path, capsys) -> None:
    out = tmp_path / "footer.svg"
    assert run([
        "footer", "--theme", str(ROOT / "presets" / "mono-ink.json"),
        "--text", "Crafted with paper & ink",
        "--dual", "--out", str(out),
    ]) == 0
    light = tmp_path / "footer-light.svg"
    dark = tmp_path / "footer-dark.svg"
    assert light.is_file() and dark.is_file()
    assert light.stat().st_size < 1024 and dark.stat().st_size < 1024
    assert "#1a1c1e" in light.read_text(encoding="utf-8")
    assert "#edeae2" in dark.read_text(encoding="utf-8")
    stdout = capsys.readouterr().out
    assert "<picture>" in stdout and "footer-dark.svg" in stdout


# --------------------------------------------------------------------------- #
# 去个人化与文档
# --------------------------------------------------------------------------- #
def test_docs_are_depersonalized() -> None:
    forbidden = [
        "DOT有点意思", "发财", "黑莓", "熙熙", "三只猫", "黑圆头", "黄绿仅",
        "DOT ·", "DOT 角色", "DOT 色板", "DOT 品牌",
    ]
    files = [
        ROOT / "SKILL.md",
        ROOT / "README.md",
        ROOT / "references" / "design-spec.md",
        ROOT / "references" / "illustration-guide.md",
        ROOT / "examples" / "README.md",
        ROOT / "examples" / "make_all.sh",
    ]
    for path in files:
        assert path.is_file(), f"缺少文档: {path}"
        text = path.read_text(encoding="utf-8")
        for word in forbidden:
            assert word not in text, f"{path.name} 仍含个人化表述: {word}"


def test_illustration_guide_covers_contracts_and_prompts() -> None:
    guide = (ROOT / "references" / "illustration-guide.md").read_text(encoding="utf-8")
    for phrase in ("一图一隐喻", "线稿优先", "90/10", "透明底", "最多", "2 处"):
        assert phrase in guide
    for placeholder in ("{project_metaphor}", "{accent_hex}", "{paper_hex}"):
        assert placeholder in guide
    assert "Negative" in guide or "负面" in guide
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    assert "illustration-guide.md" in skill
