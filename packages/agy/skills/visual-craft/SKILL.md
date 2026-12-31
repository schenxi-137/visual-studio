---
name: visual-craft
description: >-
  Publication-grade diagramming, architecture figures, course-design visuals,
  CAD engineering cross-sections, hand-drawn whiteboard sketches, and academic
  data charts (v3.3). Provides 9 restrained 75/18/7 HTML archetype templates
  (including LaTeX/TikZ minimal, offline hand-drawn sketch, and GB/T CAD
  section blueprint), --bare pure paper mode, instant --theme re-skinning,
  42 inline SVG icons, CAD drafting kit, DOM auto-anchor SVG connectors,
  cross-platform single/batch Playwright 3x PNG + exact 1-page PDF rendering
  with 8-point DOM & anti-AI-fluff QA, 8 publication Matplotlib chart recipes
  with Origin paper_strict/minor-ticks & B&W print-safe modes, hybrid AI-base
  + SVG callout pipelines, JSON-to-.drawio XML generation, and doctor checks.
---

# Visual Craft v3.3: 顶刊级作图与去 AI 味学术可视化总控手册（Antigravity 版）

彻底解决 AI 作图的三大顽疾：
1. **默认土气**：裸 Mermaid 生硬、默认 Matplotlib 配色杂乱、中文截断、箭头穿字、PDF 多出空白第 2 页。
2. **彩虹方框**：同级节点轮换 5~6 种高饱和彩虹色、等宽矩形纯堆字、整份报告连续 5 张图长得一模一样。
3. **AI 痕迹重**：论文插图自带 PPT 大标题外壳、节点堆满“赋能/底座/毫秒级自愈”八股营销词、机械/硬件图缺少真实 CAD 制图语法。

> 所有脚本与资源位于本技能根目录 `SKILL_DIR`（默认 `~/.gemini/config/plugins/visual-studio/skills/visual-craft`）。首次在新机器上运行可先执行 `python "<SKILL_DIR>/scripts/doctor.py"` 校验依赖。

---

## 1. 引擎路由、纯内核（`--bare`）判定与版幅尺寸

### 1.1 按图选引擎

| 图表类型 | 首选引擎与资产 | 导出产物 | 适用场景 |
| :--- | :--- | :--- | :--- |
| 系统架构 / 流程总览 / 技术路线 / 前后对比 / 协议时序 / 生态 / 科研框图 | `templates/01_*.html`–`07_*.html` + `references/svg_icons.md` + `scripts/svg_connectors.js` → `scripts/render_visual.py` | 3x PNG + 精确单页 PDF（+ 可选 `.svg`） | 课设报告、SCI/IEEE 论文、答辩 PPT |
| 技术博客 / 开源 README / 组会白板草图 | `templates/08_hand_drawn_whiteboard.html` + `scripts/rough_sketch.js`（或任意模板加 `--theme hand-drawn-sketch`） | 3x PNG + 单页 PDF | 零 AI 味工程师手绘草图、README 展示 |
| 机械壳体 / 硬件剖面 / 平面尺寸 / 工程图纸 | `templates/09_cad_engineering_blueprint.html` + `scripts/cad_drafting.js` + `references/cad_components.md` | 3x PNG + 单页 PDF | 工科毕设、专利附图、硬件结构剖面 |
| 物理空间 / 冷库机房 + 精准中文标注 | **混合管线**：`image-generator` 生成**无文字** 3D 等轴测底图 → 嵌入 `templates/03_spatial_callout_overlay.html` → `render_visual.py --bundle-images` | 3x PNG + 单页 PDF | 物联网部署、嵌入式原型、工程插画 |
| 消融对比 / 收敛曲线 / 分组柱图 / 混淆矩阵 / 雷达 / 帕累托 / 分布 / 时序遥测 | `scripts/plot_theme.py` + `scripts/chart_recipes.py`（8 大顶刊配方，支持 `paper_strict=True`） | 300 DPI PNG + SVG + 无痕 PDF | 论文实验、Origin/MATLAB 科研绘图 |
| 需要用户手动拖拽微调的框图 / ER / UML / 泳道 | `scripts/build_drawio.py`（支持 `latex-tikz-minimal` 与原生 `sketch=1` 手绘主题） | `.drawio` | 毕业设计、团队协作、二次编辑 |
| 交互式演示 / 参数滑块模拟 | `generative_ui` 技能 | 交互 HTML | 课堂演示、方案评审 |
| 纯 Markdown 文本环境强制要求源码 | 克制单主色定制 `%%{init}%%` Mermaid（仅明确要求时用） | Markdown | Git 文本草图 |

