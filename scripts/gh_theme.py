"""把「纸感网格 + 五层文字 + 矢量分节条」这套 DOT 风格的 README 视觉，做成可复用的生成器。

只用 Pillow 与系统字体，不联网。输出两类产物：

- ``hero``：README 顶部的封面图（PNG，默认按 layout 决定画幅）；
- ``section``：每节开头的一条 1200×138 标题条（SVG，矢量，任意宽度都清晰）。

封面支持 6 种展示槽位（Showcase），按仓库类型选择，而不是强迫凑九宫格：

- ``image``     嵌入用户自带的一张图（软件截图 / 架构图 / 插画），默认 layout；
- ``cards``     两张图错落双卡；
- ``terminal``  零图片依赖的终端命令卡；
- ``text-only`` 纯文字紧凑封面（旧别名 ``none``）；
- ``panels``    倾斜 3×3 图标宫格，**仅图标类仓库使用**；
- ``device``    手机框图标预览，**仅图标类仓库使用**。

所有颜色、字号、边距都从主题 JSON 读取，见 ``presets/``。
"""

from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:  # pragma: no cover - 提示比 traceback 有用
    sys.exit("需要 Pillow：python3 -m pip install Pillow")

TILE_EXT = (".png", ".webp", ".jpg", ".jpeg")

LAYOUTS = ("image", "cards", "terminal", "text-only", "none", "panels", "device")
SHOWCASE_LAYOUTS = ("image", "cards", "terminal", "text-only")
RATIOS = ("2:1", "16:9", "4:3", "1:1")


# --------------------------------------------------------------------------- #
# 颜色与主题
# --------------------------------------------------------------------------- #
def parse_color(value: str) -> tuple[int, int, int]:
    """``#rrggbb`` / ``#rgb`` / ``rrggbb`` → RGB 三元组。"""
    s = value.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        raise ValueError(f"不是合法的 #rrggbb 颜色: {value!r}")
    return tuple(int(s[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def rgb_hex(color: tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % color


PATTERNS = ("grid", "dots", "none")

DEFAULT_THEME = {
    "version": 2,
    "name": "paper-teal",
    "colors": {
        "paper": "#f4f2ec",     # 暖米纸底
        "ink": "#1f2429",       # 深炭黑
        "ink_soft": "#565e66",  # 中性炭灰
        "grid": "#e9e6df",      # 不透明网格 / 点阵色
        "accent": "#176b70",    # 按品类更换的主强调色
        "rule": "#f5d547",      # 暖高亮色
    },
    "canvas": {"width": 1200, "height": 1200, "grid_step": 34, "pattern": "grid", "dot_step": 26},
    "type": {
        "display_size": 96,
        "body_size": 34,
        "kicker_size": 19,
        "tag_size": 18,
        "line_gap": 56,
    },
    "layout": {
        "margin": 84,
        "panel_cell": 150,
        "panel_radius": 26,
        "card_radius": 20,
        "tilt": 8,
        "border": "#dcd7cd",
    },
}


@dataclass
class Theme:
    raw: dict
    colors: dict[str, tuple[int, int, int]]
    canvas: dict
    type: dict
    layout: dict

    @property
    def name(self) -> str:
        return str(self.raw.get("name", "theme"))

    @classmethod
    def load(cls, path: Path) -> "Theme":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict) -> "Theme":
        merged = json.loads(json.dumps(DEFAULT_THEME))
        for section in ("colors", "canvas", "type", "layout"):
            merged[section].update(data.get(section) or {})
        merged["name"] = data.get("name", merged["name"])
        colors = {k: parse_color(v) for k, v in merged["colors"].items()}
        return cls(raw=merged, colors=colors, canvas=merged["canvas"], type=merged["type"], layout=merged["layout"])

    def color(self, key: str) -> tuple[int, int, int]:
        if key not in self.colors:
            raise KeyError(f"主题缺少颜色 {key!r}，已有：{', '.join(sorted(self.colors))}")
        return self.colors[key]

    def color_or(self, key: str, fallback: str = "ink") -> tuple[int, int, int]:
        """可选颜色（如旧主题里的 extra）：缺省时回退到品牌墨色。"""
        if key in self.colors:
            return self.colors[key]
        return self.color(fallback)


def border_color(theme: Theme) -> tuple[int, int, int]:
    return parse_color(str(theme.layout.get("border", "#dcd7cd")))


def pattern_kind(theme: Theme) -> str:
    kind = str(theme.canvas.get("pattern", "grid")).lower()
    if kind not in PATTERNS:
        raise ValueError(f"未知底纹 canvas.pattern: {kind!r}（可选 {' / '.join(PATTERNS)}）")
    return kind


def luminance(color: tuple[int, int, int]) -> float:
    return (0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2]) / 255


def is_dark(theme: Theme) -> bool:
    return luminance(theme.color("paper")) < 0.45


def _mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))  # type: ignore[return-value]


DARK_BASE = {
    "paper": "#16181a",
    "grid": "#23272c",
    "ink": "#edeae2",
    "ink_soft": "#a8adb5",
}


def dark_theme(theme: Theme) -> Theme:
    """从亮色主题派生暗色版：柔炭黑纸底 + 暖米白主字 + 提亮后的 accent。"""
    data = json.loads(json.dumps(theme.raw))
    data["name"] = f"{theme.name}-dark"
    colors = dict(data.get("colors") or {})
    colors.update(DARK_BASE)
    warm_white = parse_color(DARK_BASE["ink"])
    colors["accent"] = rgb_hex(_mix(theme.color("accent"), warm_white, 0.32))
    colors["rule"] = rgb_hex(_mix(theme.color("rule"), warm_white, 0.10))
    data["colors"] = colors
    layout = dict(data.get("layout") or {})
    layout["border"] = "#2c3036"
    data["layout"] = layout
    return Theme.from_dict(data)


def shadow_rgb(theme: Theme) -> tuple[int, int, int]:
    return (0, 0, 0) if is_dark(theme) else (60, 50, 40)


def picture_snippet(light: str, dark: str, alt: str = "", width: str = "100%") -> str:
    return (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark)" srcset="{dark}">\n'
        f'  <source media="(prefers-color-scheme: light)" srcset="{light}">\n'
        f'  <img src="{light}" width="{width}" alt="{_xml_escape(alt)}">\n'
        "</picture>"
    )


def _dual_paths(out: Path) -> tuple[Path, Path]:
    suffix = out.suffix or ".png"
    stem = out.stem
    return out.with_name(f"{stem}-light{suffix}"), out.with_name(f"{stem}-dark{suffix}")


# --------------------------------------------------------------------------- #
# 字体：按平台找候选，找不到就明确报错，而不是画出豆腐块
# --------------------------------------------------------------------------- #
DISPLAY_CANDIDATES = [
    # macOS
    ("/System/Library/Fonts/Avenir Next.ttc", 8),
    ("/System/Library/Fonts/Avenir Next.ttc", 0),
    ("/System/Library/Fonts/HelveticaNeue.ttc", 0),
    # Linux
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 0),
    ("/usr/share/fonts/opentype/noto/NotoSans-Bold.ttf", 0),
    # Windows
    ("C:/Windows/Fonts/segoeuib.ttf", 0),
    ("C:/Windows/Fonts/arialbd.ttf", 0),
]

