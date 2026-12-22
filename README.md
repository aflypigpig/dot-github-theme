<p align="center">
  <img src="./assets/readme/readme-hero.png" width="100%" alt="dot-github-theme：纸感网格 README 视觉，终端命令卡封面。">
</p>

<p align="center">
  <img src="./assets/readme/readme-section-02.svg" width="100%" alt="02 dot-github-theme 是什么">
</p>

给 GitHub 仓库做一套统一的 README 视觉。不是加个 banner 就完事，而是让整篇 README 有骨架：封面说清它是什么，每一节用同一块标题条切开，读者滑动时始终知道自己在哪。

它是给 AI Agent 用的 Skill，也可以直接当命令行工具用 —— 一条命令出一张封面，另一条出任意数量的矢量标题条。**固定框架（纸感网格 + 五层文字 + 矢量分节条）和展示槽位（Showcase）解耦**：软件仓库放真实截图，CLI/Skill 放终端命令卡，没图放纯文字；只有图标包类仓库才用 3×3 宫格，绝不强迫所有项目凑九宫格。

如果你只是想要一张好看的封面，随便找个在线工具更快。它适合的是：一个仓库要长期维护、README 会长到五六节、还想让几个仓库看起来像同一套设计。

<p align="center">
  <img src="./assets/readme/readme-section-03.svg" width="100%" alt="03 三个固定元素与展示槽位">
</p>

**纸感网格底。** 暖米 `#f4f2ec` 加 34px 的极淡网格线 `#e9e6df`。比纯白柔和，也不会像深色 banner 那样把中文压得喘不过气。

**五层文字组。** 英文小标签（全大写、加字距）→ 一条 54×6 的明黄荧光笔短线 `#f5d547` → 大标题（炭黑 `#1f2429`）→ 一两行中文副标题 → 一行等宽说明。这五层让封面在 3 秒内说完「名字 / 定位 / 卖点」。

**开放展示槽位（按仓库类型选一个）。**

| layout | 适合 | 怎么传 |
| --- | --- | --- |
| `image`（默认） | 软件 / 工具 / 平台，放真实截图或自带插画 | `--image shot.png`，桌面软件加 `--frame window` |
| `cards` | 两张截图错落双卡 | `--image a.png --image b.png` |
| `terminal` | CLI / Skill / 自动化，零图片依赖 | `--layout terminal --command '$ ...'` |
| `text-only` | 没图的纯文字紧凑封面（旧别名 `none`） | `--layout text-only` |
| `panels` / `device` | **仅图标包类仓库**：倾斜 3×3 宫格 / 手机框 | `--tile-dir ./icons` 或 `--demo` |

颜色只出现在四个品牌位置：纸底、炭黑墨、网格线、明黄荧光笔，再按品类只换一个 `accent`。右上角 2×2 色板改为可选（默认不画，`--show-swatch` 才开）。黄绿色只留给 DOT 的猫「发财」眼睛，不作 UI 强调色。

<p align="center">
  <img src="./assets/readme/readme-section-04.svg" width="100%" alt="04 封面与标题条">
</p>

| 产物 | 格式 | 体积 | 用途 |
| --- | --- | --- | --- |
| 封面 | PNG 1200 宽 × 760 高（展示类）或 480（text-only） | ~50–100KB | README 顶部铺满，20px 圆角 |
| 分节标题条 | SVG 1200×138 | ~1.4KB | 每节开头，矢量不失真 |

五条标题条加起来不到 8KB，换成 PNG 会是几百 KB —— 这是这套方案最省的地方。

标题会自动处理两件容易翻车的事：按可用宽度逐 2px 降字号，不会撞上右上角可选的色板；纯英文用 display 字体、含中文时切到 CJK 字体，不会画出方框。Hero PNG 统一加 20px 透明圆角和 1px 极淡边框 `#dcd7cd`，与 Section SVG 的 `rx="20"` 一致，亮 / 暗模式都干净。

<p align="center">
  <img src="./assets/readme/readme-section-05.svg" width="100%" alt="05 换一套色板">
</p>

一套主题就是一个 JSON：

```jsonc
{
  "name": "paper-teal",
  "colors": {
    "paper": "#f4f2ec",     // 暖米纸底
    "ink": "#1f2429",       // 深炭黑：大标题、正文
    "ink_soft": "#565e66",  // 中性炭灰：副标题
    "grid": "#e9e6df",      // 34px 网格线
    "accent": "#176b70",    // 按品类更换的主强调色
    "rule": "#f5d547"       // 明黄荧光笔色（超级符号）
  },
  "canvas": { "width": 1200, "height": 1200, "grid_step": 34 },
  "type": { "display_size": 96, "body_size": 34, "line_gap": 56 },
  "layout": { "margin": 84, "panel_cell": 150, "tilt": 8, "card_radius": 20, "border": "#dcd7cd" }
}
```

