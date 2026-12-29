---
name: visual-craft
description: >-
  Publication-grade diagramming, architecture figures, course-design visuals,
  and academic data charts (v3.1). Provides 6 restrained 75/18/7 HTML archetype
  templates, a 42-icon inline SVG kit, DOM auto-anchor SVG connectors,
  cross-platform single/batch Playwright 3x PNG + exact 1-page PDF rendering
  with 6-point QA, 8 publication Matplotlib chart recipes with B&W print-safe
  mode & significance brackets, hybrid AI-base + SVG callout pipelines,
  JSON-to-.drawio XML generation, and environment doctor checks.
---

# Visual Craft v3.2: 顶刊级作图与学术可视化总控手册（Antigravity 版）

彻底解决 AI 作图的两大顽疾：
1. **默认土气**：裸 Mermaid 生硬、默认 Matplotlib 配色杂乱、中文截断、箭头穿字、PDF 多出空白第 2 页。
2. **彩虹方框**：同级节点轮换 5~6 种高饱和彩虹色、等宽矩形纯堆字、整份报告连续 5 张图长得一模一样。

> 所有脚本与资源位于本技能根目录 `SKILL_DIR`（默认 `~/.gemini/config/plugins/visual-studio/skills/visual-craft`）。首次在新机器上运行可先执行 `python "<SKILL_DIR>/scripts/doctor.py"` 校验依赖。

---

## 1. 引擎路由、版幅尺寸与黑白打印安全

### 1.1 按图选引擎

| 图表类型 | 首选引擎与资产 | 导出产物 | 适用场景 |
| :--- | :--- | :--- | :--- |
| 系统架构 / 流程总览 / 技术路线 / 前后对比 / 协议时序 / 生态图 | 复用 `templates/01_*.html`–`06_*.html` + `references/svg_icons.md` + `scripts/svg_connectors.js` → `scripts/render_visual.py` | 3x PNG + 精确单页 PDF（+ 可选 `.svg`） | 课设报告、论文主图、答辩 PPT |
| 物理空间 / 硬件设备 / 冷库机房 + 精准中文标注 | **混合管线**：`image-generator` 生成**无文字** 3D 等轴测底图 → 嵌入 `templates/03_spatial_callout_overlay.html` → `render_visual.py` | 3x PNG + 单页 PDF | 物联网部署、嵌入式原型、工程插画 |
| 消融对比 / 收敛曲线 / 分组柱图 / 混淆矩阵 / 雷达 / 帕累托 / 分布 / 时序遥测 | `scripts/plot_theme.py` + `scripts/chart_recipes.py`（8 大顶刊配方） | 300 DPI PNG + SVG + 可选无痕 PDF | 论文实验、性能评测、数据分析 |
| 需要用户手动拖拽微调的框图 / ER / UML / 泳道 | `scripts/build_drawio.py`（JSON → mxGraph XML） | 克制配色 `.drawio` | 毕业设计、团队协作、Word/Visio 二次编辑 |
| 交互式演示 / 参数滑块模拟 | `generative_ui` 技能 | 对话内嵌/侧栏交互 HTML | 课堂演示、方案评审 |
| 纯 Markdown 文本环境强制要求源码 | 克制单主色定制 `%%{init}%%` Mermaid（仅明确要求时用） | Markdown | Git README 草图 |

### 1.2 Word / LaTeX / PPT 目标版幅与黑白打印安全

| 交付场景 | `render_visual.py --preset` | `plot_theme.py` `preset` (英寸) | 建议 `#canvas` 宽 / 最小字号 |
| :--- | :--- | :--- | :--- |
| Word A4 通栏插图（课设/论文） | `word-full` (1200×800 @3x) | `word_full` `(6.4, 3.95)` | `1080–1160px` / `>=11px` |
| Word 半栏 / 双图并排 | `word-half` (640×520 @3x) | `word_half` `(3.2, 2.5)` | `640–760px` / `>=12px` |
| IEEE / LaTeX 双栏通栏 (`figure*`) | `ieee-double` (1080×640 @3.5x) | `ieee_double` `(7.16, 3.45)` | `1120–1240px` / `>=10.5px` |
| IEEE / LaTeX 单栏 (`figure`) | `ieee-single` (525×420 @4x) | `ieee_single` `(3.5, 2.55)` | `580–680px` / `>=11.5px` |
| 答辩 / 汇报 PPT（16:9） | `ppt-16x9` (1600×900 @2.5x) | `ppt_wide` `(10.2, 5.4)` | `1200–1280px` / `>=12px` |
| 复杂展板 / 方形图 / 双子图 | `poster` (1920×1280 @3x) / `auto` | `square` `(5.4, 5.4)` / `dual_wide` `(11.2, 4.5)` | `1440–1600px` / `>=11px` |