BODY_CANDIDATES = [
    ("/System/Library/Fonts/PingFang.ttc", 3),
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
    ("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc", 0),
    ("/usr/share/fonts/truetype/wqy/wqy-microhei.ttc", 0),
    ("C:/Windows/Fonts/msyh.ttc", 0),
    ("C:/Windows/Fonts/simhei.ttf", 0),
]

MONO_CANDIDATES = [
    ("/System/Library/Fonts/Menlo.ttc", 0),
    ("/System/Library/Fonts/SFNSMono.ttf", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 0),
    ("/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf", 0),
    ("C:/Windows/Fonts/consola.ttf", 0),
]

# macOS 的 PingFang 在 AssetsV2 里，路径带哈希，需要 glob
GLOB_CANDIDATES = [
    ("/System/Library/AssetsV2/**/AssetData/PingFang.ttc", 3),
    ("/System/Library/Fonts/**/PingFang.ttc", 3),
]


def _cjk_ratio(text: str) -> float:
    if not text:
        return 0.0
    cjk = sum(1 for ch in text if "\u3000" <= ch <= "\u9fff" or "\uff00" <= ch <= "\uffef")
    return cjk / len(text)


class FontBook:
    """按环境变量 → 显式路径 → 候选列表的顺序找字体。"""

    def __init__(self, display: str | None = None, body: str | None = None, mono: str | None = None):
        self.display_path = self._resolve(
            display or os.environ.get("DOT_GH_THEME_FONT_DISPLAY"), DISPLAY_CANDIDATES, "display"
        )
        self.body_path = self._resolve(
            body or os.environ.get("DOT_GH_THEME_FONT_BODY"), BODY_CANDIDATES, "body", globs_first=True
        )
        mono_explicit = mono or os.environ.get("DOT_GH_THEME_FONT_MONO")
        try:
            self.mono_path = self._resolve(mono_explicit, MONO_CANDIDATES, "mono")
        except FileNotFoundError:
            if mono_explicit:
                raise
            # 没有等宽字体时退回 display 字体，终端卡仍能出图
            self.mono_path = self.display_path
        self._cache: dict[tuple[str, int, int], ImageFont.FreeTypeFont] = {}

    @staticmethod
    def _resolve(explicit: str | None, candidates: list[tuple[str, int]], role: str, globs_first: bool = False) -> tuple[str, int]:
        if explicit:
            path, _, idx = explicit.partition(":")
            if not Path(path).is_file():
                raise FileNotFoundError(f"{role} 字体不存在: {path}")
            return path, int(idx or 0)
        ordered = list(candidates)
        if globs_first:
            # macOS 的 PingFang 在带哈希的 AssetsV2 目录里，只能 glob 找到
            for pattern, idx in GLOB_CANDIDATES:
                hits = sorted(glob.glob(pattern, recursive=True))
                if hits:
                    return hits[0], idx
        for path, idx in ordered:
            if Path(path).is_file():
                return path, idx
        if not globs_first:
            for pattern, idx in GLOB_CANDIDATES:
                hits = sorted(glob.glob(pattern, recursive=True))
                if hits:
                    return hits[0], idx
        raise FileNotFoundError(
            f"找不到 {role} 字体。用 DOT_GH_THEME_FONT_{role.upper()} 指定一个字体文件"
            f"（中文正文需要 CJK 字体）。已尝试：{', '.join(p for p, _ in ordered[:3])} …"
        )

    def display(self, size: int) -> ImageFont.FreeTypeFont:
        return self._get("display", size)

    def body(self, size: int) -> ImageFont.FreeTypeFont:
        return self._get("body", size)

    def mono(self, size: int) -> ImageFont.FreeTypeFont:
        return self._get("mono", size)

    def code(self, size: int, text: str) -> ImageFont.FreeTypeFont:
        """代码行：纯拉丁用等宽字体，含中文时退回 CJK 正文，避免方框。"""
        if _cjk_ratio(text) > 0:
            return self.body(size)
        return self.mono(size)

    def title(self, size: int, text: str) -> ImageFont.FreeTypeFont:
        """大标题：纯拉丁用 display 字体，含中文时改用 CJK 字体，避免画出方框。"""
        if _cjk_ratio(text) > 0:
            return self._cjk_heavy(size)
        return self.display(size)

    def _cjk_heavy(self, size: int) -> ImageFont.FreeTypeFont:
        key = ("cjk-heavy", size, 0)
        if key not in self._cache:
            path, idx = self.body_path
            # PingFang.ttc 里 index 11 是 PingFang SC Semibold
            if "PingFang" in path:
                idx = 11
            self._cache[key] = ImageFont.truetype(path, size, index=idx)
        return self._cache[key]

    def _get(self, role: str, size: int) -> ImageFont.FreeTypeFont:
        key = (role, size, 0)
        if key not in self._cache:
            if role == "display":
                path, idx = self.display_path
            elif role == "mono":
                path, idx = self.mono_path
            else:
                path, idx = self.body_path
            self._cache[key] = ImageFont.truetype(path, size, index=idx)
        return self._cache[key]


# --------------------------------------------------------------------------- #
# 画布元素
# --------------------------------------------------------------------------- #
def paper(theme: Theme, size: tuple[int, int] | None = None) -> Image.Image:
    """纸感底色 + 可配置底纹（grid / dots / none）。底纹必须是不透明的浅色，不能用 alpha。"""
    w, h = size or (theme.canvas["width"], theme.canvas["height"])
    img = Image.new("RGB", (w, h), theme.color("paper"))
    d = ImageDraw.Draw(img)
    kind = pattern_kind(theme)
    grid = theme.color("grid")
    if kind == "grid":
        step = int(theme.canvas.get("grid_step", 34))
        for x in range(0, w, step):
            d.line([(x, 0), (x, h)], fill=grid, width=1)
        for y in range(0, h, step):
            d.line([(0, y), (w, y)], fill=grid, width=1)
    elif kind == "dots":
        step = int(theme.canvas.get("dot_step", 26))
        for x in range(step // 2, w, step):
            for y in range(step // 2, h, step):
                d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=grid)
    return img.convert("RGBA")


def rounded_mask(w: int, h: int, radius: int) -> Image.Image:
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    return mask


def round_corners(
    img: Image.Image,
    radius: int = 20,
    border: tuple[int, int, int] | None = None,
) -> Image.Image:
    """Hero PNG 统一圆角（透明角）+ 1px 极淡边框，与 Section SVG 的 rx=20 一致。"""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(rgba, (0, 0), rounded_mask(w, h, radius))
    if border is not None:
        ImageDraw.Draw(out).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, outline=border + (255,), width=1)
    return out


def tilt(im: Image.Image, angle: float) -> Image.Image:
    return im.convert("RGBA").rotate(angle, resample=Image.BICUBIC, expand=True)


