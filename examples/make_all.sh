#!/usr/bin/env bash
# 一次生成 examples/out 下的三张示例封面，便于对比版式和色板。
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p examples/out

python3 scripts/gh_theme.py hero --title "your-repo" --kicker "DEMO" \
  --subtitle "一句话说清这是什么。" --demo --out examples/out/hero-minimal.png

python3 scripts/gh_theme.py hero --theme presets/paper-teal.json \
  --kicker "DOT · ICON SYSTEM" --title "dot-icon" \
  --subtitle "一套视觉宪章，一整套图标。" --subtitle "十六张图，像同一个设计师画的。" \
  --tag "ONE SHEET · ONE STYLE · CONSISTENT ICONS" \
  --demo --layout panels --out examples/out/hero-teal.png

python3 scripts/gh_theme.py hero --theme presets/paper-amber.json \
  --kicker "DOT · ICON PACK TOOLCHAIN" --title "your-app" \
  --subtitle "一个图标文件夹，一份包名映射。" --subtitle "一条命令，一个能装的图标包。" \
  --tag "NO GRADLE · SIGNS ITSELF" --demo --layout device \
  --command '$ build.py --icons ./set' --command '  -> dist/app.apk' \
  --out examples/out/hero-amber.png

echo "done: examples/out/"