- **黑白打印安全**：架构图用**实线粗框+实心徽章（核心） vs 细灰框（常规） vs 虚线框+文字标（旧方案/异常）**双重编码；数据图直接传 `bw_safe=True`，自动启用高区分度灰阶/纹理（`HATCHES`、`LINESTYLES`、`MARKERS`）。详见 [references/design_tokens.md](./references/design_tokens.md)。

---

## 2. 六大反单调构图模板（`templates/`）

优先复制最契合的模板改写，**同一份报告相邻章节必须交替选用不同原型**：

| # | 模板文件 | 默认风格 | 最佳适用场景 | 核心视觉结构 |
| :---: | :--- | :--- | :--- | :--- |
| 01 | [templates/01_overview_hero_cutaway.html](./templates/01_overview_hero_cutaway.html) | `academic-blueprint` | 端边云全流程、聚焦 1~2 核心模块的总体图 | 顶部全景微轨 + 居中 2~3x 放大显微解剖（含微波形）+ 底部总线 |
| 02 | [templates/02_layered_side_pillars.html](./templates/02_layered_side_pillars.html) | `soft-bento` | 微服务/IoT 平台/操作系统/AI 分层架构 | 中部 4 层解耦堆栈 + 左侧纵深安全柱 + 右侧全链路可观测柱 |
| 03 | [templates/03_spatial_callout_overlay.html](./templates/03_spatial_callout_overlay.html) | `academic-blueprint` | 物理空间部署、传感器布点、硬件原型、AI 3D 混合图 | 中央等轴测剖面 / `<img class="ai-base-img">` 槽位 + DOM 自动编号引线卡 |
| 04 | [templates/04_split_before_after.html](./templates/04_split_before_after.html) | `editorial-swiss` | 传统痛点 vs 本文优化、方案升级对照 | 左侧低饱和灰调痛点（瓶颈标+超限曲线）→ 右侧主色闭环 + 3-KPI 收益带 |
| 05 | [templates/05_protocol_frame_sequence.html](./templates/05_protocol_frame_sequence.html) | `academic-blueprint` | 通信协议帧、握手时序、状态机与低功耗占空比 | 顶部按字节位域分段展开 + 三端时序交互 + 底部状态机跃迁微波形 |
| 06 | [templates/06_hub_spoke_ecosystem.html](./templates/06_hub_spoke_ecosystem.html) | `warm-paper` | 核心中枢赋能多场景、多源异构数据汇聚 | 中央高权重决策中枢 + 外围六大语义场景节点 + 双向流向胶囊标签 |
| 07 | [templates/07_latex_tikz_block_diagram.html](./templates/07_latex_tikz_block_diagram.html) | `latex-tikz-minimal` | 严肃 SCI/IEEE 论文、控制闭环/算法框图、导师偏爱朴素手画感 | 纯白无阴影、1px 细黑线、Times+宋体斜体公式、TikZ 燕尾正交箭头 |

> **布局硬约束**：所有 HTML 画布采用块级 `#canvas`（**严禁 `body { display: inline-block }`**，避免 Chromium PDF 产生空白页），所有可见字号 `>= 10px`。

---

## 3. 克制 75 / 18 / 7 配色纪律与 5 套预设

> **最高红线**：严禁给同级 4~6 个步骤各自贴上蓝、绿、青、紫、橙等彩虹色！`render_visual.py` 会在高饱和色相桶 `> 3` 时自动触发 `rainbow_hue_warning: true`。

六套预设（`<html data-theme="...">` 或 `render_visual.py --theme` 一键无损换肤，完整变量见 [references/design_tokens.md](./references/design_tokens.md)）：
1. **`academic-blueprint`**：纯白工程蓝图 · 冰川深蓝 `#0F4C81` + 朱砂红 `#DC2626`（课设报告/工程方案）
2. **`editorial-swiss`**：瑞士杂志风 · 深海蓝 `#1D4ED8` + 珊瑚红 `#E11D48`（答辩 PPT/汇报展示）
3. **`soft-bento`**：克制柔光 Bento · 石墨靛 `#3730A3` + 琥珀 `#D97706`（软件/AI 系统架构）
4. **`warm-paper`**：暖纸博物风 · 鼠尾草绿 `#2F6F5E` + 陶土红 `#C2410C`（生态/教学/社科叙事）
5. **`tech-slate-dark`**：深色展板风 · 冰青 `#38BDF8` + 琥珀 `#FBBF24`（仅深色 PPT/Banner）
6. **`latex-tikz-minimal`**：硬核科研极简风 · 纯白无阴影无点阵 · 1px 细黑框 · Times+宋体 · TikZ 燕尾箭头（严肃期刊/导师偏好朴素线稿/黑白印刷首选；配套数据图主题为 `plot_theme.apply_theme("tikz")`）