def soft_shadow(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    blur: int = 26,
    alpha: int = 40,
    radius: int = 24,
    rgb: tuple[int, int, int] = (60, 50, 40),
) -> None:
    """在 box 下方铺一层模糊阴影，让面板/设备/卡片浮起来。"""
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle(
        (x0, y0 + 10, x1, y1 + 10), radius=radius, fill=rgb + (alpha,)
    )
    canvas.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def _shadow_under(
    canvas: Image.Image,
    im: Image.Image,
    pos: tuple[int, int],
    blur: int = 28,
    alpha: int = 46,
    rgb: tuple[int, int, int] = (60, 50, 40),
) -> None:
    """按图像实际内容边界（裁掉透明留白）在 canvas 上铺阴影。"""
    bbox = im.getbbox()
    if not bbox:
        return
    x0, y0, x1, y1 = bbox
    soft_shadow(
        canvas,
        (pos[0] + x0, pos[1] + y0, pos[0] + x1, pos[1] + y1),
        blur=blur,
        alpha=alpha,
        radius=20,
        rgb=rgb,
    )


def fit_image(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    """等比缩放（不裁剪、不篡改内容）到安全区以内。"""
    im = im.convert("RGBA")
    src_w, src_h = im.size
    if src_w <= 0 or src_h <= 0:
        raise ValueError("图片尺寸无效")
    scale = min(max_w / src_w, max_h / src_h)
    w = max(1, int(round(src_w * scale)))
    h = max(1, int(round(src_h * scale)))
    if (w, h) == (src_w, src_h):
        return im
    return im.resize((w, h), Image.LANCZOS)


def image_card(
    im: Image.Image,
    radius: int = 20,
    border: tuple[int, int, int] | None = None,
) -> Image.Image:
    """圆角图卡（plain 无框），加 1px 极淡边框。"""
    return round_corners(im, radius=radius, border=border)


def window_card(
    content: Image.Image,
    radius: int = 20,
    border: tuple[int, int, int] | None = None,
    header_h: int = 38,
    dark: bool = False,
) -> Image.Image:
    """轻量 macOS 窗口顶栏框：三点灯 + 细分割线 + 顶部圆角，适合桌面软件截图。"""
    content = content.convert("RGBA")
    cw, ch = content.size
    w, h = cw, ch + header_h
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    header_bg = (38, 42, 47, 255) if dark else (236, 232, 224, 255)
    border_rgb = border or (220, 215, 205)

    header = Image.new("RGBA", (w, h), header_bg)
    card.paste(header, (0, 0), rounded_mask(w, h, radius))

    d = ImageDraw.Draw(card)
    d.line([(1, header_h), (w - 2, header_h)], fill=border_rgb + (255,), width=1)
    for i, color in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        cx = 22 + i * 20
        cy = header_h // 2
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=color + (255,))

    # 内容区只圆底角：把遮罩向上移 radius，让顶部直角贴着顶栏
    content_mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(content_mask).rounded_rectangle((0, -radius, cw - 1, ch - 1), radius=radius, fill=255)
    card.paste(content, (0, header_h), content_mask)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, outline=border_rgb + (255,), width=1)
    return card


