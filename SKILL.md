---
name: dot-github-theme
description: "为 GitHub 仓库做 DOT 纸感网格风格的 README 视觉：暖米纸底 + 固定五层文字 + 开放展示槽位（自带配图 / 错落双卡 / 终端命令卡 / 纯文字 / 仅图标类用 3×3 宫格）+ 每节一条 1200×138 矢量标题条。按仓库类型选择展示槽位，绝不强迫非图标仓库凑九宫格。适合给开源项目、内部工具、macOS App、Skill、作品集仓库写有质感的 README 封面与分节。"
---

# dot-github-theme

给 GitHub 仓库做一套统一的 README 视觉。核心不是"加个 banner"，而是让整篇 README 有骨架：封面说清它是什么，每一节用同一块标题条切开，读者滑动时始终知道自己在哪。

> [!warning] AI 防呆红线（做任何仓库之前先读）
> 1. **先看仓库类型再选 layout，绝不默认 panels。**
>    - 软件 / App / 工具 / 平台 → `--image` 放真实截图或自带图（桌面软件加 `--frame window`）；两张图用 `--layout cards`。
>    - CLI / Skill / 脚本 / 自动化 → `--layout terminal --command "..."`（零图片依赖）。
>    - 没图、或只是配置 / 规范 / 纯文字仓库 → `--layout text-only`（紧凑画幅，不留大片空白）。
>    - **只有真正的图标包类仓库才允许 `--layout panels` / `--layout device`。非图标类仓库严禁用 `panels` 凑九宫格。**
> 2. **严禁把角色 / 头像裁成 9 或 18 个方格当图标填充，也不要把无关素材硬塞进 3×3 几何占位框。** 用户自带插画（例如 DOT 与猫）默认整张放进 `--image` / `--layout cards`；DOT 角色默认 **Standard 标准版**，**严禁把实心炭黑圆头反色成白头、绿头或彩头**；整篇 README 最多 2 处出现角色（Hero 与可选 Footer / 限制区），**分节标题条 SVG 严禁放角色或位图**。
> 3. **DOT 色板规范**：暖米纸底 `#f4f2ec` + 深炭黑墨 `#1f2429` + 明黄荧光笔短线和提示符 `#f5d547`（超级符号）+ 按品类只换 `accent`（teal 工具 / amber 内容 / blue Agent 自动化）。**黄绿色只留给发财的眼睛，严禁作为 UI 强调色或色板方块。**

## 这套视觉长什么样

由「**固定框架**」和「**开放展示槽位（Showcase）**」两部分组成，二者解耦：

### 固定框架（所有仓库共用，不随仓库类型变化）

1. **纸感网格底**：暖米 `#f4f2ec` + 34px 极淡不透明网格线 `#e9e6df`，像方格纸。比纯白柔和，也比深色 banner 更适合放中文长文。
2. **五层文字组**：英文小标签（全大写、加字距，accent 色）→ 54×6 明黄荧光笔短线 `#f5d547` → 大标题（炭黑 `#1f2429`）→ 一到两行中文副标题（炭灰 `#565e66`）→ 一行等宽说明。封面在 3 秒内说完"名字 / 定位 / 卖点"。
3. **分节标题条**：SVG 1200×138，同一张纸、圆角 20、明黄短线、炭黑标题、右下角 14% 不透明度序号；右侧小色点可选（`--no-swatch` 关闭），**不放位图和角色**。

### 开放展示槽位（按仓库类型选一个）

| layout | 用途 | 必传参数 | 默认画幅 | 备注 |
|---|---|---|---|---|
| `image` | **主推默认**。软件截图、架构图、DOT 插画 | `--image <path>`（未指定 layout 时自动选用） | 1200×760 | 等比缩放居中、20px 圆角、柔和阴影；`--frame plain\|window` |
| `cards` | 两张图错落双卡 | 两张以上 `--image`（自动选用或显式） | 1200×760 | 轻微反向倾斜 ±3.5° + 阴影 |
| `terminal` | CLI / Skill 命令演示 | `--layout terminal --command "..."`（可多次） | 1200×760 | 零图片依赖，明黄高亮 `$` 提示符 |
| `text-only` | 纯文字紧凑封面（旧别名 `none`） | 无 | 1200×480 | 底部不留空；`--height` 可改 |
| `panels` | **仅图标类仓库**：两块倾斜 3×3 图标宫格 | `--tile-dir` / `--tile` / `--demo` | 主题高度（1200） | 完整保留旧能力 |
| `device` | **仅图标类仓库**：手机框图标预览 | 同上 | 主题高度 | 适合 12–16 个图标 |

画幅可用 `--width` / `--height` / `--ratio 2:1|16:9|4:3|1:1` 覆盖。Hero PNG 统一加 20px 透明圆角 + 1px 极淡边框 `#dcd7cd`，与 Section SVG 的 `rx="20"` 一致，亮/暗模式都干净。

右上角 2×2 色板改为**可选**：默认不画，只有传 `--show-swatch` 或 `--swatch accent --swatch rule ...` 时才画，避免喧宾夺主。

## 两种产物

