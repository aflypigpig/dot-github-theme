# 示例

照着仓库类型挑一个，都只用仓库自带脚本和占位素材。运行 `bash examples/make_all.sh` 会一次生成 `examples/out/` 下的全部示例。

## 1. 软件 / 工具仓库：自带配图（`image`）

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/blueprint.json \
  --kicker "OPEN SOURCE · SCREEN RECORDER" \
  --title "your-app" \
  --subtitle "一个 macOS 录屏软件。" \
  --tag "RECORD · EDIT · EXPORT" \
  --image ./docs/screenshot.png --frame window --dual \
  --out out/hero-studio.png
```

`--image` 是默认 layout，不用额外写 `--layout image`。`--frame window` 加轻量 macOS 顶栏框；没有真截图时加 `--demo` 会生成一张中性示意图。`--dual` 会输出 `hero-studio-light.png` 与 `hero-studio-dark.png`，并打印 `<picture>` 片段。

## 2. 软件仓库：两张截图错落双卡（`cards`）

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/editorial-paper.json \
  --kicker "OPEN SOURCE · STUDIO" \
  --title "your-studio" \
  --subtitle "主界面与导出面板。一拍即成。" \
  --image ./docs/main.png --image ./docs/export.png \
  --out out/hero-cards.png
```

传两张以上 `--image` 且不写 `--layout` 时自动选用 `cards`，轻微反向倾斜。

## 3. CLI / Skill / 自动化：终端命令卡（`terminal`，零图片依赖）

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/sketch-dot.json \
  --kicker "OPEN SOURCE · SKILL" \
  --title "dot-github-theme" \
  --subtitle "纸感简约插画风 README 视觉。" \
  --tag "ONE SHEET · ONE STYLE" \
  --layout terminal \
  --command '$ python3 scripts/gh_theme.py hero --image shot.png' \
  --command '-> out/hero.png' \
  --out out/hero-terminal.png
```

`$` 开头的命令会用主题高亮色（如明黄 `#f5d547`）短线与提示符高亮。

## 4. 纯文字紧凑封面（`text-only`，旧别名 `none`）

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/mono-ink.json \
  --kicker "OPEN SOURCE · NOTES" \
  --title "your-repo" \
  --subtitle "一句话说清这是什么。" \
  --layout text-only \
  --out out/hero-text.png
```

没有配图时**不需要**任何 `--tile-dir` / `--demo`，自动收敛为 1200×480 紧凑画幅，底部不留空白。

## 5. 仅图标包类仓库：倾斜图标宫格（`panels` / `device`）

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/paper-teal.json \
  --kicker "OPEN SOURCE · ICON SYSTEM" \
  --title "icon-pack" \
  --subtitle "一套视觉宪章，一整套图标。" \
  --subtitle "十六张图，像同一个设计师画的。" \
  --tag "ONE SHEET · ONE STYLE · CONSISTENT ICONS" \
  --demo --layout panels \
  --out out/hero-panels.png
```

> `panels` / `device` **仅用于图标类仓库**。非图标类仓库请用 `image` / `cards` / `terminal` / `text-only`；严禁把角色或头像裁成九宫格填充。

## 6. 暗色双图 `--dual`

`hero` / `section` / `badges` / `footer` 都可加 `--dual`：

```bash
python3 scripts/gh_theme.py section \
  --theme presets/blueprint.json \
  --index 02 --kicker "WHAT IT IS" --title "这是什么" \
  --dual --out out/section-02.svg
```

会生成 `section-02-light.svg` 与 `section-02-dark.svg`，并在 stdout 打印可直接粘贴的 GitHub `<picture>` 代码（含 `prefers-color-scheme: dark` 与 `light`）。

## 7. 信息徽章条与收尾分隔线

```bash
python3 scripts/gh_theme.py badges \
  --theme presets/editorial-paper.json \
  --item "License:MIT" --item "Python:3.10+" --item "Style:Paper" \
  --dual --out out/badges.svg

python3 scripts/gh_theme.py footer \
  --theme presets/editorial-paper.json \
  --text "Crafted with paper & ink" \
  --dual --out out/footer.svg
```

`badges` 约 <2KB，`footer` <1KB；不加 `--text` 时 `footer` 只输出细线 + 三点装饰。

## 8. 四套基底预设与底纹

```bash
# 出版物感：暖米纸 + grid + 青墨绿
--theme presets/editorial-paper.json

# 手账插画风：暖白纸 + dots 26px + 炭黑 / 明黄
--theme presets/sketch-dot.json

# 极致黑白线稿：极浅暖灰白 + none 无网格
--theme presets/mono-ink.json

# 底层工程 / 架构：极淡冷灰 + grid + 深海蓝
--theme presets/blueprint.json
```

自定义底纹只需在主题 JSON 的 `canvas` 里写 `"pattern": "grid" | "dots" | "none"`（点阵间距用 `dot_step`，默认 26）。

## 画幅与色板

```bash
# 覆盖画幅
--width 1280 --height 640
--ratio 2:1          # 2:1 / 16:9 / 4:3 / 1:1

# 右上角 2×2 色板默认关闭；需要时显式打开
--show-swatch
--swatch accent --swatch rule --swatch ink --swatch rule
```