def tile_panel(
    tiles: list[Path],
    theme: Theme,
    cols: int = 3,
    cell: int | None = None,
    pad: int = 20,
    gap: int = 14,
    fill: tuple[int, int, int] = (255, 255, 255),
) -> Image.Image:
    """把若干图标排成一块白色圆角面板（仅图标类仓库的 panels 版式）。"""
    cell = cell or int(theme.layout.get("panel_cell", 150))
    if not tiles:
        raise ValueError("tile_panel 需要至少一张图标")
    rows = math.ceil(len(tiles) / cols)
    w = cols * cell + pad * 2 + (cols - 1) * gap
    h = rows * cell + pad * 2 + (rows - 1) * gap
    panel = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(panel)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=int(theme.layout.get("panel_radius", 26)), fill=fill + (255,))
    for i, path in enumerate(tiles):
        ic = Image.open(path).convert("RGBA").resize((cell, cell), Image.LANCZOS)
        x = pad + (i % cols) * (cell + gap)
        y = pad + (i // cols) * (cell + gap)
        panel.alpha_composite(ic, (x, y))
    return panel


def fit_size(fonts: FontBook, text: str, size: int, max_width: int, min_size: int = 40) -> int:
    """把标题字号收紧到 max_width 以内，避免撞上右侧元素。"""
    probe = Image.new("RGBA", (8, 8))
    d = ImageDraw.Draw(probe)
    while size > min_size:
        box = d.textbbox((0, 0), text, font=fonts.title(size, text))
        if box[2] - box[0] <= max_width:
            return size
        size -= 2
    return min_size


def text_block(
    canvas: Image.Image,
    x: int,
    y: int,
    theme: Theme,
    fonts: FontBook,
    kicker: str,
    title: str,
    subtitles: list[str],
    tag: str = "",
    title_size: int | None = None,
    max_title_width: int | None = None,
    compact: bool = False,
) -> int:
    """左上角的五层文字组：小标签 → 明黄短线 → 大标题 → 副标题 → 等宽小字。返回底部 y。"""
    d = ImageDraw.Draw(canvas)
    accent = theme.color("accent")
    ink = theme.color("ink")
    soft = theme.color("ink_soft")

    d.text((x, y), kicker, font=fonts.display(int(theme.type.get("kicker_size", 19))), fill=accent)
    y += 36 if compact else 40
    d.rounded_rectangle((x, y, x + 54, y + 6), radius=3, fill=theme.color("rule"))
    y += 38 if compact else 44
    size = title_size or int(theme.type.get("display_size", 96))
    if max_title_width:
        size = fit_size(fonts, title, size, max_title_width)
    d.text((x, y), title, font=fonts.title(size, title), fill=ink)
    y += size + (34 if compact else 44)
    line_gap = int(theme.type.get("line_gap", 56)) - (6 if compact else 0)
    for line in subtitles:
        d.text((x, y), line, font=fonts.body(int(theme.type.get("body_size", 34))), fill=soft)
        y += line_gap
    if tag:
        d.text((x, y + 10), tag, font=fonts.display(int(theme.type.get("tag_size", 18))), fill=soft)
        y += 18 if compact else 22
    return y


def swatch(canvas: Image.Image, theme: Theme, x: int, y: int, keys: list[str] | None = None) -> None:
    """可选 2×2 小色板：只有传 --swatch / --show-swatch 时才画。"""
    keys = keys or ["accent", "rule", "ink", "rule"]
    if len(keys) >= 4:
        keys = keys[:4]
    keys = (keys * 4)[:4]
    d = ImageDraw.Draw(canvas)
    box = 2 * 62 + 14
    d.rounded_rectangle((x - 26, y - 26, x + box + 26, y + box + 26), radius=22, fill=(255, 255, 255, 235))
    for i, key in enumerate(keys):
        cx = x + (i % 2) * 76
        cy = y + (i // 2) * 76
        d.rounded_rectangle((cx, cy, cx + 62, cy + 62), radius=17, fill=theme.color_or(key) + (255,))


def device_frame(tiles: list[Path], theme: Theme, cols: int = 4, cell: int = 66) -> Image.Image:
    """一部竖屏手机，屏幕里是桌面图标网格（仅图标类仓库）。"""
    phone_w, phone_h = 372, 690
    phone = Image.new("RGBA", (phone_w, phone_h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(phone)
    pd.rounded_rectangle((0, 0, phone_w - 1, phone_h - 1), radius=46, fill=(28, 32, 34, 255))
    screen = Image.new("RGBA", (phone_w - 28, phone_h - 28), (238, 235, 229, 255))
    sd = ImageDraw.Draw(screen)
    paper_rgb = theme.color("paper")
    for i in range(150):
        sd.ellipse(
            (58 - i, 120 - i, 300 + i, 600 + i),
            fill=(
                max(0, paper_rgb[0] - i // 40),
                max(0, paper_rgb[1] - i // 60),
                max(0, paper_rgb[2] - i // 80),
                255,
            ),
        )
    mask = Image.new("L", screen.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, screen.width - 1, screen.height - 1), radius=34, fill=255)
    phone.paste(screen, (14, 14), mask)
    for i, path in enumerate(tiles):
        ic = Image.open(path).convert("RGBA").resize((cell, cell), Image.LANCZOS)
        x = 34 + (i % cols) * 79
        y = 120 + (i // cols) * 96
        phone.alpha_composite(ic, (x, y))
    return phone


def terminal_card(
    theme: Theme,
    fonts: FontBook,
    commands: list[str],
    width: int,
    max_height: int | None = None,
) -> Image.Image:
    """深色终端卡片，用明黄荧光笔色高亮命令提示符。零图片依赖。"""
    if not commands:
        raise ValueError("terminal 版式至少需要一条 --command")
    header_h = 38
    pad_x = 28
    pad_y = 22
    line_h = 34
    if max_height is not None:
        available = max_height - header_h - pad_y * 2
        line_h = max(20, min(line_h, available // max(1, len(commands))))
    font_size = max(14, line_h - 11)
    h = header_h + pad_y * 2 + line_h * len(commands)
    w = width

    dark = is_dark(theme)
    surface = theme.color("ink") if not dark else (15, 17, 19)
    fg = theme.color("paper") if not dark else theme.color("ink")
    rule = theme.color("rule")
    header_bg = tuple(min(255, c + 16) for c in surface) + (255,)

    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base = Image.new("RGBA", (w, h), header_bg)
    card.paste(base, (0, 0), rounded_mask(w, h, 20))

    body_mask = Image.new("L", (w, h - header_h), 0)
    ImageDraw.Draw(body_mask).rounded_rectangle((0, -20, w - 1, h - header_h - 1), radius=20, fill=255)
    card.paste(Image.new("RGBA", (w, h - header_h), surface + (255,)), (0, header_h), body_mask)

    d = ImageDraw.Draw(card)
    d.line([(1, header_h), (w - 2, header_h)], fill=tuple(min(255, c + 26) for c in surface) + (255,), width=1)
    for i, color in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        cx = 22 + i * 20
        cy = header_h // 2
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=color + (255,))

    muted = tuple(int(f * 0.62 + s * 0.38) for f, s in zip(fg, surface))
    for i, line in enumerate(commands):
        y = header_h + pad_y + i * line_h
        is_cmd = line.startswith("$")
        if is_cmd:
            # 左侧荧光笔短线，标出这一行是核心命令
            d.rounded_rectangle((16, y + 7, 20, y + line_h - 7), radius=2, fill=rule + (255,))
            d.text((pad_x, y), "$", font=fonts.code(font_size, "$"), fill=rule)
            rest = line[1:]
            if rest.startswith(" "):
                rest = rest[1:]
            d.text((pad_x + 18, y), rest, font=fonts.code(font_size, rest), fill=fg)
        else:
            color = muted if line.strip().startswith(("#", "->")) else fg
            d.text((pad_x + 18, y), line, font=fonts.code(font_size, line), fill=color)
    return card


def command_bar(
    canvas: Image.Image,
    theme: Theme,
    fonts: FontBook,
    lines: list[str],
    x: int,
    bottom: int,
    width: int = 600,
) -> None:
    """旧版深色终端条，panels / device 版式的兼容保留。"""
    d = ImageDraw.Draw(canvas)
    line_h = 40
    top = bottom - 24 - line_h * len(lines) - 16
    dark = is_dark(theme)
    surface = theme.color("ink") if not dark else (15, 17, 19)
    fg = theme.color("paper") if not dark else theme.color("ink")
    rule = theme.color("rule")
    d.rounded_rectangle((x, top, x + width, bottom), radius=18, fill=surface + (255,))
    for i, line in enumerate(lines):
        color = rule if i == 0 else fg
        d.text((x + 28, top + 22 + i * line_h), line, font=fonts.code(23, line), fill=color)


# --------------------------------------------------------------------------- #
# 画幅与 layout 解析
# --------------------------------------------------------------------------- #
def resolve_canvas(
    theme: Theme,
    layout: str,
    width: int | None = None,
    height: int | None = None,
    ratio: str | None = None,
) -> tuple[int, int]:
    """按 layout 选默认画幅：展示类克制宽幅，panels/device 沿用主题高度。"""
    base_w = int(theme.canvas.get("width", 1200))
    base_h = int(theme.canvas.get("height", 1200))
    w = int(width) if width else base_w
    if layout in SHOWCASE_LAYOUTS:
        default_h = 480 if layout == "text-only" else 760
        h = int(height) if height else default_h
    else:
        h = int(height) if height else base_h
    if ratio:
        m = re.match(r"^\s*(\d+)\s*:\s*(\d+)\s*$", str(ratio))
        if not m:
            raise ValueError(f"ratio 要写成 W:H（如 2:1 / 16:9），收到: {ratio!r}")
        rw, rh = int(m.group(1)), int(m.group(2))
        if rw <= 0 or rh <= 0:
            raise ValueError(f"ratio 必须为正数: {ratio!r}")
        if height and not width:
            w = max(1, int(round(h * rw / rh)))
        else:
            h = max(1, int(round(w * rh / rw)))
    return w, h


def normalize_layout(layout: str | None) -> str | None:
    if layout is None:
        return None
    if layout == "none":
        return "text-only"
    if layout not in LAYOUTS:
        raise ValueError(f"未知 layout: {layout!r}（可选 {' / '.join(LAYOUTS)}）")
    return layout


def auto_layout(images: list[Path], tiles: list[Path], commands: list[str]) -> str:
    if images:
        return "cards" if len(images) >= 2 else "image"
    if commands:
        return "terminal"
    if tiles:
        return "panels"
    return "text-only"


# --------------------------------------------------------------------------- #
# 两种产物
# --------------------------------------------------------------------------- #
def _draw_showcase_image(
    canvas: Image.Image,
    theme: Theme,
    images: list[Path],
    top: int,
    bottom: int,
    frame: str = "plain",
) -> None:
    if not images:
        raise ValueError("image 版式需要 --image 指定一张图")
    W = canvas.width
    margin = int(theme.layout.get("margin", 84))
    radius = int(theme.layout.get("card_radius", 20))
    border = border_color(theme)
    max_w = W - margin * 2
    max_h = bottom - top
    header_h = 38 if frame == "window" else 0
    if max_h - header_h < 40:
        raise ValueError("留给配图的高度不足：请增加 --height 或减少副标题行数")

    src = Image.open(images[0]).convert("RGBA")
    content = fit_image(src, max_w - (2 if frame == "window" else 0), max_h - header_h)

    if frame == "window":
        card = window_card(content, radius=radius, border=border, header_h=header_h, dark=is_dark(theme))
    else:
        card = image_card(content, radius=radius, border=border)

    x = (W - card.width) // 2
    y = top + max(0, (max_h - card.height) // 2)
    _shadow_under(canvas, card, (x, y), blur=26, alpha=44, rgb=shadow_rgb(theme))
    canvas.alpha_composite(card, (x, y))


def _draw_cards(
    canvas: Image.Image,
    theme: Theme,
    images: list[Path],
    top: int,
    bottom: int,
) -> None:
    if len(images) < 2:
        raise ValueError("cards 版式需要至少两张 --image（错落双卡）")
    W = canvas.width
    margin = int(theme.layout.get("margin", 84))
    radius = int(theme.layout.get("card_radius", 20))
    border = border_color(theme)
    area_h = bottom - top
    gap = 56
    card_max_w = max(80, (W - margin * 2 - gap) // 2)
    card_max_h = max(80, area_h - 90)

    layered = []
    for idx, path in enumerate(images[:2]):
        src = Image.open(path).convert("RGBA")
        content = fit_image(src, card_max_w, card_max_h)
        card = image_card(content, radius=radius, border=border)
        angle = 3.5 if idx == 0 else -3.5
        layered.append((tilt(card, angle), idx))

    for rotated, idx in layered:
        if idx == 0:
            x = margin - 18
            y = top + (area_h - rotated.height) // 2 - 18
        else:
            x = W - margin - rotated.width + 18
            y = top + (area_h - rotated.height) // 2 + 26
        y = max(top, min(y, bottom - rotated.height))
        _shadow_under(canvas, rotated, (x, y), blur=30, alpha=48, rgb=shadow_rgb(theme))
        canvas.alpha_composite(rotated, (x, y))


def _draw_terminal(
    canvas: Image.Image,
    theme: Theme,
    fonts: FontBook,
    commands: list[str],
    top: int,
    bottom: int,
) -> None:
    W = canvas.width
    margin = int(theme.layout.get("margin", 84))
    width = W - margin * 2
    available = bottom - top
    card = terminal_card(theme, fonts, commands, width=width, max_height=available)
    x = margin
    y = top + max(0, (available - card.height) // 2)
    _shadow_under(canvas, card, (x, y), blur=30, alpha=52, rgb=shadow_rgb(theme))
    canvas.alpha_composite(card, (x, y))


def render_hero(
    theme: Theme,
    fonts: FontBook,
    kicker: str,
    title: str,
    subtitles: list[str],
    tag: str,
    tiles: list[Path],
    layout: str | None = None,
    title_size: int | None = None,
    commands: list[str] | None = None,
    swatch_keys: list[str] | None = None,
    images: list[Path] | None = None,
    frame: str = "plain",
    width: int | None = None,
    height: int | None = None,
    ratio: str | None = None,
) -> Image.Image:
    images = [Path(p) for p in (images or [])]
    commands = list(commands or [])
    if layout is None:
        resolved = auto_layout(images, list(tiles or []), commands)
    else:
        resolved = normalize_layout(layout)
        assert resolved is not None
    if frame not in ("plain", "window"):
        raise ValueError(f"未知 frame: {frame!r}（可选 plain / window）")

    W, H = resolve_canvas(theme, resolved, width=width, height=height, ratio=ratio)
    canvas = paper(theme, (W, H))
    margin = int(theme.layout.get("margin", 84))
    compact = resolved in SHOWCASE_LAYOUTS and H < 1000

    swatch_w = 0
    if swatch_keys:
        swatch(canvas, theme, W - margin - 168, 96, swatch_keys)
        swatch_w = 260
    text_bottom = text_block(
        canvas, margin, margin + 4 - (10 if compact else 0), theme, fonts,
        kicker, title, subtitles, tag, title_size,
        max_title_width=W - margin * 2 - swatch_w,
        compact=compact,
    )

    tilt_a = float(theme.layout.get("tilt", 8))
    if resolved == "panels":
        if not tiles:
            raise ValueError("panels 版式需要 --tile-dir / --tile / --demo（仅图标类仓库）")
        half = (len(tiles) + 1) // 2
        left = tilt(tile_panel(tiles[:half], theme), tilt_a)
        right = tilt(tile_panel(tiles[half:], theme), -tilt_a + 1)
        top = H - max(left.height, right.height) - 60
        for panel, pos in ((left, (margin - 124, top)), (right, (W // 2 - 40, top + 50))):
            soft_shadow(
                canvas,
                (pos[0] + 20, pos[1] + 20, pos[0] + panel.width - 20, pos[1] + panel.height - 20),
                rgb=shadow_rgb(theme),
            )
            canvas.alpha_composite(panel, pos)
    elif resolved == "device":
        if not tiles:
            raise ValueError("device 版式需要 --tile-dir / --tile / --demo（仅图标类仓库）")
        phone = tilt(device_frame(tiles, theme), -tilt_a + 3)
        pos = (W - phone.width - 120, 130)
        soft_shadow(
            canvas,
            (pos[0] + 30, pos[1] + 30, pos[0] + phone.width - 30, pos[1] + phone.height - 30),
            blur=34,
            alpha=52,
            rgb=shadow_rgb(theme),
        )
        canvas.alpha_composite(phone, pos)
    elif resolved in SHOWCASE_LAYOUTS:
        top = text_bottom + (22 if compact else 32)
        bottom = H - (40 if compact else 56)
        if resolved == "image":
            _draw_showcase_image(canvas, theme, images, top, bottom, frame=frame)
        elif resolved == "cards":
            _draw_cards(canvas, theme, images, top, bottom)
        elif resolved == "terminal":
            _draw_terminal(canvas, theme, fonts, commands, top, bottom)
        # text-only：只有纸和字，底部不留空面板
    else:  # pragma: no cover - normalize_layout 已拦截
        raise ValueError(f"未知 layout: {resolved!r}")

    if commands and resolved in ("panels", "device"):
        command_bar(canvas, theme, fonts, commands, margin, H - 56)
    return canvas.convert("RGB")


SVG_TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="138" viewBox="0 0 1200 138" role="img" aria-label="{aria}">
{pattern_defs}  <rect width="1200" height="138" rx="20" fill="{paper}"/>{pattern_rect}
  <text x="54" y="34" fill="{accent}" font-family="{font}" font-size="16" font-weight="700" letter-spacing="2.7">{kicker}</text>
  <rect x="54" y="49" width="50" height="5" rx="3" fill="{rule}"/>
  <text x="54" y="105" fill="{ink}" font-family="{font}" font-size="{size}" font-weight="700">{title}</text>
{swatch_markup}  <text x="1146" y="105" text-anchor="end" fill="{ink}" fill-opacity=".14" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="72" font-weight="800">{num}</text>
</svg>
"""

SVG_SWATCH = """  <g transform="translate(940 29)">
    <rect x="0" y="0" width="38" height="38" rx="11" fill="{accent}"/>
    <rect x="46" y="0" width="38" height="38" rx="11" fill="{accent}" fill-opacity=".42"/>
    <rect x="0" y="46" width="38" height="38" rx="11" fill="{rule}"/>
    <rect x="46" y="46" width="38" height="38" rx="11" fill="{ink4}"/>
  </g>
"""

SVG_FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Noto Sans CJK SC',sans-serif"


def _xml_escape(text: str) -> str:
    return (
        text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    )


def section_svg(theme: Theme, num: str, kicker: str, title: str, size: int = 42, show_swatch: bool = True) -> str:
    """一节标题条的 SVG。矢量，GitHub 上任意宽度都清晰；严禁塞位图或角色。"""
    ink_hex = rgb_hex(theme.color("ink"))
    kind = pattern_kind(theme)
    pattern_defs = ""
    pattern_rect = ""
    if kind == "grid":
        step = int(theme.canvas.get("grid_step", 34))
        pattern_defs = (
            f'  <defs><pattern id="g" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<path d="M{step} 0H0V{step}" fill="none" stroke="{ink_hex}" stroke-opacity=".05"/></pattern></defs>\n'
        )
        pattern_rect = '<rect width="1200" height="138" rx="20" fill="url(#g)"/>'
    elif kind == "dots":
        step = int(theme.canvas.get("dot_step", 26))
        cx = step / 2
        pattern_defs = (
            f'  <defs><pattern id="g" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{cx:g}" cy="{cx:g}" r="1.6" fill="{ink_hex}" fill-opacity=".10"/></pattern></defs>\n'
        )
        pattern_rect = '<rect width="1200" height="138" rx="20" fill="url(#g)"/>'
    swatch_markup = ""
    if show_swatch:
        swatch_markup = SVG_SWATCH.format(
            accent=rgb_hex(theme.color("accent")),
            rule=rgb_hex(theme.color("rule")),
            ink4=rgb_hex(theme.color_or("extra", "ink")),
        )
    return SVG_TEMPLATE.format(
        aria=_xml_escape(f"{num} {title}"),
        pattern_defs=pattern_defs,
        pattern_rect=pattern_rect,
        paper=rgb_hex(theme.color("paper")),
        ink=ink_hex,
        accent=rgb_hex(theme.color("accent")),
        rule=rgb_hex(theme.color("rule")),
        font=SVG_FONT,
        kicker=_xml_escape(kicker),
        title=_xml_escape(title),
        num=_xml_escape(num),
        size=size,
        swatch_markup=swatch_markup,
    )


def _svg_text_width(text: str, size: float, bold: bool = False) -> float:
    w = 0.0
    for ch in text:
        if ord(ch) > 0x2E80:
            w += size
        else:
            w += size * (0.62 if bold else 0.56)
    return w


def badges_svg(theme: Theme, items: list[str], height: int = 32, size: int = 12) -> str:
    """纸感扁平信息徽章条 SVG（<2KB）：每项 ``Label:Value``，与主题色板统一。"""
    if not items:
        raise ValueError("badges 至少需要一条 --item（如 License:MIT）")
    pad = 12
    dot = 6
    dot_gap = 7
    sep_gap = 7
    item_gap = 10
    x = 0
    parts = []
    for idx, raw in enumerate(items):
        label, sep, value = str(raw).partition(":")
        label = label.strip()
        value = value.strip()
        if not label and not value:
            raise ValueError(f"空的 --item: {raw!r}")
        if not label:
            label, value = value, ""
        lw = _svg_text_width(label, size, bold=False)
        vw = _svg_text_width(value, size, bold=True) if value else 0.0
        w = pad * 2 + dot + dot_gap + lw + ((sep_gap + vw) if value else 0.0)
        w = int(math.ceil(w))
        parts.append((x, w, label, value, idx))
        x += w + item_gap
    total_w = max(1, x - item_gap)
    body = []
    for px, w, label, value, idx in parts:
        dot_color = rgb_hex(theme.color("accent" if idx % 2 == 0 else "rule"))
        body.append(
            f'  <rect x="{px}" y="0.5" width="{w}" height="{height - 1}" rx="{(height - 1) / 2:g}" '
            f'fill="{rgb_hex(theme.color("paper"))}" stroke="{rgb_hex(theme.color("ink"))}" stroke-opacity=".14"/>'
        )
        cx = px + pad + dot / 2
        body.append(f'  <circle cx="{cx:g}" cy="{height / 2:g}" r="3" fill="{dot_color}"/>')
        tx = px + pad + dot + dot_gap
        body.append(
            f'  <text x="{tx:g}" y="{height / 2 + size * 0.36:g}" fill="{rgb_hex(theme.color("ink_soft"))}" '
            f'font-family="{SVG_FONT}" font-size="{size}">{_xml_escape(label)}</text>'
        )
        if value:
            vx = tx + _svg_text_width(label, size, bold=False) + sep_gap
            body.append(
                f'  <text x="{vx:.1f}" y="{height / 2 + size * 0.36:g}" fill="{rgb_hex(theme.color("accent"))}" '
                f'font-family="{SVG_FONT}" font-size="{size}" font-weight="700">{_xml_escape(value)}</text>'
            )
    aria = _xml_escape(" · ".join(str(i) for i in items))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{height}" '
        f'viewBox="0 0 {total_w} {height}" role="img" aria-label="{aria}">\n'
        + "\n".join(body)
        + "\n</svg>\n"
    )


def footer_svg(theme: Theme, text: str = "", height: int = 56) -> str:
    """简约收尾分隔线 / 尾标 SVG（<1KB）：细线 + 主题色小点，可选居中文字。"""
    ink = rgb_hex(theme.color("ink"))
    soft = rgb_hex(theme.color("ink_soft"))
    accent = rgb_hex(theme.color("accent"))
    rule = rgb_hex(theme.color("rule"))
    line = f'stroke="{ink}" stroke-opacity=".16" stroke-width="1.5" stroke-linecap="round"'
    y = height / 2
    if text:
        parts = [
            f'  <line x1="80" y1="{y:g}" x2="430" y2="{y:g}" {line}/>',
            f'  <circle cx="448" cy="{y:g}" r="3.5" fill="{accent}"/>',
            f'  <text x="600" y="{y + 5:g}" text-anchor="middle" fill="{soft}" font-family="{SVG_FONT}" '
            f'font-size="14" letter-spacing="1.2">{_xml_escape(text)}</text>',
            f'  <circle cx="752" cy="{y:g}" r="3" fill="{rule}"/>',
            f'  <line x1="770" y1="{y:g}" x2="1120" y2="{y:g}" {line}/>',
        ]
        aria = _xml_escape(text)
    else:
        parts = [
            f'  <line x1="80" y1="{y:g}" x2="530" y2="{y:g}" {line}/>',
            f'  <circle cx="560" cy="{y:g}" r="3.5" fill="{accent}"/>',
            f'  <circle cx="580" cy="{y:g}" r="2.5" fill="{rule}"/>',
            f'  <circle cx="596" cy="{y:g}" r="2" fill="{ink}" fill-opacity=".35"/>',
            f'  <line x1="626" y1="{y:g}" x2="1120" y2="{y:g}" {line}/>',
        ]
        aria = "footer divider"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" '
        f'viewBox="0 0 1200 {height}" role="img" aria-label="{aria}">\n'
        + "\n".join(parts)
        + "\n</svg>\n"
    )


# --------------------------------------------------------------------------- #
# 演示用占位图标：示例仓库不依赖任何私人素材
# --------------------------------------------------------------------------- #
def _demo_mark(d: ImageDraw.ImageDraw, kind: int, cell: int, fg: tuple[int, int, int, int]) -> None:
    """在 tile 里画一个几何记号。用图元而不是字体符号，避免缺字形。"""
    c = cell / 2
    r = cell * 0.22
    lw = max(3, int(cell * 0.055))
    box = (c - r, c - r, c + r, c + r)
    if kind % 8 == 0:
        d.ellipse(box, fill=fg)
    elif kind % 8 == 1:
        d.ellipse(box, outline=fg, width=lw)
    elif kind % 8 == 2:
        d.rounded_rectangle(box, radius=int(r * 0.35), fill=fg)
    elif kind % 8 == 3:
        d.polygon([(c, c - r), (c + r, c + r * 0.85), (c - r, c + r * 0.85)], fill=fg)
    elif kind % 8 == 4:
        d.line([(c - r, c), (c + r, c)], fill=fg, width=lw)
        d.line([(c, c - r), (c, c + r)], fill=fg, width=lw)
    elif kind % 8 == 5:
        d.polygon([(c, c - r), (c + r, c), (c, c + r), (c - r, c)], fill=fg)
    elif kind % 8 == 6:
        pts = [
            (c + math.cos(math.radians(90 + i * 60)) * r, c - math.sin(math.radians(90 + i * 60)) * r)
            for i in range(6)
        ]
        d.polygon(pts, fill=fg)
    else:
        d.arc((c - r, c - r * 0.2, c + r, c + r * 1.8), 180, 360, fill=fg, width=lw)


def demo_tiles(count: int, theme: Theme, cell: int = 150, out_dir: Path | None = None) -> list[Path]:
    """生成一组中性占位图标，供 examples 与冒烟测试使用（仅 panels / device）。"""
    out_dir = out_dir or Path("examples/tiles")
    out_dir.mkdir(parents=True, exist_ok=True)
    palette = ["accent", "rule", "ink"]
    paths = []
    for i in range(count):
        bg = theme.color(palette[(i * 2 + i // 3) % len(palette)])
        luminance = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]
        fg = (255, 255, 255, 235) if luminance < 150 else theme.color("ink") + (235,)
        tile = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        d.rounded_rectangle((0, 0, cell - 1, cell - 1), radius=int(cell * 0.24), fill=bg + (255,))
        _demo_mark(d, i, cell, fg)
        path = out_dir / f"{i + 1:02d}-tile.png"
        tile.save(path)
        paths.append(path)
    return paths


def demo_image(path: Path, theme: Theme, size: tuple[int, int] = (960, 600)) -> Path:
    """示例用中性配图：一块暖纸底上的软件窗口示意图。"""
    w, h = size
    img = paper(theme, (w, h))
    d = ImageDraw.Draw(img)
    accent = theme.color("accent")
    ink = theme.color("ink")
    rule = theme.color("rule")
    soft = theme.color("ink_soft")
    d.rounded_rectangle((42, 42, w - 42, h - 42), radius=24, fill=(255, 255, 255, 255), outline=border_color(theme) + (255,), width=2)
    d.rounded_rectangle((42, 42, w - 42, 100), radius=24, fill=(238, 234, 226, 255))
    d.rectangle((42, 78, w - 42, 100), fill=(238, 234, 226, 255))
    for i, color in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
        cx = 78 + i * 24
        d.ellipse((cx - 7, 64, cx + 7, 78), fill=color)
    d.rounded_rectangle((86, 150, 360, 178), radius=8, fill=ink)
    d.rounded_rectangle((86, 204, 610, 222), radius=6, fill=soft)
    d.rounded_rectangle((86, 242, 520, 260), radius=6, fill=border_color(theme))
    cols = [(accent, 0.95), (rule, 1.0), (ink, 0.85)]
    for i in range(3):
        cx = 86 + i * 262
        cy = 300
        d.rounded_rectangle((cx, cy, cx + 232, cy + 230), radius=18, fill=(246, 244, 238, 255), outline=border_color(theme) + (255,), width=2)
        d.rounded_rectangle((cx + 24, cy + 28, cx + 24 + int(110 + i * 28), cy + 46), radius=6, fill=cols[i][0] + (255,))
        d.rounded_rectangle((cx + 24, cy + 72, cx + 196, cy + 88), radius=5, fill=(214, 210, 201, 255))
        d.rounded_rectangle((cx + 24, cy + 104, cx + 172, cy + 120), radius=5, fill=(214, 210, 201, 255))
        d.rounded_rectangle((cx + 24, cy + 158, cx + 24 + int(84 + i * 26), cy + 190), radius=12, fill=cols[i][0] + (255,))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(path, optimize=True)
    return path


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def _collect_tiles(args) -> list[Path]:
    tiles: list[Path] = []
    if args.tile_dir:
        d = Path(args.tile_dir)
        if not d.is_dir():
            raise FileNotFoundError(f"图标目录不存在: {d}")
        tiles += sorted(p for p in d.iterdir() if p.suffix.lower() in TILE_EXT)
    tiles += [Path(p) for p in (args.tile or [])]
    return tiles


def _validate_inputs(layout: str, tiles: list[Path], images: list[Path], commands: list[str]) -> str | None:
    if layout in ("panels", "device") and not tiles:
        return "panels/device 需要图标：用 --tile-dir 指定目录，或 --tile 逐个指定；加 --demo 生成占位图"
    if layout == "image" and not images:
        return "image 版式需要 --image 指定一张图（截图 / 架构图 / 插画）"
    if layout == "cards" and len(images) < 2:
        return "cards 版式需要至少两张 --image（错落双卡）"
    if layout == "terminal" and not commands:
        return "terminal 版式需要至少一条 --command"
    return None


def _save_hero_png(img: Image.Image, theme: Theme, out: Path) -> None:
    finished = round_corners(
        img,
        radius=int(theme.layout.get("card_radius", 20)),
        border=border_color(theme),
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    finished.save(out, optimize=True)


def _write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def cmd_hero(args) -> int:
    theme = Theme.load(Path(args.theme))
    fonts = FontBook()
    tiles = _collect_tiles(args)
    images = [Path(p) for p in (args.image or [])]
    commands = list(args.command or [])

    layout_arg = getattr(args, "layout", None)
    layout = normalize_layout(layout_arg) if layout_arg is not None else auto_layout(images, tiles, commands)
    assert layout is not None

    if args.demo and layout in ("panels", "device"):
        tiles = tiles or demo_tiles(args.max_tiles, theme, out_dir=Path(args.out).parent / "tiles")
    if args.demo and layout == "image" and not images:
        images = [demo_image(Path(args.out).parent / "demo-shot.png", theme)]
    if layout in ("panels", "device"):
        tiles = tiles[: args.max_tiles]

    problem = _validate_inputs(layout, tiles, images, commands)
    if problem:
        print(problem, file=sys.stderr)
        return 2

    swatch_keys = list(args.swatch or [])
    if args.show_swatch and not swatch_keys:
        swatch_keys = ["accent", "rule", "ink", "rule"]

    def render(t: Theme) -> Image.Image:
        return render_hero(
            t,
            fonts,
            kicker=args.kicker,
            title=args.title,
            subtitles=args.subtitle or [],
            tag=args.tag or "",
            tiles=tiles if layout in ("panels", "device") else [],
            layout=layout,
            title_size=args.title_size,
            commands=commands,
            swatch_keys=swatch_keys or None,
            images=images,
            frame=args.frame,
            width=args.width,
            height=args.height,
            ratio=args.ratio,
        )

    out = Path(args.out)
    if getattr(args, "dual", False):
        light_out, dark_out = _dual_paths(out)
        for t, path in ((theme, light_out), (dark_theme(theme), dark_out)):
            img = render(t)
            _save_hero_png(img, t, path)
            print(f"{path}  {img.width}×{img.height}  {path.stat().st_size // 1024}KB")
        print(picture_snippet(str(light_out), str(dark_out), alt=f"{args.title} hero"))
        return 0

    img = render(theme)
    _save_hero_png(img, theme, out)
    print(f"{out}  {img.width}×{img.height}  {out.stat().st_size // 1024}KB")
    return 0


def cmd_section(args) -> int:
    theme = Theme.load(Path(args.theme))
    out = Path(args.out)

    def build(t: Theme) -> str:
        return section_svg(t, args.index, args.kicker, args.title, size=args.size, show_swatch=not args.no_swatch)

    if getattr(args, "dual", False):
        light_out, dark_out = _dual_paths(out)
        for t, path in ((theme, light_out), (dark_theme(theme), dark_out)):
            _write_text(path, build(t))
            print(f"{path}  {path.stat().st_size}B")
        print(picture_snippet(str(light_out), str(dark_out), alt=f"{args.index} {args.title}"))
        return 0

    _write_text(out, build(theme))
    print(f"{out}  {out.stat().st_size}B")
    return 0


def cmd_badges(args) -> int:
    theme = Theme.load(Path(args.theme))
    items = list(args.item or [])
    if not items:
        print("badges 至少需要一条 --item（如 --item \"License:MIT\"）", file=sys.stderr)
        return 2
    out = Path(args.out)
    if getattr(args, "dual", False):
        light_out, dark_out = _dual_paths(out)
        for t, path in ((theme, light_out), (dark_theme(theme), dark_out)):
            _write_text(path, badges_svg(t, items, height=args.height))
            print(f"{path}  {path.stat().st_size}B")
        print(picture_snippet(str(light_out), str(dark_out), alt=" · ".join(items)))
        return 0
    _write_text(out, badges_svg(theme, items, height=args.height))
    print(f"{out}  {out.stat().st_size}B")
    return 0


def cmd_footer(args) -> int:
    theme = Theme.load(Path(args.theme))
    out = Path(args.out)
    if getattr(args, "dual", False):
        light_out, dark_out = _dual_paths(out)
        for t, path in ((theme, light_out), (dark_theme(theme), dark_out)):
            _write_text(path, footer_svg(t, text=args.text or ""))
            print(f"{path}  {path.stat().st_size}B")
        print(picture_snippet(str(light_out), str(dark_out), alt=args.text or "footer divider"))
        return 0
    _write_text(out, footer_svg(theme, text=args.text or ""))
    print(f"{out}  {out.stat().st_size}B")
    return 0


def cmd_check(args) -> int:
    theme = Theme.load(Path(args.theme))
    print(f"主题 {theme.name}")
    print("颜色 " + "  ".join(f"{k}={rgb_hex(v)}" for k, v in theme.colors.items()))
    print(
        f"画布 {theme.canvas['width']}×{theme.canvas['height']}  "
        f"底纹 {pattern_kind(theme)}  网格 {theme.canvas['grid_step']}px"
    )
    fonts = FontBook()
    print(f"display 字体 {fonts.display_path[0]} (index {fonts.display_path[1]})")
    print(f"body 字体    {fonts.body_path[0]} (index {fonts.body_path[1]})")
    print(f"mono 字体    {fonts.mono_path[0]} (index {fonts.mono_path[1]})")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="gh_theme", description="生成纸感简约插画风格的 README 封面、分节标题条与组件")
    sub = p.add_subparsers(dest="cmd", required=True)

    h = sub.add_parser("hero", help="生成封面图 PNG")
    h.add_argument("--theme", default="presets/paper-teal.json")
    h.add_argument("--kicker", required=True)
    h.add_argument("--title", required=True)
    h.add_argument("--subtitle", action="append")
    h.add_argument("--tag", default="")
    h.add_argument("--layout", default=None, choices=LAYOUTS,
                   help="展示槽位：image（默认）/ cards / terminal / text-only / panels(仅图标) / device(仅图标)/ none")
    h.add_argument("--image", action="append", help="用户自带配图路径，可给多次（cards 用两张）")
    h.add_argument("--frame", default="plain", choices=("plain", "window"),
                   help="image 版式外框：plain 无框圆角卡 / window 轻量 macOS 顶栏框")
    h.add_argument("--tile-dir", help="仅 panels/device：图标目录")
    h.add_argument("--tile", action="append", help="仅 panels/device：单张图标")
    h.add_argument("--max-tiles", type=int, default=18)
    h.add_argument("--title-size", type=int)
    h.add_argument("--command", action="append", help="terminal 版式的命令行，可给多次")
    h.add_argument("--swatch", action="append", help="右上角 2×2 色板用的颜色 key，可给多次（默认不画）")
    h.add_argument("--show-swatch", action="store_true", help="显示默认 2×2 色板（accent/rule/ink/rule）")
    h.add_argument("--width", type=int, help="覆盖画布宽度")
    h.add_argument("--height", type=int, help="覆盖画布高度")
    h.add_argument("--ratio", choices=RATIOS, help="按比例定画幅（2:1 / 16:9 / 4:3 / 1:1）")
    h.add_argument("--dual", action="store_true", help="同时输出 -light / -dark 两版并打印 GitHub <picture> 片段")
    h.add_argument("--out", required=True)
    h.add_argument("--demo", action="store_true", help="没有素材时生成占位图标/示意图")
    h.set_defaults(func=cmd_hero)

    s = sub.add_parser("section", help="生成分节标题 SVG")
    s.add_argument("--theme", default="presets/paper-teal.json")
    s.add_argument("--index", required=True, help="序号，如 02")
    s.add_argument("--kicker", required=True, help="英文小标签")
    s.add_argument("--title", required=True)
    s.add_argument("--size", type=int, default=42)
    s.add_argument("--no-swatch", action="store_true", help="不画右侧 2×2 色点")
    s.add_argument("--dual", action="store_true", help="同时输出 -light / -dark 两版并打印 GitHub <picture> 片段")
    s.add_argument("--out", required=True)
    s.set_defaults(func=cmd_section)

    b = sub.add_parser("badges", help="生成纸感扁平信息徽章条 SVG")
    b.add_argument("--theme", default="presets/paper-teal.json")
    b.add_argument("--item", action="append", help="徽章项，格式 Label:Value，可给多次")
    b.add_argument("--height", type=int, default=32)
    b.add_argument("--dual", action="store_true", help="同时输出 -light / -dark 两版并打印 GitHub <picture> 片段")
    b.add_argument("--out", required=True)
    b.set_defaults(func=cmd_badges)

    f = sub.add_parser("footer", help="生成简约收尾分隔线 / 尾标 SVG")
    f.add_argument("--theme", default="presets/paper-teal.json")
    f.add_argument("--text", default="", help="可选居中尾标文字")
    f.add_argument("--dual", action="store_true", help="同时输出 -light / -dark 两版并打印 GitHub <picture> 片段")
    f.add_argument("--out", required=True)
    f.set_defaults(func=cmd_footer)

    c = sub.add_parser("check", help="检查主题与字体是否可用")
    c.add_argument("--theme", default="presets/paper-teal.json")
    c.set_defaults(func=cmd_check)

    args = p.parse_args(argv)
    try:
        return args.func(args)
    except (FileNotFoundError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
