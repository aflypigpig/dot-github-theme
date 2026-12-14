# 示例

三个可以直接跑的示例，都只用仓库自带脚本和占位素材。

## 1. 最小封面（无素材）

```bash
python3 scripts/gh_theme.py hero \
  --title "your-repo" --kicker "DEMO" \
  --subtitle "一句话说清这是什么。" \
  --demo --out out/hero.png
```

`--demo` 会生成几何占位图标，用来先确认版式。

## 2. 工具类仓库（青绿 · 面板版式）

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/paper-teal.json \
  --kicker "DOT · ICON SYSTEM" \
  --title "dot-icon" \
  --subtitle "一套视觉宪章，一整套图标。" \
  --subtitle "十六张图，像同一个设计师画的。" \
  --tag "ONE SHEET · ONE STYLE · CONSISTENT ICONS" \
  --demo --layout panels \
  --out out/hero-teal.png
```

## 3. 产品类仓库（赭橙 · 手机框版式）

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/paper-amber.json \
  --kicker "DOT · ICON PACK TOOLCHAIN" \
  --title "your-app" \
  --subtitle "一个图标文件夹，一份包名映射。" \
  --subtitle "一条命令，一个能装的图标包。" \
  --tag "NO GRADLE · SIGNS ITSELF" \
  --demo --layout device \
  --command '$ build.py --icons ./set' \
  --command '  -> dist/app.apk' \
  --out out/hero-amber.png
```