仓库自带三套：青绿 `paper-teal` 偏工具 / 资产类，赭橙 `paper-amber` 偏内容 / 媒体类，靛蓝 `paper-blue` 偏 Agent / 系统 / 自动化类。做同一系列的两个仓库时，底色、网格、墨色、明黄短线保持一致，只换 `accent` —— 并排看是一家人，分开看各有身份。旧主题里的紫色 `extra` 已移除，读到会忽略并回退到墨色。

字体按平台自动找：macOS 用 Avenir Next + PingFang + Menlo，Linux 用 DejaVu + Noto CJK，Windows 用 Segoe UI + 微软雅黑 + Consolas。找不到会明确报错，并告诉你怎么用环境变量指定。

<p align="center">
  <img src="./assets/readme/readme-section-06.svg" width="100%" alt="06 用到自己的仓库">
</p>

**安装**

```bash
python3 -m pip install Pillow
git clone https://github.com/aflypigpig/dot-github-theme
```

**检查环境**

```bash
cd dot-github-theme
python3 scripts/gh_theme.py check --theme presets/paper-teal.json
```

**出封面（自带截图）**

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/paper-blue.json \
  --kicker "DOT · SCREEN RECORDER" \
  --title "dot-studio" \
  --subtitle "一句话说清这是什么。" \
  --subtitle "第二行补充场景或卖点。" \
  --tag "ONE SHEET · ONE STYLE" \
  --image ./docs/screenshot.png --frame window \
  --out assets/readme/readme-hero.png
```

**出封面（CLI / Skill 终端卡）**

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/paper-blue.json \
  --kicker "DOT · SKILL" --title "your-skill" \
  --subtitle "一句话说清这是什么。" \
  --layout terminal \
  --command '$ python3 scripts/gh_theme.py hero --image shot.png' \
  --out assets/readme/readme-hero.png
```

**出封面（纯文字紧凑）**

```bash
python3 scripts/gh_theme.py hero \
  --title "your-repo" --kicker "DEMO" \
  --subtitle "一句话说清这是什么。" \
  --layout text-only --out assets/readme/readme-hero.png
```

**出分节标题条**

```bash
python3 scripts/gh_theme.py section \
  --index 02 --kicker "WHAT IT IS" --title "这是什么" \
  --out assets/readme/readme-section-02.svg
```

画幅可用 `--width` / `--height` 或 `--ratio 2:1|16:9|4:3|1:1` 覆盖。只有图标包类仓库才用 `--layout panels` / `--layout device`，没有真图标时加 `--demo` 生成中性占位图；`--image` 没有真截图时也可加 `--demo` 生成一张示意图。

**交给 Agent**

把仓库放进 Skill 目录（如 `~/.claude/skills/dot-github-theme/`），然后说：

```text
[$dot-github-theme] 给我的仓库做一套 README 视觉：
封面用靛蓝色调，放我提供的截图 ./docs/main.png（macOS 窗口框），
五节标题条配「是什么 / 为什么 / 流程 / 能力 / 上手」。
```

<details>
<summary><strong>仓库里有什么</strong></summary>

- `SKILL.md`：完整工作流、视觉规则与页面骨架
- `references/design-spec.md`：每个数值的来历、常见错误对照
- `presets/`：三套主题（teal / amber / blue）
- `scripts/gh_theme.py`：生成器（`hero` / `section` / `check`）
- `tests/`：52 项用例

</details>

## 已知限制

- 封面是位图，字体必须在生成机器上存在；换机器要重新生成才能改字。
- 自动降字号在 40px 停止，特别长的标题仍需自己缩短，或用 `--title-size` 指定。
- 标题条 SVG 用系统字体栈而非内嵌字体，不同平台字形会略有差异，但排版位置一致。
- `image` 只嵌 1 张图，要两张用 `cards`；原图不改内容，只做等比缩放 + 20px 圆角。
- `panels` 默认 3 列，超过 9 个会折行；`device` 适合 12–16 个。二者仅用于图标包类仓库，非图标仓库严禁凑九宫格，也严禁裁剪角色头像填充。
- 只做了浅色纸感基调。深色主题改 `paper` / `ink` / `grid` 三个值即可，但阴影和面板底色也要跟着调。
- 没有做多语言：标签、标题都由你传，脚本不翻译。

## 相关项目

- [`dot-icon`](https://github.com/aflypigpig/dot-icon)：成套图标生成与导出（`panels` / `device` 版式的典型用户）。
- [`dot-iconpack-apk`](https://github.com/aflypigpig/dot-iconpack-apk)：把图标打包成可安装的 Android 图标包。

## License

MIT
