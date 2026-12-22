---
name: dot-github-theme
description: "通用、离线、纸感简约插画风格的 GitHub README 视觉规范与生成器：暖纸底 + 可配置底纹（grid/dots/none）+ 固定五层文字 + 开放展示槽位（自带配图 / 错落双卡 / 终端命令卡 / 纯文字 / 仅图标类用 3×3 宫格）+ 每节一条 1200×138 矢量标题条 + 暗色双图 --dual + badges / footer 轻量 SVG 组件。按仓库类型选择展示槽位，绝不强迫非图标仓库凑九宫格。适合给开源项目、内部工具、桌面 App、CLI、Skill、作品集仓库写有质感的 README 封面与分节。"
---

# dot-github-theme

给 GitHub 仓库做一套通用的、纸感简约插画风 README 视觉。核心不是"加个 banner"，而是让整篇 README 有骨架：封面说清它是什么，每一节用同一块标题条切开，读者滑动时始终知道自己在哪。

它不绑定任何个人账号、IP 或吉祥物：用户自有角色、品牌插画只作为**外部图片**通过 `--image` 接入，不写死在规范里。

> [!warning] AI 防呆红线（做任何仓库之前先读）
> 1. **先看仓库类型再选 layout，绝不默认 panels。**
>    - 软件 / App / 工具 / 平台 → `--image` 放真实截图或自带图（桌面软件加 `--frame window`）；两张图用 `--layout cards`。
>    - CLI / Skill / 脚本 / 自动化 → `--layout terminal --command "..."`（零图片依赖）。
>    - 没图、或只是配置 / 规范 / 纯文字仓库 → `--layout text-only`（紧凑画幅，不留大片空白）。
>    - **只有真正的图标包类仓库才允许 `--layout panels` / `--layout device`。非图标类仓库严禁用 `panels` 凑九宫格。**
> 2. **严禁把角色 / 头像裁成 9 或 18 个方格当图标填充，也不要把无关素材硬塞进 3×3 几何占位框。** 用户自带插画整张放进 `--image` / `--layout cards`；若使用用户自有 IP，保持其标准造型与原色，不擅自改色或反色。整篇 README 最多 2 处出现角色 / 大插画（Hero 与可选 Footer / 限制区），**分节标题条 SVG 严禁放角色或位图**。
> 3. **色板规范**：暖纸底 + 深炭黑墨 + 一枚 `accent` 强调色 + 一枚 `rule` 暖高亮。强调色按品类或预设切换，画面 ≤10% 用高亮色点睛；不要引入未在主题里定义的杂色。

## 这套视觉长什么样

由「**固定框架**」和「**开放展示槽位（Showcase）**」两部分组成，二者解耦：

### 固定框架（所有仓库共用，不随仓库类型变化）

1. **纸感底纹**：暖纸底 + 可配置底纹 `canvas.pattern`：
   - `grid`（默认）：34px 极淡不透明网格线，像方格纸；
   - `dots`：26px 极淡点阵，手账 / 插画感最强；
   - `none`：纯纸感无纹理，极致黑白极简。
2. **五层文字组**：英文小标签（全大写、加字距，accent 色）→ 54×6 暖高亮短线 → 大标题（炭黑）→ 一到两行中文副标题（炭灰）→ 一行等宽说明。封面在 3 秒内说完"名字 / 定位 / 卖点"。
3. **分节标题条**：SVG 1200×138，同一张纸、圆角 20、暖高亮短线、炭黑标题、右下角 14% 不透明度序号；右侧小色点可选（`--no-swatch` 关闭），**不放位图和角色**。
4. **20px 圆角 + 1px 极淡边框**：Hero PNG 透明圆角与 Section SVG 的 `rx="20"` 统一。

### 开放展示槽位（按仓库类型选一个）

| layout | 用途 | 必传参数 | 默认画幅 | 备注 |
|---|---|---|---|---|
| `image` | **主推默认**。软件截图、架构图、用户自有插画 | `--image <path>`（未指定 layout 时自动选用） | 1200×760 | 等比缩放居中、20px 圆角、柔和阴影；`--frame plain\|window` |
| `cards` | 两张图错落双卡 | 两张以上 `--image`（自动选用或显式） | 1200×760 | 轻微反向倾斜 ±3.5° + 阴影 |
| `terminal` | CLI / Skill 命令演示 | `--layout terminal --command "..."`（可多次） | 1200×760 | 零图片依赖，暖高亮 `$` 提示符 |
| `text-only` | 纯文字紧凑封面（旧别名 `none`） | 无 | 1200×480 | 底部不留空；`--height` 可改 |
| `panels` | **仅图标类仓库**：两块倾斜 3×3 图标宫格 | `--tile-dir` / `--tile` / `--demo` | 主题高度（1200） | 完整保留旧能力 |
| `device` | **仅图标类仓库**：手机框图标预览 | 同上 | 主题高度 | 适合 12–16 个图标 |

