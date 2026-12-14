<p align="center">
  <img src="./assets/readme/readme-hero.png" width="100%" alt="dot-github-theme：一张封面，五条分节标题。">
</p>

<p align="center">
  <img src="./assets/readme/readme-section-02.svg" width="100%" alt="02 dot-github-theme 是什么">
</p>

给 GitHub 仓库做一套统一的 README 视觉。不是加个 banner 就完事，而是让整篇 README 有骨架：封面说清它是什么，每一节用同一块标题条切开，读者滑动时始终知道自己在哪。

它是给 AI Agent 用的 Skill，也可以直接当命令行工具用 —— 一条命令出一张 1200px 封面，另一条出任意数量的矢量标题条。

如果你只是想要一张好看的封面，随便找个在线工具更快。它适合的是：一个仓库要长期维护、README 会长到五六节、还想让几个仓库看起来像同一套设计。

<p align="center">
  <img src="./assets/readme/readme-section-03.svg" width="100%" alt="03 三个固定元素">
</p>

**纸感网格底。** 暖白 `#f4f2ec` 加 34px 的极淡网格线。比纯白柔和，也不会像深色 banner 那样把中文压得喘不过气。

**五层文字组。** 英文小标签（全大写、加字距）→ 一条 54×6 的橙色短线 → 大标题 → 一两行中文副标题 → 一行等宽说明。封面在 3 秒内说完「名字 / 定位 / 卖点」。

**倾斜图标面板。** 白色圆角面板里排 3×3 图标，左右各一块、反向倾斜 8°，带柔和阴影。换成手机框（`--layout device`）就能展示 App 里的实际效果。

颜色只出现在五个位置：底色、墨色、网格线、主强调色、辅强调色。换一套色板，整页气质就变了。

<p align="center">
  <img src="./assets/readme/readme-section-04.svg" width="100%" alt="04 封面与标题条">
</p>

| 产物 | 格式 | 体积 | 用途 |
| --- | --- | --- | --- |
| 封面 | PNG 1200 宽 | 150~200KB | README 顶部铺满 |
| 分节标题条 | SVG 1200×138 | ~1.4KB | 每节开头，矢量不失真 |

五条标题条加起来不到 8KB，换成 PNG 会是几百 KB —— 这是这套方案最省的地方。

标题会自动处理两件容易翻车的事：按可用宽度逐 2px 降字号，不会撞上右上角的色板；纯英文用 display 字体、含中文时切到 CJK 字体，不会画出方框。

<p align="center">
  <img src="./assets/readme/readme-section-05.svg" width="100%" alt="05 换一套色板">
</p>

一套主题就是一个 JSON：

```jsonc
{
  "name": "paper-teal",
  "colors": {
    "paper": "#f4f2ec",     // 底色
    "ink": "#263232",       // 正文与大标题
    "ink_soft": "#464e4e",  // 副标题
    "grid": "#e9e6df",      // 网格线
    "accent": "#176b70",    // 主强调色
    "rule": "#f0a45d",      // 短线与辅色
    "extra": "#7568d8"      // 第二辅色
  },
  "canvas": { "width": 1200, "height": 1200, "grid_step": 34 },
  "type": { "display_size": 96, "body_size": 34, "line_gap": 56 },
  "layout": { "margin": 84, "panel_cell": 150, "tilt": 8 }
}
```

仓库自带两套：青绿的 `paper-teal` 偏工具类，赭橙的 `paper-amber` 偏内容类。做同一系列的两个仓库时，底色、网格、字形保持一致，只换 `accent` —— 并排看是一家人，分开看各有身份。

字体按平台自动找：macOS 用 Avenir Next + PingFang，Linux 用 DejaVu + Noto CJK，Windows 用 Segoe UI + 微软雅黑。找不到会明确报错，并告诉你怎么用环境变量指定。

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

**出封面**

```bash
python3 scripts/gh_theme.py hero \
  --theme presets/paper-teal.json \
  --kicker "DOT · ICON SYSTEM" \
  --title "your-repo" \
  --subtitle "一句话说清这是什么。" \
  --subtitle "第二行补充场景或卖点。" \
  --tag "ONE SHEET · ONE STYLE" \
  --tile-dir ./icons \
  --out assets/readme/readme-hero.png
```

**出分节标题条**

```bash
python3 scripts/gh_theme.py section \
  --index 02 --kicker "WHAT IT IS" --title "这是什么" \
  --out assets/readme/readme-section-02.svg
```

手上还没有图标素材时，给 `hero` 加 `--demo`：脚本会用几何图元生成一组中性占位图，先确认版式再换真素材。

**交给 Agent**

把仓库放进 Skill 目录（如 `~/.claude/skills/dot-github-theme/`），然后说：

```text
[$dot-github-theme] 给我的仓库做一套 README 视觉：
封面用青绿色调，五节标题条配「是什么 / 为什么 / 流程 / 能力 / 上手」。
图标在 ./icons。
```

<details>
<summary><strong>仓库里有什么</strong></summary>

- `SKILL.md`：完整工作流、视觉规则与页面骨架
- `references/design-spec.md`：每个数值的来历、常见错误对照
- `presets/`：两套主题
- `scripts/gh_theme.py`：生成器（`hero` / `section` / `check`）
- `tests/`：25 项用例

</details>

## 已知限制

- 封面是位图，字体必须在生成机器上存在；换机器要重新生成才能改字。
- 自动降字号在 40px 停止，特别长的标题仍需自己缩短，或用 `--title-size` 指定。
- 标题条 SVG 用系统字体栈而非内嵌字体，不同平台字形会略有差异，但排版位置一致。
- 图标面板默认 3 列，超过 9 个会折行；12–16 个更适合 `--layout device`。
- 只做了浅色纸感基调。深色主题改 `paper` / `ink` / `grid` 三个值即可，但阴影和面板底色也要跟着调。
- 没有做多语言：标签、标题都由你传，脚本不翻译。

## 相关项目

- [`dot-icon`](https://github.com/aflypigpig/dot-icon)：成套图标生成与导出，本仓库的封面配图就出自它。
- [`dot-iconpack-apk`](https://github.com/aflypigpig/dot-iconpack-apk)：把图标打包成可安装的 Android 图标包。

## License

MIT
