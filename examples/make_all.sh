#!/usr/bin/env bash
# 一次生成 examples/out 下的各版式示例、亮暗双图与轻量组件。
set -euo pipefail
cd "$(dirname "$0")/.."
PY=".venv/bin/python"
[ -x "$PY" ] || PY=python3
mkdir -p examples/out

# 1. 软件仓库：自带配图（image，window 框）+ demo 配图 + 亮暗双图
"$PY" scripts/gh_theme.py hero --theme presets/blueprint.json \
  --kicker "OPEN SOURCE · SCREEN RECORDER" --title "your-app" \
  --subtitle "一个 macOS 录屏软件。" --tag "RECORD · EDIT · EXPORT" \
  --layout image --demo --frame window --dual \
  --out examples/out/hero-image.png

# 2. 错落双卡（cards）
"$PY" - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "scripts")
import gh_theme as gt

theme = gt.Theme.load(Path("presets/editorial-paper.json"))
out = Path("examples/out")
gt.demo_image(out / "card-a.png", theme, (520, 340))
gt.demo_image(out / "card-b.png", theme, (520, 340))
PY

"$PY" scripts/gh_theme.py hero --theme presets/editorial-paper.json \
  --kicker "OPEN SOURCE · STUDIO" --title "your-studio" \
  --subtitle "主界面与导出面板。一拍即成。" --tag "MACOS · RECORD · EDIT" \
  --layout cards --image examples/out/card-a.png --image examples/out/card-b.png \
  --out examples/out/hero-cards.png

# 3. CLI / Skill：终端命令卡（terminal，零图片依赖）
"$PY" scripts/gh_theme.py hero --theme presets/sketch-dot.json \
  --kicker "OPEN SOURCE · SKILL" --title "dot-github-theme" \
  --subtitle "纸感简约插画风 README 视觉。" --tag "ONE SHEET · ONE STYLE" \
  --layout terminal \
  --command '$ python3 scripts/gh_theme.py hero --image shot.png' \
  --command '-> out/hero.png' \
  --out examples/out/hero-terminal.png

# 4. 纯文字紧凑封面（text-only）
"$PY" scripts/gh_theme.py hero --theme presets/mono-ink.json \
  --kicker "OPEN SOURCE · NOTES" --title "your-repo" \
  --subtitle "一句话说清这是什么。" \
  --layout text-only --out examples/out/hero-text.png

# 5. 仅图标包类仓库：倾斜图标宫格（panels）
"$PY" scripts/gh_theme.py hero --theme presets/paper-teal.json \
  --kicker "OPEN SOURCE · ICON SYSTEM" --title "icon-pack" \
  --subtitle "一套视觉宪章，一整套图标。" --subtitle "十六张图，像同一个设计师画的。" \
  --tag "ONE SHEET · ONE STYLE · CONSISTENT ICONS" \
  --demo --layout panels --out examples/out/hero-panels.png

# 6. 暗色双图：分节标题条
"$PY" scripts/gh_theme.py section --theme presets/blueprint.json \
  --index 02 --kicker "WHAT IT IS" --title "这是什么" \
  --dual --out examples/out/section-02.svg

# 7. 轻量组件：徽章条 + 收尾分隔线（均输出亮暗双版）
"$PY" scripts/gh_theme.py badges --theme presets/editorial-paper.json \
  --item "License:MIT" --item "Python:3.10+" --item "Style:Paper" \
  --dual --out examples/out/badges.svg

"$PY" scripts/gh_theme.py footer --theme presets/editorial-paper.json \
  --text "Crafted with paper & ink" \
  --dual --out examples/out/footer.svg

echo "done: examples/out/"
