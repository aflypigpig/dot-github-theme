#!/usr/bin/env bash
# 一次生成 examples/out 下的各版式示例封面，便于对比槽位与色板。
set -euo pipefail
cd "$(dirname "$0")/.."
PY=".venv/bin/python"
[ -x "$PY" ] || PY=python3
mkdir -p examples/out

# 1. 软件仓库：自带配图（image，window 框）+ demo 配图
"$PY" scripts/gh_theme.py hero --theme presets/paper-blue.json \
  --kicker "DOT · SCREEN RECORDER" --title "dot-studio" \
  --subtitle "一个 macOS 录屏软件。" --tag "RECORD · EDIT · EXPORT" \
  --layout image --demo --frame window --out examples/out/hero-image.png

# 2. 错落双卡（cards）
"$PY" - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "scripts")
import gh_theme as gt

theme = gt.Theme.load(Path("presets/paper-teal.json"))
out = Path("examples/out")
gt.demo_image(out / "card-a.png", theme, (520, 340))
gt.demo_image(out / "card-b.png", theme, (520, 340))
PY

"$PY" scripts/gh_theme.py hero --theme presets/paper-teal.json \
  --kicker "DOT · STUDIO" --title "dot-studio" \
  --subtitle "主界面与导出面板。一拍即成。" --tag "MACOS · RECORD · EDIT" \
  --layout cards --image examples/out/card-a.png --image examples/out/card-b.png \
  --out examples/out/hero-cards.png

# 3. CLI / Skill：终端命令卡（terminal，零图片依赖）
"$PY" scripts/gh_theme.py hero --theme presets/paper-blue.json \
  --kicker "DOT · SKILL" --title "dot-github-theme" \
  --subtitle "纸感网格 README 视觉规范。" --tag "ONE SHEET · ONE STYLE" \
  --layout terminal \
  --command '$ python3 scripts/gh_theme.py hero --image shot.png' \
  --command '-> out/hero.png' \
  --out examples/out/hero-terminal.png

# 4. 纯文字紧凑封面（text-only）
"$PY" scripts/gh_theme.py hero --theme presets/paper-amber.json \
  --kicker "DOT · NOTES" --title "your-repo" \
  --subtitle "一句话说清这是什么。" \
  --layout text-only --out examples/out/hero-text.png

# 5. 仅图标包类仓库：倾斜图标宫格（panels）
"$PY" scripts/gh_theme.py hero --theme presets/paper-teal.json \
  --kicker "DOT · ICON SYSTEM" --title "dot-icon" \
  --subtitle "一套视觉宪章，一整套图标。" --subtitle "十六张图，像同一个设计师画的。" \
  --tag "ONE SHEET · ONE STYLE · CONSISTENT ICONS" \
  --demo --layout panels --out examples/out/hero-panels.png

echo "done: examples/out/"
