# 示例

照着仓库类型挑一个，都只用仓库自带脚本和占位素材。运行 `bash examples/make_all.sh` 会一次生成 `examples/out/` 下的全部示例。

## 1. 软件 / 工具仓库：自带配图（`image`）

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/paper-blue.json \
  --kicker "DOT · SCREEN RECORDER" \
  --title "dot-studio" \
  --subtitle "一个 macOS 录屏软件。" \
  --tag "RECORD · EDIT · EXPORT" \
  --image ./docs/screenshot.png --frame window \
  --out out/hero-studio.png
```

`--image` 是默认 layout，不用额外写 `--layout image`。`--frame window` 加轻量 macOS 顶栏框；没有真截图时加 `--demo` 会生成一张中性示意图。

## 2. 软件仓库：两张截图错落双卡（`cards`）

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/paper-teal.json \
  --kicker "DOT · STUDIO" \
  --title "dot-studio" \
  --subtitle "主界面与导出面板。一拍即成。" \
  --image ./docs/main.png --image ./docs/export.png \
  --out out/hero-cards.png
```

传两张以上 `--image` 且不写 `--layout` 时自动选用 `cards`，轻微反向倾斜。

## 3. CLI / Skill / 自动化：终端命令卡（`terminal`，零图片依赖）

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/paper-blue.json \
  --kicker "DOT · SKILL" \
  --title "dot-github-theme" \
  --subtitle "纸感网格 README 视觉规范。" \
  --tag "ONE SHEET · ONE STYLE" \
  --layout terminal \
  --command '$ python3 scripts/gh_theme.py hero --image shot.png' \
  --command '-> out/hero.png' \
  --out out/hero-terminal.png
```

`$` 开头的命令会用明黄 `#f5d547` 荧光笔短线与提示符高亮。

## 4. 纯文字紧凑封面（`text-only`，旧别名 `none`）

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/paper-amber.json \
  --kicker "DOT · NOTES" \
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
  --kicker "DOT · ICON SYSTEM" \
  --title "dot-icon" \
  --subtitle "一套视觉宪章，一整套图标。" \
  --subtitle "十六张图，像同一个设计师画的。" \
  --tag "ONE SHEET · ONE STYLE · CONSISTENT ICONS" \
  --demo --layout panels \
  --out out/hero-panels.png
```

> `panels` / `device` **仅用于图标类仓库**。非图标类仓库请用 `image` / `cards` / `terminal` / `text-only`；严禁把角色或头像裁成九宫格填充。

## 画幅与色板

```bash
# 覆盖画幅
--width 1280 --height 640
--ratio 2:1          # 2:1 / 16:9 / 4:3 / 1:1

# 右上角 2×2 色板默认关闭；需要时显式打开
--show-swatch
--swatch accent --swatch rule --swatch ink --swatch rule
```
