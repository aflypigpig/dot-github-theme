#!/usr/bin/env bash
# 建一个独立 venv 并装 Pillow + pytest，避免污染系统 Python。
set -euo pipefail
cd "$(dirname "$0")/.."

PY=python3
command -v uv >/dev/null 2>&1 && PY="uv python"

if [ ! -d .venv ]; then
  echo "==> 创建 .venv"
  if command -v uv >/dev/null 2>&1; then
    uv venv .venv --python 3.12 >/dev/null
  else
    "$PY" -m venv .venv
  fi
fi

echo "==> 安装依赖"
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet Pillow pytest

echo "==> 自检"
.venv/bin/python scripts/gh_theme.py check --theme presets/paper-teal.json
echo "完成。用 .venv/bin/python scripts/gh_theme.py --help 查看用法。"