### 1.2 纯内核模式（`--bare` / `paper_strict=True`）三层自动路由

**核心分界线**：看图片外部有没有容器帮它写图题（`图 3-1` / `\caption{}`）。
1. **显式意图词（最高优先级）**：
   - 出现 `论文`、`SCI`、`IEEE`、`LaTeX`、`毕设正文`、`插入 Word`、`专利附图`、`去掉标题`、`只要主体` → **强制开启 `--bare`**（数据图开 `paper_strict=True`）。
   - 出现 `PPT`、`答辩`、`汇报`、`海报`、`README`、`发朋友圈`、`一图看懂`、`带大标题` → **强制关闭 `--bare`**。
2. **预设与主题联动默认值**：
   - 路由到 `latex-tikz-minimal` 或尺寸为 `ieee-single` / `ieee-double` / `word-half` → **默认开启 `--bare`**。
   - 路由到 `soft-bento` / `editorial-swiss` / `hand-drawn-sketch` / `tech-slate-dark` 或 `ppt-16x9` / `poster` → **默认关闭 `--bare`**。
3. **3 秒无损反悔**：所有模板壳子均已绑定自动识别类与 `data-bare-hide`，无需重画，加减 `--bare` 即可 2 秒重渲染。

### 1.3 Word / LaTeX / PPT 目标版幅与黑白打印安全

| 交付场景 | `render_visual.py --preset` | `plot_theme.py` `preset` (英寸) | 建议 `#canvas` 宽 / 最小字号 |
| :--- | :--- | :--- | :--- |
| Word A4 通栏插图（课设/论文） | `word-full` (1200×800 @3x) | `word_full` `(6.4, 3.95)` | `1080–1160px` / `>=11px` |
| Word 半栏 / 双图并排 | `word-half` (640×520 @3x) | `word_half` `(3.2, 2.5)` | `640–760px` / `>=12px` |
| IEEE / LaTeX 双栏通栏 (`figure*`) | `ieee-double` (1080×640 @3.5x) | `ieee_double` `(7.16, 3.45)` | `1120–1240px` / `>=10.5px` |
| IEEE / LaTeX 单栏 (`figure`) | `ieee-single` (525×420 @4x) | `ieee_single` `(3.5, 2.55)` | `580–680px` / `>=11.5px` |
| 答辩 / 汇报 PPT（16:9） | `ppt-16x9` (1600×900 @2.5x) | `ppt_wide` `(10.2, 5.4)` | `1200–1280px` / `>=12px` |
| 复杂展板 / 方形图 / 双子图 | `poster` (1920×1280 @3x) / `auto` | `square` `(5.4, 5.4)` / `dual_wide` `(11.2, 4.5)` | `1440–1600px` / `>=11px` |

- **黑白打印安全**：架构图采用粗实框+实心徽章（核心）vs 细灰框（常规）vs 虚线框（旧方案/异常）双重编码；数据图直接传 `bw_safe=True`。

---

## 2. 九大反单调构图模板（`templates/`）

优先复制最契合的模板改写，**同一份报告相邻章节必须交替选用不同原型**：