> **自动风格路由**：无需弹窗打断——用户提到“严谨论文风/期刊/TikZ/朴素线框/黑白印刷”时自动选用 `latex-tikz-minimal` + `tikz`；提到“答辩 PPT/展示/现代感”时选用 `editorial-swiss` / `soft-bento`；画完后可随时通过 `--theme <预设名>` 3 秒无损换肤。

---

## 4. 图形资产、自动连线与混合管线

- **42 枚统一线性内联 SVG 图标**：见 [references/svg_icons.md](./references/svg_icons.md)（禁止廉价系统 Emoji）。
- **自动锚点连线引擎**：[scripts/svg_connectors.js](./scripts/svg_connectors.js)（`VisualConnectors.drawLinks` / `drawFunnel` / `drawBus` / `clear`）。
- **混合管线（AI 无字 3D 底图 + 矢量中文标注）**：调用 `image-generator` 生成严格无文字（`strictly NO TEXT, NO LETTERS, NO NUMBERS, NO LABELS`）的等轴测 3D 底图 → 填入 `templates/03_spatial_callout_overlay.html` 的 `<img class="ai-base-img">` → 渲染时加 `--bundle-images --pdf`。

---

## 5. 工具脚本精确调用参考

### 5.1 HTML/SVG 渲染与 DOM QA（`scripts/render_visual.py`）
```bash
# 单图渲染（Word 通栏 3x PNG + 精确单页无痕矢量 PDF；可选 --theme 一键换肤如 latex-tikz-minimal）
python "<SKILL_DIR>/scripts/render_visual.py" \
  --input "./arch.html" --output "./arch.png" --preset word-full --pdf --bundle-images

# 一键换肤示例：同一份 HTML 源码 3 秒另存为硬核 TikZ 科研论文版
python "<SKILL_DIR>/scripts/render_visual.py" \
  --input "./arch.html" --output "./arch_tikz.png" --preset ieee-double --theme latex-tikz-minimal --pdf

# 批量渲染（单浏览器实例极速出全章配图）
python "<SKILL_DIR>/scripts/render_visual.py" \
  --batch "./figs/*.html" --out-dir "./out" --preset ieee-double --pdf --extract-svg
```
- **6 项 `QA_REPORT` 指标**：`overflow_count`、`outside_canvas_count`、`overlap_count`、`tiny_font_count`、`distinct_saturated_hues` & `rainbow_hue_warning`、`broken_image_count`，以及顶层 `pdf_pages`（必为 `1`）。

### 5.2 顶刊学术绘图主题与 8 大配方（`plot_theme.py` & `chart_recipes.py`）
```python
import sys
sys.path.insert(0, "<SKILL_DIR>/scripts")
import plot_theme as vt
import chart_recipes as cr

vt.apply_theme("academic", bw_safe=False)
fig, ax = cr.ablation_bar(
    labels=["Baseline", "+Attention", "+Kalman", "Ours"],
    values=[81.2, 85.6, 88.4, 92.7],
    errors=[1.1, 0.9, 0.8, 0.6],
    sig_pairs=[(0, 3, "p < 0.001 ***")],
    ylabel="F1-Score (%)",
    title="多模态融合与滤波带来 +11.5% 净增益",
    subtitle="5 折交叉验证均值 ± 标准差",
    preset="word_full",
)
vt.save_fig(fig, "./ablation.png", also_svg=True, also_pdf=True)
```
8 大配方：`ablation_bar`、`convergence_band`、`grouped_bar`、`confusion_heatmap`、`radar_profile`、`pareto_scatter`、`distribution_compare`、`telemetry_dual`。

### 5.3 可编辑 Draw.io 生成器（`scripts/build_drawio.py`）
```bash
python "<SKILL_DIR>/scripts/build_drawio.py" --input "./spec.json" --output "./arch.drawio" --theme academic-blueprint
```

---

## 6. 强制视觉验收闭环（出图后必检）

1. **自动体检归零**：`overflow/outside/overlap/tiny_font/broken_image == 0`、`rainbow_hue_warning == false`、`pdf_pages == 1`。
2. **肉眼审片**：用 `read_file` 查看关键成品 PNG（长会话或批量 ≥3 张委托只读子代理），核对 75/18/7 配色、构图层次、中文无截断、箭头精准与黑白打印可读性，有瑕必原地返修。
