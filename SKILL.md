---
name: dot-github-theme
description: "为 GitHub 仓库做纸感网格风格的 README 视觉：一张 1200px 封面图 + 每节一条矢量标题条，用统一色板、标题层级和倾斜图标宫格组织长文。适合给开源项目、内部工具、作品集仓库写有质感的 README 封面与分节。"
---

# dot-github-theme

给 GitHub 仓库做一套统一的 README 视觉。核心不是"加个 banner"，而是让整篇 README 有骨架：封面上写清它是什么，每一节用同一块标题条切开，读者滑动时始终知道自己在哪。

## 这套视觉长什么样

三个固定元素，全部由参数控制：

1. **纸感网格底**：暖白 `#f4f2ec` + 34px 极淡网格线，像方格纸。比纯白柔和，也比深色 banner 更适合放中文长文。
2. **文字组**：英文小标签（全大写、加字距）→ 一条 54×6 的橙色短线 → 大标题 → 一到两行中文副标题 → 一行等宽说明。这五层让封面在 3 秒内说完"名字 / 定位 / 卖点"。
3. **倾斜面板**：白色圆角面板里排 3×3 图标宫格，左右各一块、朝相反方向倾斜 8°，带柔和阴影。也可以是手机框（`layout: device`），用来展示 App 内效果。

颜色只有五个位置在用：底色、正文墨色、网格线、主强调色、辅强调色。换一套色板就换了一套气质。

## 两种产物

| 产物 | 格式 | 用途 |
|---|---|---|
| 封面 hero | PNG，1200 宽 | README 顶部，`width="100%"` 铺满 |
| 分节标题条 | SVG，1200×138 | 每节开头，矢量所以任意宽度都清晰，通常只有 1.4KB |

用 SVG 而不是 PNG 做标题条，是这套方案最省体积的地方：五节加起来不到 8KB，而五张 PNG 会是几百 KB。

## 快速开始

```bash
python3 -m pip install Pillow

# 检查主题和字体是否可用
python3 scripts/gh_theme.py check --theme presets/paper-teal.json

# 封面图：用 --tile-dir 指向你的图标目录
python3 scripts/gh_theme.py hero \
  --theme presets/paper-teal.json \
  --kicker "DOT · ICON SYSTEM" \
  --title "your-repo" \
  --subtitle "一句话说清这是什么。" \
  --subtitle "第二行补充场景或卖点。" \
  --tag "ONE SHEET · ONE STYLE" \
  --tile-dir ./icons \
  --out assets/readme/readme-hero.png

# 分节标题条
python3 scripts/gh_theme.py section \
  --index 02 --kicker "WHAT IT IS" --title "这是什么" \
  --out assets/readme/readme-section-02.svg
```

没有图标素材时加 `--demo`，脚本会用几何图元生成一组中性占位图，先看版式再换真素材。

## 主题

主题是一个 JSON，放在 `presets/`：

```jsonc
{
  "name": "paper-teal",
  "colors": {
    "paper": "#f4f2ec",     // 底色
    "ink": "#263232",       // 正文与大标题
    "ink_soft": "#464e4e",  // 副标题
    "grid": "#e9e6df",      // 网格线（必须不透明，Alpha 会被丢掉）
    "accent": "#176b70",    // 主强调色：小标签、色板、标题条
    "rule": "#f0a45d",      // 短线与辅色
    "extra": "#7568d8"      // 第二辅色
  },
  "canvas": { "width": 1200, "height": 1200, "grid_step": 34 },
  "type": { "display_size": 96, "body_size": 34, "line_gap": 56 },
  "layout": { "margin": 84, "panel_cell": 150, "tilt": 8 }
}
```

仓库自带两套：青绿色调的 `paper-teal` 适合工具类项目，赭橙的 `paper-amber` 适合内容/媒体类项目。做同一系列的两个仓库时，底色、网格、字形保持一致，只换 `accent`，看起来就是一家人。

## 字体

脚本按平台自动找：macOS 用 Avenir Next + PingFang，Linux 用 DejaVu/Liberation + Noto CJK，Windows 用 Segoe UI + 微软雅黑。找不到时会明确报错并提示用环境变量指定：

```bash
export DOT_GH_THEME_FONT_DISPLAY="/path/to/Display-Bold.otf"
export DOT_GH_THEME_FONT_BODY="/path/to/SourceHanSansSC-Regular.otf"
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
- 图标面板默认 3 列，超过 9 个会折行；`layout: device` 适合展示 12–16 个。
- 只做了浅色纸感这一种基调；深色主题需要改 `paper`/`ink`/`grid` 三个值，但阴影和面板底色也要一起调。

## 仓库结构

```
presets/        主题 JSON
scripts/gh_theme.py   生成器（hero / section / check）
references/     设计规范与排版细则
examples/       可直接运行的示例
tests/          自动化测试
```

## License

MIT