| # | 模板文件 | 默认风格 | 最佳适用场景 | 核心视觉结构 |
| :---: | :--- | :--- | :--- | :--- |
| 01 | [templates/01_overview_hero_cutaway.html](./templates/01_overview_hero_cutaway.html) | `academic-blueprint` | 端边云全流程、聚焦 1~2 核心模块的总体图 | 顶部全景微轨 + 居中 2~3x 放大显微解剖 + 底部总线 |
| 02 | [templates/02_layered_side_pillars.html](./templates/02_layered_side_pillars.html) | `soft-bento` | 微服务/IoT 平台/操作系统/AI 分层架构 | 中部 4 层解耦堆栈 + 左右纵深安全/可观测柱 |
| 03 | [templates/03_spatial_callout_overlay.html](./templates/03_spatial_callout_overlay.html) | `academic-blueprint` | 物理空间部署、传感器布点、AI 3D 混合图 | 中央等轴测剖面 / `<img class="ai-base-img">` 槽位 + DOM 自动引线卡 |
| 04 | [templates/04_split_before_after.html](./templates/04_split_before_after.html) | `editorial-swiss` | 传统痛点 vs 本文优化、方案升级对照 | 左侧灰调痛点 → 右侧主色闭环 + 3-KPI 收益带 |
| 05 | [templates/05_protocol_frame_sequence.html](./templates/05_protocol_frame_sequence.html) | `academic-blueprint` | 通信协议帧、握手时序、状态机与占空比 | 字节位域分段展开 + 三端时序交互 + 状态机微波形 |
| 06 | [templates/06_hub_spoke_ecosystem.html](./templates/06_hub_spoke_ecosystem.html) | `warm-paper` | 核心中枢赋能多场景、多源异构数据汇聚 | 中央决策中枢 + 外围六场景节点 + 双向流向标签 |
| 07 | [templates/07_latex_tikz_block_diagram.html](./templates/07_latex_tikz_block_diagram.html) | `latex-tikz-minimal` | 严肃 SCI/IEEE 论文、控制闭环/算法框图 | 纯白无阴影、1px 细黑线、Times+宋体斜体公式、TikZ 燕尾箭头 |
| 08 | [templates/08_hand_drawn_whiteboard.html](./templates/08_hand_drawn_whiteboard.html) | `hand-drawn-sketch` | 技术博客、开源 README、组会讨论白板草图 | 离线 Rough-SVG 双笔手绘描边 + 铅笔斜线底纹 + 虚线分区 |
| 09 | [templates/09_cad_engineering_blueprint.html](./templates/09_cad_engineering_blueprint.html) | `latex-tikz-minimal` | 硬件壳体剖面、机械装配、工科平面尺寸图 | 主视图 + A–A 全剖视图（45°/-45° 剖面线、公差尺寸、中心线、比例尺） |

> **布局硬约束**：所有 HTML 画布采用块级 `#canvas`（**严禁 `body { display: inline-block }`**），所有可见字号 `>= 10px`。

---

## 3. 克制 75 / 18 / 7 配色、七套预设与去 AI 八股文案纪律

> **最高红线**：严禁给同级节点贴 4~6 种高饱和彩虹色（`rainbow_hue_warning: true` 必改）。

七套预设（`<html data-theme="...">` 或 `render_visual.py --theme` 一键无损换肤，详见 [references/design_tokens.md](./references/design_tokens.md)）：
1. **`academic-blueprint`**：纯白工程蓝图 · 冰川深蓝 `#0F4C81` + 朱砂红 `#DC2626`
2. **`editorial-swiss`**：瑞士杂志风 · 深海蓝 `#1D4ED8` + 珊瑚红 `#E11D48`
3. **`soft-bento`**：克制柔光 Bento · 石墨靛 `#3730A3` + 琥珀 `#D97706`
4. **`warm-paper`**：暖纸博物风 · 鼠尾草绿 `#2F6F5E` + 陶土红 `#C2410C`
5. **`tech-slate-dark`**：深色展板风 · 冰青 `#38BDF8` + 琥珀 `#FBBF24`
6. **`latex-tikz-minimal`**：硬核科研极简风 · 纯白无阴影 · 1px 细黑框 · Times+宋体 · TikZ 燕尾箭头
7. **`hand-drawn-sketch`**：真人手绘白板风 · 离线 `rough_sketch.js` 双笔微抖描边 + 铅笔斜线底纹（零外部依赖）

### 学术简洁度与反 AI 八股文案纪律（方向 2）
- **节点标题严控 2–8 字核心术语**或数学公式/协议字段（例如：`PID 控制器`、`数据校验`、`MySQL 存储`），严禁“词藻通胀”（如 `自适应高可用多模态智能决策引擎（毫秒级自愈）`）。
- **禁用 AI 营销八股词**：`全景赋能`、`数字底座`、`智慧底座`、`生态底座`、`全栈闭环`、`毫秒级自愈`、`降本增效`、`数智化`、`Zero-Trust`、`Cloud-Native`、`AI-Powered`、`Next-Gen`、`Synergy`。
- **论文模式禁小胶囊**：在 `--bare` 或 `latex-tikz-minimal` 下，严禁在节点内部堆砌装饰性技术栈标签胶囊（`.badge`/`.pill`/`.tag`）。

---

## 4. 图形资产、离线手绘、CAD 制图与混合管线

