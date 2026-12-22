<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/readme-hero-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/readme-hero-light.png">
    <img src="./assets/readme/readme-hero-light.png" width="100%" alt="dot-github-theme：纸感简约插画风 README 视觉规范，终端命令卡封面。">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/readme-badges-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/readme-badges-light.svg">
    <img src="./assets/readme/readme-badges-light.svg" alt="License:MIT · Python:3.10+ · Style:Paper">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/readme-section-02-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/readme-section-02-light.svg">
    <img src="./assets/readme/readme-section-02-light.svg" width="100%" alt="02 这是什么">
  </picture>
</p>

一套**通用、离线、纸感简约插画风格**的 GitHub README 视觉规范与生成器。不是加个 banner 就完事，而是让整篇 README 有骨架：封面说清它是什么，每一节用同一块标题条切开，读者滑动时始终知道自己在哪。

它不绑定任何个人账号、IP 或吉祥物：用户自有角色与品牌插画只作为外部图片通过 `--image` 接入。固定框架（纸感底纹 + 五层文字 + 矢量分节条）和展示槽位（Showcase）解耦：软件仓库放真实截图，CLI/Skill 放终端命令卡，没图放纯文字；只有图标包类仓库才用 3×3 宫格，绝不强迫所有项目凑九宫格。

它既是给 AI Agent 用的 Skill，也可以直接当命令行工具用 —— 一条命令出一张封面（可同时出亮 / 暗两版），另一条出任意数量的矢量标题条，还能生成轻量徽章条与收尾分隔线。

如果你只是想要一张好看的封面，随便找个在线工具更快。它适合的是：一个仓库要长期维护、README 会长到五六节、还想让几个仓库看起来像同一套设计。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/readme-section-03-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/readme-section-03-light.svg">
    <img src="./assets/readme/readme-section-03-light.svg" width="100%" alt="03 固定框架与展示槽位">
  </picture>
</p>

**纸感底纹。** 默认暖米 `#f4f2ec` 加 34px 极淡网格线 `#e9e6df`；也可切到 26px 点阵 `dots`（手账插画感）或 `none` 纯纸无纹理（极致黑白极简）。

**五层文字组。** 英文小标签（全大写、加字距）→ 一条 54×6 的暖高亮短线 → 大标题 → 一两行中文副标题 → 一行等宽说明。这五层让封面在 3 秒内说完「名字 / 定位 / 卖点」。

**开放展示槽位（按仓库类型选一个）。**

| layout | 适合 | 怎么传 |
| --- | --- | --- |
| `image`（默认） | 软件 / 工具 / 平台，放真实截图或自带插画 | `--image shot.png`，桌面软件加 `--frame window` |
| `cards` | 两张截图错落双卡 | `--image a.png --image b.png` |
| `terminal` | CLI / Skill / 自动化，零图片依赖 | `--layout terminal --command '$ ...'` |
| `text-only` | 没图的纯文字紧凑封面（旧别名 `none`） | `--layout text-only` |
| `panels` / `device` | **仅图标包类仓库**：倾斜 3×3 宫格 / 手机框 | `--tile-dir ./icons` 或 `--demo` |

颜色只出现在四个位置：纸底、炭黑墨、底纹、一枚 `accent` 强调色与一枚 `rule` 暖高亮。右上角 2×2 色板可选（默认不画，`--show-swatch` 才开）。

**简约插画美学契约。** 自带插画遵循 5 条通用契约：一图一隐喻、线稿优先、90/10 配色律、透明底留白呼吸、角色 / 插画出场节制（整篇最多 2 处，分节标题条严禁放位图或角色）。完整说明与可直接套用的中 / 英文 AI 生图 Prompt 模板见 [`references/illustration-guide.md`](./references/illustration-guide.md)。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/readme-section-04-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/readme-section-04-light.svg">
    <img src="./assets/readme/readme-section-04-light.svg" width="100%" alt="04 封面、标题条与轻量组件">
  </picture>
</p>

| 产物 | 格式 | 体积 | 用途 |
| --- | --- | --- | --- |
| 封面 | PNG 1200 宽 × 760 高（展示类）或 480（text-only） | ~100KB | README 顶部铺满，20px 透明圆角 |
| 分节标题条 | SVG 1200×138 | ~1.4KB | 每节开头，矢量不失真 |
| `badges` | SVG，宽度自适应 | <2KB | 顶部信息徽章条 |
| `footer` | SVG 1200×56 | <1KB | 文末收尾分隔线 / 尾标 |