| 产物 | 格式 | 用途 |
|---|---|---|
| 封面 hero | PNG，默认 1200 宽（展示类 760 高） | README 顶部，`width="100%"` 铺满 |
| 分节标题条 | SVG，1200×138 | 每节开头，矢量所以任意宽度都清晰，约 1.4KB |

用 SVG 而不是 PNG 做标题条，是这套方案最省体积的地方：五节加起来不到 8KB，而五张 PNG 会是几百 KB。

## 快速开始

```bash
python3 -m pip install Pillow

# 检查主题和字体是否可用
python3 scripts/gh_theme.py check --theme presets/paper-teal.json

# ① 软件 / 工具仓库：嵌入自己的截图（默认 layout，不用写 --layout image）
python3 scripts/gh_theme.py hero \
  --theme presets/paper-blue.json \
  --kicker "DOT · SCREEN RECORDER" \
  --title "dot-studio" \
  --subtitle "一句话说清这是什么。" \
  --subtitle "第二行补充场景或卖点。" \
  --tag "MACOS · RECORD · EDIT" \
  --image ./docs/screenshot.png \
  --frame window \
  --out assets/readme/readme-hero.png

# ② CLI / Skill / 自动化：终端命令卡（零图片依赖）
python3 scripts/gh_theme.py hero \
  --theme presets/paper-blue.json \
  --kicker "DOT · SKILL" \
  --title "dot-github-theme" \
  --subtitle "纸感网格 README 视觉规范。" \
  --layout terminal \
  --command '$ python3 scripts/gh_theme.py hero --image shot.png' \
  --command '$ python3 scripts/gh_theme.py section --index 02 --out s.svg' \
  --out assets/readme/readme-hero.png

# ③ 没有配图：纯文字紧凑封面
python3 scripts/gh_theme.py hero \
  --title "your-repo" --kicker "DEMO" \
  --subtitle "一句话说清这是什么。" \
  --layout text-only --out assets/readme/readme-hero.png

# ④ 分节标题条
python3 scripts/gh_theme.py section \
  --index 02 --kicker "WHAT IT IS" --title "这是什么" \
  --out assets/readme/readme-section-02.svg
```

只有图标包类仓库才用 `--layout panels` / `--layout device`，没有真图标时加 `--demo` 生成中性占位图。

## 主题

主题是一个 JSON，放在 `presets/`：

```jsonc
{
  "name": "paper-teal",
  "colors": {
    "paper": "#f4f2ec",     // 暖米纸底
    "ink": "#1f2429",       // 深炭黑：大标题、正文（与 DOT 实心炭黑圆头一致）
    "ink_soft": "#565e66",  // 中性炭灰：副标题
    "grid": "#e9e6df",      // 34px 网格线（必须不透明，Alpha 会被丢掉）
    "accent": "#176b70",    // 按品类更换的主强调色：小标签、色板、序号
    "rule": "#f5d547"       // 明黄荧光笔色（超级符号）：短线、终端提示符
  },
  "canvas": { "width": 1200, "height": 1200, "grid_step": 34 },
  "type": { "display_size": 96, "body_size": 34, "line_gap": 56 },
  "layout": { "margin": 84, "panel_cell": 150, "tilt": 8, "card_radius": 20, "border": "#dcd7cd" }
}
```

仓库自带三套 preset，底色、网格、墨色、明黄短线完全一致，只换 `accent`：

| preset | accent | 适合 |
|---|---|---|
| `paper-teal.json` | `#176b70` | 工具 / 资产 / 图标包类 |
| `paper-amber.json` | `#b0582a` | 内容 / 媒体 / 图文类 |
| `paper-blue.json` | `#2c5aa0` | Agent / 系统 / 自动化 / Skill 类 |

做同一系列的两个仓库时，只换 `accent`，看起来就是一家人。旧主题里如果还有 `extra` 键会被忽略、回退到墨色，不再使用无品牌出处的紫色 `#7568d8`。

## 字体

脚本按平台自动找：macOS 用 Avenir Next + PingFang + Menlo，Linux 用 DejaVu/Liberation + Noto CJK，Windows 用 Segoe UI + 微软雅黑 + Consolas。找不到时会明确报错并提示用环境变量指定：

```bash
export DOT_GH_THEME_FONT_DISPLAY="/path/to/Display-Bold.otf"
export DOT_GH_THEME_FONT_BODY="/path/to/SourceHanSansSC-Regular.otf"
export DOT_GH_THEME_FONT_MONO="/path/to/JetBrainsMono-Regular.ttf"
```

大标题会自动判断：纯英文用 display 字体（更紧凑、更有形），含中文时切到 CJK 字体，避免出现方框。标题还会按可用宽度自动降字号，不会撞上右上角的色板。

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
- 只做了浅色纸感这一种基调；深色主题需要改 `paper`/`ink`/`grid` 三个值，但阴影和面板底色也要一起调。

## 仓库结构

```
presets/             三套主题 JSON（teal / amber / blue）
scripts/gh_theme.py  生成器（hero / section / check）
references/          设计规范与排版细则
examples/            可直接运行的示例
tests/               自动化测试
```

## License

MIT