- **42 枚统一线性内联 SVG 图标**：见 [references/svg_icons.md](./references/svg_icons.md)（禁止廉价系统 Emoji）。
- **自动锚点连线引擎**：[scripts/svg_connectors.js](./scripts/svg_connectors.js)（`VisualConnectors.drawLinks` / `drawFunnel` / `drawBus` / `clear`）。
- **离线手绘白板引擎**：[scripts/rough_sketch.js](./scripts/rough_sketch.js)（`VisualSketch.applyToCanvas` / `rect` / `line` / `ellipse` / `hachureRect`）。
- **GB/T & ISO CAD 制图组件库**：[references/cad_components.md](./references/cad_components.md) + [scripts/cad_drafting.js](./scripts/cad_drafting.js)（6 种剖面填充、`drawDimension` 公差尺寸、`drawCenterline`、`drawSectionLine`、`drawLeader`、`drawScaleBar`、`drawNorthArrow`）。
- **混合管线（AI 无字 3D 底图 + 矢量中文标注）**：调用 `image-generator` 生成严格无文字（`strictly NO TEXT, NO LETTERS, NO NUMBERS, NO LABELS`）的等轴测 3D 底图 → 填入 `templates/03_spatial_callout_overlay.html` 的 `<img class="ai-base-img">` → 渲染时加 `--bundle-images --pdf`。

---

## 5. 工具脚本精确调用参考

### 5.1 HTML/SVG 渲染与 8 项 QA（`scripts/render_visual.py`）
```bash
# 单图渲染（带完整标题壳子，适合 PPT/README）
python "<SKILL_DIR>/scripts/render_visual.py" \
  --input "./arch.html" --output "./arch.png" --preset word-full --pdf --bundle-images

# 纯论文内核模式（--bare 脱壳 + latex-tikz-minimal 换肤，直接插入 Word/LaTeX）
python "<SKILL_DIR>/scripts/render_visual.py" \
  --input "./arch.html" --output "./arch_paper.png" --preset ieee-double --theme latex-tikz-minimal --bare --pdf

# 一键转真人手绘白板风（离线 Rough-SVG，适合技术博客/README）
python "<SKILL_DIR>/scripts/render_visual.py" \
  --input "./arch.html" --output "./arch_sketch.png" --preset word-full --theme hand-drawn-sketch --pdf

# 批量渲染（单浏览器实例极速出全章配图）
python "<SKILL_DIR>/scripts/render_visual.py" \
  --batch "./figs/*.html" --out-dir "./out" --preset ieee-double --bare --pdf
```
- **8 项 `QA_REPORT` 指标**：`overflow_count`、`outside_canvas_count`、`overlap_count`、`tiny_font_count`、`rainbow_hue_warning`、`broken_image_count`、`ai_cliche_count`、`verbosity_warning`（含 `avg_node_chars` / `paper_tag_pill_warning`），以及 `pdf_pages == 1`。

### 5.2 顶刊学术绘图与 Origin `paper_strict` 模式（`plot_theme.py` & `chart_recipes.py`）
```python
import sys
sys.path.insert(0, "<SKILL_DIR>/scripts")
import plot_theme as vt
import chart_recipes as cr

# 严肃论文模式：四边黑框 + 向内主/次刻度线 + 紧凑方框图例 + 自动隐藏图内大标题
vt.apply_theme("tikz", bw_safe=False, paper_strict=True)
fig, ax = cr.convergence_band(
    x=epochs,
    series_dict={"Baseline": base_runs, "Ours": ours_runs},
    xlabel="Epoch",
    ylabel=r"$\mathrm{RMSE}\ (^\circ\mathrm{C})$",
    direct_labels=False,
    preset="ieee_single",
)
vt.add_panel_label(ax, "(a)", loc="top-left", inside=True)
vt.save_fig(fig, "./conv_paper.png", also_svg=True, also_pdf=True)
```
8 大配方：`ablation_bar`、`convergence_band`、`grouped_bar`、`confusion_heatmap`、`radar_profile`、`pareto_scatter`、`distribution_compare`、`telemetry_dual`。

### 5.3 可编辑 Draw.io 生成器（`scripts/build_drawio.py`）
```bash
# 科研极简风或原生手绘风（sketch=1）
python "<SKILL_DIR>/scripts/build_drawio.py" --input "./spec.json" --output "./arch_sketch.drawio" --theme hand-drawn-sketch
```

---

## 6. 强制视觉验收闭环（出图后必检）

1. **8 项自动体检归零**：`overflow/outside/overlap/tiny_font/broken_image/ai_cliche == 0`、`rainbow_hue_warning == false`、`verbosity_warning == false`、`pdf_pages == 1`。
2. **肉眼审片**：用 `read_file` 查看关键成品 PNG（长会话或批量 ≥3 张委托只读子代理），核对 75/18/7 配色、构图层次、中文无截断、箭头精准与黑白打印可读性，有瑕必原地返修。