`hero` / `section` / `badges` / `footer` 都支持 `--dual`：一次生成 `-light` 与 `-dark` 两版（暗色自动派生柔炭黑纸底 `#16181a`、深网格 `#23272c`、暖米白主字 `#edeae2`、柔和次字 `#a8adb5`），并在 stdout 打印可直接粘贴的 GitHub `<picture>` 片段（含 `prefers-color-scheme: dark` 与 `light`）。本页顶部与分节条就是 `--dual` 的真实输出。

标题会自动处理两件容易翻车的事：按可用宽度逐 2px 降字号，不会撞上右上角可选的色板；纯英文用 display 字体、含中文时切到 CJK 字体，不会画出方框。Hero PNG 统一加 20px 透明圆角和 1px 极淡边框 `#dcd7cd`，与 Section SVG 的 `rx="20"` 一致，亮 / 暗模式都干净。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/readme-section-05-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/readme-section-05-light.svg">
    <img src="./assets/readme/readme-section-05-light.svg" width="100%" alt="05 四套基底预设与暗色模式">
  </picture>
</p>

一套主题就是一个 JSON：

```jsonc
{
  "name": "editorial-paper",
  "colors": {
    "paper": "#f4f2ec",     // 暖纸底
    "ink": "#1f2429",       // 深炭黑：大标题、正文
    "ink_soft": "#565e66",  // 中性炭灰：副标题
    "grid": "#e9e6df",      // 网格 / 点阵色
    "accent": "#176b70",    // 主强调色
    "rule": "#e8a13c"       // 暖高亮色
  },
  "canvas": { "width": 1200, "height": 1200, "grid_step": 34, "pattern": "grid", "dot_step": 26 },
  "type": { "display_size": 96, "body_size": 34, "line_gap": 56 },
  "layout": { "margin": 84, "panel_cell": 150, "tilt": 8, "card_radius": 20, "border": "#dcd7cd" }
}
```

`canvas.pattern` 支持 `grid` / `dots` / `none`。仓库自带四套同源基底预设，另保留三套旧预设向后兼容：

| preset | 纸底与底纹 | 强调色 | 气质 |
| --- | --- | --- | --- |
| `editorial-paper.json` | `#f4f2ec` + `grid` | 青墨绿 `#176b70` / 暖高亮 `#e8a13c` | 出版物感 |
| `sketch-dot.json` | `#f7f4ed` + `dots` 26px | 深炭黑 `#1f2429` / 明黄 `#f5d547` | 手账插画风 |
| `mono-ink.json` | `#f5f4f0` + `none` | 浅灰 `#6b7076` / 炭墨 `#1a1c1e` | 极致黑白线稿风 |
| `blueprint.json` | `#f0f4f8` + `grid` | 深海蓝 `#2c5aa0` | 底层工程 / 架构风 |

旧预设 `paper-teal` / `paper-amber` / `paper-blue` 仍可直接使用（默认 `grid`）。做同一系列的两个仓库时，底色、底纹、墨色保持一致，只换 `accent` —— 并排看是一家人，分开看各有身份。旧主题里的 `extra` 键已移除，读到会忽略并回退到墨色。

字体按平台自动找：macOS 用 Avenir Next + PingFang + Menlo，Linux 用 DejaVu + Noto CJK，Windows 用 Segoe UI + 微软雅黑 + Consolas。找不到会明确报错，并告诉你怎么用环境变量指定。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/readme-section-06-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/readme-section-06-light.svg">
    <img src="./assets/readme/readme-section-06-light.svg" width="100%" alt="06 用到自己的仓库">
  </picture>
</p>

**安装**

```bash
python3 -m pip install Pillow
git clone https://github.com/aflypigpig/dot-github-theme
```

**检查环境**

```bash
cd dot-github-theme
python3 scripts/gh_theme.py check --theme presets/editorial-paper.json
```

