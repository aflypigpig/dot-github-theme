# 简约插画美学契约与通用 AI 生图 Prompt 模板

这套视觉允许用户通过 `--image` / `--layout cards` 接入自己的一张插画（截图、架构图、手绘概念图都可以）。为了让不同来源的插画放进同一张纸面时不违和，约定下面 **5 条美学契约**。它们约束的是「画什么、怎么画」，不绑定任何特定 IP 或角色。

> 核心定位：通用、离线、纸感简约插画风格的 GitHub README 视觉规范。用户自有 IP、吉祥物或品牌角色只作为**外部插画**通过 `--image` 接入，本规范不内置、不写死任何具体角色。

## 五条美学契约

### 1. 一图一隐喻（One Metaphor Per Visual）

一张封面插画只讲一件事、一个核心隐喻。不要在一张图里塞满功能清单、流程图和多角色大合照。

- 好：一个「纸飞机落在收件箱」的隐喻，表达轻量投递。
- 不好：同时画代码、云朵、数据库、手机、三个角色和十行文字。

### 2. 线稿优先（Line Art First）

优先炭黑单线手绘或扁平极简线稿；线条粗细均匀、端点圆润、少量排线即可。拒绝 3D 塑料渲染、厚涂光影、写实材质、发光特效和高饱和渐变。

- 线色使用主题 `ink`（默认 `#1f2429`），不要纯黑 `#000000`。
- 允许极少量平涂色块，但色块必须来自主题色板。
- 如果用户提供的是真实软件截图，不受此条限制——截图保持原样，不重绘、不改内容。

### 3. 90/10 配色律

画面约 **90%** 是纸底与炭黑线稿，**≤10%** 使用当前主题的 `accent` 或 `rule` 高亮色点睛。强调色只出现在视觉焦点（一个道具、一处箭头、一个状态点），不要满屏铺色。

- 纸底：当前主题 `paper`（如 `#f4f2ec` / `#f7f4ed` / `#f0f4f8`）。
- 线稿：当前主题 `ink`。
- 点睛：当前主题 `accent` 或 `rule`，二者选其一为主，不混用过多色相。
- 背景不需要渐变或纹理填充；纸感网格由生成器统一铺在 Hero 画布上。

### 4. 透明底 + 留白呼吸

插画优先使用**透明背景** PNG（RGBA），不带杂乱背景框、投影或贴纸白边，让它自然落在纸面上。四周留出至少 8% 的呼吸边距，主体不要顶到画布边缘。

- 如果生图工具只能输出白底，导出后去掉白底再使用；或使用与主题 `paper` 完全一致的底色。
- 不要把整张插画包进深色矩形、圆角相框或复杂场景背景——卡片圆角与阴影由 `--image` 统一处理。

### 5. 角色 / 插画出场节制

- 整篇 README 最多 **2 处**出现角色或大型插画（通常 Hero 一处，Footer / 限制区可选一处）。
- 分节标题条 SVG **严禁**放位图或角色，只保留文字、短线与可选色点。
- 不要为了凑版式把角色或头像裁成 9 / 18 个方格重复填充；只有真正的图标包类仓库才使用 `panels` / `device`。
- 若使用用户自有 IP，保持其官方标准造型与原色，不要为了适配色板而改角色主色或反色。

## 通用 AI 生图 Prompt 模板

把下面骨架里的占位符替换成当前项目的信息，即可生成画风统一的简约概念插画。建议同时保留负面禁词。

### 中文 Prompt 骨架

```text
为一篇 GitHub 开源项目 README 绘制一张简约概念插画。
项目核心隐喻：{project_metaphor}
画面只表达这一个隐喻，主体居中，四周留白。
风格：极简扁平线稿 / 手绘单线插画，均匀炭黑线条（{ink_hex}），少量排线，无 3D、无写实材质、无高饱和渐变。
配色：90% 纸底（{paper_hex}）与炭黑线稿，最多 10% 使用 {accent_hex} 作点睛色，强调色只落在视觉焦点。
背景：纯透明背景，不要背景框、不要地面阴影、不要贴纸白边。
构图：单主体、留白充足、边缘留出 8% 呼吸空间；不要文字、不要水印、不要 UI 截图边框。
输出：透明底 PNG，适合嵌入 1200px 宽的纸感封面下半区。
```

### English Prompt Skeleton

```text
Create a minimal conceptual illustration for an open-source GitHub README hero.
Core project metaphor: {project_metaphor}
Express only this single metaphor, centered, with generous negative space.
Style: flat minimal line art / hand-drawn single-weight ink lines ({ink_hex}), subtle hatching, no 3D render, no photorealistic materials, no saturated gradients.
Palette: 90% paper background ({paper_hex}) and charcoal line art; at most 10% {accent_hex} as a single focal accent.
Background: transparent background only; no frame, no drop shadow, no sticker outline.
Composition: one clear subject, 8% breathing margin on all sides; no text, no watermark, no UI chrome.
Output: transparent PNG suitable for the lower showcase area of a 1200px paper-grid hero.
```

### 负面禁词（Negative Prompt）

```text
3D render, plastic glossy surface, photorealistic, heavy shadows, neon, high saturation gradient,
busy background, background frame, sticker outline, text, letters, watermark, logo, signature,
multiple unrelated subjects, cluttered composition, cropped edges, oversaturated colors,
more than one accent color, UI screenshot border
```

中文补充：`3D 塑料渲染、厚涂写实、强阴影、霓虹发光、高饱和渐变、杂乱背景、背景框、贴纸白边、文字、水印、多个无关主体、主体被裁切、过多强调色、复杂场景。`

## 与生成器配合

1. 按模板生成插画，检查是否满足五条契约（尤其透明底与 ≤10% 强调色）。
2. 保存为 PNG（建议宽度 ≥ 1200px，主体清晰）。
3. 单张图：

   ```bash
   python3 scripts/gh_theme.py hero \
     --theme presets/sketch-dot.json \
     --kicker "OPEN SOURCE · TOOL" \
     --title "your-repo" \
     --subtitle "一句话说清这是什么。" \
     --image ./art/concept.png --dual \
     --out assets/readme/readme-hero.png
   ```

4. 两张图用 `--layout cards --image a.png --image b.png`；桌面软件真实截图加 `--frame window`。
5. 生图失败或没有插画时，退回 `--layout terminal`（CLI / Skill）或 `--layout text-only`（纯文字紧凑封面），不要用 `panels` 硬凑。

## 交付前自查

- [ ] 这张图只讲一个隐喻，3 秒内能看懂吗？
- [ ] 是否以炭黑线稿为主，没有 3D / 写实 / 高饱和渐变？
- [ ] 强调色是否 ≤10% 且只落在视觉焦点？
- [ ] 是否为透明底、四周有呼吸留白、没有杂乱背景框？
- [ ] 整篇 README 是否最多出现 2 处角色 / 大插画？分节标题条里是否完全没有位图？
- [ ] 如果使用了用户自有 IP，是否保持其标准造型与原色，没有被裁成九宫格或强行改色？