画幅可用 `--width` / `--height` / `--ratio 2:1|16:9|4:3|1:1` 覆盖。右上角 2×2 色板默认不画，只有传 `--show-swatch` 或 `--swatch accent --swatch rule ...` 时才画。

## 插画怎么画：美学契约与 Prompt 模板

需要用户自有插画时，先读 [`references/illustration-guide.md`](references/illustration-guide.md)。它给出 5 条美学契约（一图一隐喻、线稿优先、90/10 配色律、透明底留白、角色出场节制）以及可直接套用的中 / 英文 AI 生图 Prompt 骨架（占位符 `{project_metaphor}` / `{accent_hex}` / `{paper_hex}` 与负面禁词）。生成后整张通过 `--image` 接入，不要裁剪重排成宫格。

## 两种产物 + 三个轻量组件

| 产物 | 格式 | 用途 |
|---|---|---|
| 封面 hero | PNG，默认 1200 宽（展示类 760 高） | README 顶部，`width="100%"` 铺满 |
| 分节标题条 | SVG，1200×138 | 每节开头，矢量所以任意宽度都清晰，约 1.4KB |
| `badges` | SVG，约 0.5–1KB | 顶部信息徽章条：`License:MIT` / `Python:3.10+` |
| `footer` | SVG，<1KB | 文末收尾分隔线或尾标文字 |

`hero` / `section` / `badges` / `footer` 全部支持 `--dual`：基于同一套参数同时生成 `-light` 与 `-dark` 两版（暗色自动派生柔炭黑纸底 `#16181a`、深网格 `#23272c`、暖米白主字 `#edeae2`、柔和次字 `#a8adb5`），并在 stdout 打印可直接粘贴进 README 的 `<picture>` 片段（含 `prefers-color-scheme: dark` 与 `light`）。

## 快速开始

```bash
python3 -m pip install Pillow

# 检查主题和字体是否可用（会打印底纹类型）
python3 scripts/gh_theme.py check --theme presets/editorial-paper.json

# ① 软件 / 工具仓库：嵌入自己的截图，并同时输出亮 / 暗两版
python3 scripts/gh_theme.py hero \
  --theme presets/blueprint.json \
  --kicker "OPEN SOURCE · SCREEN RECORDER" \
  --title "your-app" \
  --subtitle "一句话说清这是什么。" \
  --subtitle "第二行补充场景或卖点。" \
  --tag "MACOS · RECORD · EDIT" \
  --image ./docs/screenshot.png \
  --frame window \
  --dual \
  --out assets/readme/readme-hero.png

# ② CLI / Skill / 自动化：终端命令卡（零图片依赖）
python3 scripts/gh_theme.py hero \
  --theme presets/sketch-dot.json \
  --kicker "OPEN SOURCE · SKILL" \
  --title "your-skill" \
  --subtitle "纸感简约插画风 README 视觉。" \
  --layout terminal \
  --command '$ python3 scripts/gh_theme.py hero --image shot.png' \
  --command '$ python3 scripts/gh_theme.py section --index 02 --out s.svg' \
  --dual \
  --out assets/readme/readme-hero.png

# ③ 没有配图：纯文字紧凑封面
python3 scripts/gh_theme.py hero \
  --title "your-repo" --kicker "DEMO" \
  --subtitle "一句话说清这是什么。" \
  --layout text-only --out assets/readme/readme-hero.png

# ④ 分节标题条（--dual 输出 light / dark 两版）
python3 scripts/gh_theme.py section \
  --index 02 --kicker "WHAT IT IS" --title "这是什么" \
  --dual --out assets/readme/readme-section-02.svg

# ⑤ 徽章条与收尾分隔线
python3 scripts/gh_theme.py badges \
  --item "License:MIT" --item "Python:3.10+" --item "Style:Paper" \
  --dual --out assets/readme/readme-badges.svg

python3 scripts/gh_theme.py footer \
  --text "Crafted with paper & ink" \
  --dual --out assets/readme/readme-footer.svg
```

只有图标包类仓库才用 `--layout panels` / `--layout device`，没有真图标时加 `--demo` 生成中性占位图。

## 主题与 4 套基底预设

主题是一个 JSON，放在 `presets/`：