**出封面（自带截图，亮暗双图）**

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/blueprint.json \
  --kicker "OPEN SOURCE · SCREEN RECORDER" \
  --title "your-app" \
  --subtitle "一句话说清这是什么。" \
  --subtitle "第二行补充场景或卖点。" \
  --tag "ONE SHEET · ONE STYLE" \
  --image ./docs/screenshot.png --frame window \
  --dual --out assets/readme/readme-hero.png
```

**出封面（CLI / Skill 终端卡）**

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/sketch-dot.json \
  --kicker "OPEN SOURCE · SKILL" --title "your-skill" \
  --subtitle "一句话说清这是什么。" \
  --layout terminal \
  --command '$ python3 scripts/gh_theme.py hero --image shot.png' \
  --dual --out assets/readme/readme-hero.png
```

**出封面（纯文字紧凑）**

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/mono-ink.json \
  --title "your-repo" --kicker "DEMO" \
  --subtitle "一句话说清这是什么。" \
  --layout text-only --out assets/readme/readme-hero.png
```

**出分节标题条**

```bash
python3 scripts/gh_theme.py section \
  --index 02 --kicker "WHAT IT IS" --title "这是什么" \
  --dual --out assets/readme/readme-section-02.svg
```

**出徽章条与收尾分隔线**

```bash
python3 scripts/gh_theme.py badges \
  --item "License:MIT" --item "Python:3.10+" --item "Style:Paper" \
  --dual --out assets/readme/readme-badges.svg

python3 scripts/gh_theme.py footer \
  --text "Crafted with paper & ink" \
  --dual --out assets/readme/readme-footer.svg
```

画幅可用 `--width` / `--height` 或 `--ratio 2:1|16:9|4:3|1:1` 覆盖。只有图标包类仓库才用 `--layout panels` / `--layout device`，没有真图标时加 `--demo` 生成中性占位图；`--image` 没有真截图时也可加 `--demo` 生成一张示意图。

**交给 Agent**

把仓库放进 Skill 目录（如 `~/.claude/skills/dot-github-theme/`），然后说：

```text
[$dot-github-theme] 给我的仓库做一套 README 视觉：
封面用 blueprint 预设，放我提供的截图 ./docs/main.png（macOS 窗口框），
五节标题条配「是什么 / 为什么 / 流程 / 能力 / 上手」，全部输出亮暗双图。
```

<details>
<summary><strong>仓库里有什么</strong></summary>

- `SKILL.md`：完整工作流、视觉规则与页面骨架
- `references/design-spec.md`：每个数值的来历、暗色派生、常见错误对照
- `references/illustration-guide.md`：5 条简约插画美学契约与中 / 英文 AI 生图 Prompt 模板
- `presets/`：4 套基底预设 + 3 套旧预设
- `scripts/gh_theme.py`：生成器（`hero` / `section` / `badges` / `footer` / `check`）
- `tests/`：70 项用例

</details>

## 已知限制

- 封面是位图，字体必须在生成机器上存在；换机器要重新生成才能改字。
- 自动降字号在 40px 停止，特别长的标题仍需自己缩短，或用 `--title-size` 指定。
- 标题条 SVG 用系统字体栈而非内嵌字体，不同平台字形会略有差异，但排版位置一致。
- `image` 只嵌 1 张图，要两张用 `cards`；原图不改内容，只做等比缩放 + 20px 圆角。
- `panels` 默认 3 列，超过 9 个会折行；`device` 适合 12–16 个。二者仅用于图标包类仓库，非图标仓库严禁凑九宫格，也严禁裁剪角色头像填充。
- 暗色版由亮色主题自动派生，`accent` 会提亮以保持对比度；需要完全自定义暗色时，可另写一份暗色 preset 直接传给 `--theme`。
- `--dual` 会在 `--out` 旁生成 `-light` / `-dark` 两份文件，不会写出 `--out` 本身。
- 没有做多语言：标签、标题都由你传，脚本不翻译。

## 相关项目

- [`dot-icon`](https://github.com/aflypigpig/dot-icon)：成套图标生成与导出（`panels` / `device` 版式的典型用户）。
- [`dot-iconpack-apk`](https://github.com/aflypigpig/dot-iconpack-apk)：把图标打包成可安装的 Android 图标包。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/readme-footer-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/readme-footer-light.svg">
    <img src="./assets/readme/readme-footer-light.svg" width="100%" alt="Crafted with paper &amp; ink">
  </picture>
</p>

## License

MIT