```jsonc
{
  "name": "editorial-paper",
  "colors": {
    "paper": "#f4f2ec",     // 暖纸底
    "ink": "#1f2429",       // 深炭黑：大标题、正文
    "ink_soft": "#565e66",  // 中性炭灰：副标题
    "grid": "#e9e6df",      // 网格 / 点阵色（必须不透明，Alpha 会被丢掉）
    "accent": "#176b70",    // 按品类更换的主强调色：小标签、色板、序号
    "rule": "#e8a13c"       // 暖高亮色：短线、终端提示符
  },
  "canvas": { "width": 1200, "height": 1200, "grid_step": 34, "pattern": "grid", "dot_step": 26 },
  "type": { "display_size": 96, "body_size": 34, "line_gap": 56 },
  "layout": { "margin": 84, "panel_cell": 150, "tilt": 8, "card_radius": 20, "border": "#dcd7cd" }
}
```

`canvas.pattern` 支持 `grid` / `dots` / `none`。四套同源基底预设：

| preset | 纸底与底纹 | 主强调色 | 气质 |
|---|---|---|---|
| `editorial-paper.json` | `#f4f2ec` + `grid` | 青墨绿 `#176b70` / 暖高亮 `#e8a13c` | 出版物感 |
| `sketch-dot.json` | `#f7f4ed` + `dots` 26px | 深炭黑 `#1f2429` / 明黄 `#f5d547` | 手账插画风 |
| `mono-ink.json` | `#f5f4f0` + `none` | 浅灰 `#6b7076` / 炭墨 `#1a1c1e` | 极致黑白线稿风 |
| `blueprint.json` | `#f0f4f8` + `grid` | 深海蓝 `#2c5aa0` | 底层工程 / 架构风 |

旧预设 `paper-teal.json` / `paper-amber.json` / `paper-blue.json` 继续保留并向后兼容（默认 `pattern: "grid"`）。旧主题里若还有 `extra` 键会被忽略、回退到墨色。

## 字体

脚本按平台自动找：macOS 用 Avenir Next + PingFang + Menlo，Linux 用 DejaVu/Liberation + Noto CJK，Windows 用 Segoe UI + 微软雅黑 + Consolas。找不到时会明确报错并提示用环境变量指定：

```bash
export DOT_GH_THEME_FONT_DISPLAY="/path/to/Display-Bold.otf"
export DOT_GH_THEME_FONT_BODY="/path/to/SourceHanSansSC-Regular.otf"
export DOT_GH_THEME_FONT_MONO="/path/to/JetBrainsMono-Regular.ttf"
```

大标题会自动判断：纯英文用 display 字体（更紧凑、更有形），含中文时切到 CJK 字体，避免出现方框。标题还会按可用宽度自动降字号，不会撞上右上角的可选色板。

## 页面的写法

视觉只是外壳，README 的骨架才是重点。这套风格配的正文结构是固定的五节：

```text
① hero          —— 它是什么，一句话
② WHAT IT IS    —— 解决谁的什么问题，适合什么、不适合什么
③ WHY / HOW     —— 为什么这么做，或输入怎么约定
④ PIPELINE      —— 流程树 + 一条可复制的命令
⑤ ON DEVICE / STYLES —— 真实验证记录或能力清单
⑥ GET STARTED   —— 三种上手方式，最后折叠仓库结构
```

两条经验：

- **先说边界再说能力**。"不适合 16–24px 的按钮图标"这种句子放在第二节，比堆十个特性更能建立信任。
- **数字要具体**。"148 项测试"、"0.7px 拟合误差"、"54 条真机记录"比"高度可靠"有说服力。

## 已知限制

- 封面是位图，字体必须在生成机器上存在；换机器重新生成才能改字。
- 自动降字号只在最小 40px 处停止，特别长的标题需要自己缩短或调 `--title-size`。
- 标题条 SVG 的字体由读者浏览器决定，用的是系统字体栈，不是嵌入字体；不同平台字形会略有差异，但排版位置一致。
- `panels` 默认 3 列，超过 9 个会折行；`device` 适合展示 12–16 个。二者只该用于图标类仓库。
- `image` 只嵌入 1 张图；要两张就用 `cards`。原图不做任何内容改动，只做等比缩放 + 圆角。
- 暗色版由亮色主题自动派生（纸底 / 网格 / 墨色 / 边框），`accent` 会提亮以保持对比度；如果要完全自定义暗色，可另写一份暗色 preset 并直接传给 `--theme`。
- `--dual` 会在 `--out` 旁生成 `-light` / `-dark` 两份文件，不会写出 `--out` 本身。

## 仓库结构

```
presets/             7 套主题 JSON（4 套基底 + 3 套旧预设）
scripts/gh_theme.py  生成器（hero / section / badges / footer / check）
references/          设计规范、插画美学契约与 Prompt 模板
examples/            可直接运行的示例
tests/               自动化测试
```

## License

MIT
