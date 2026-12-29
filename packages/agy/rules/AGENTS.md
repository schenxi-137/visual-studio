# Visual Studio 作图路由规范 (v3.2 · Antigravity 版)

当用户请求绘制、美化或优化任何图表与配图（架构图、流程图、技术路线、泳道、协议帧、ER/UML、空间部署、实验对比图、统计可视化、课设/论文/答辩配图）时，**必须先读取并遵循 `visual-craft` 技能**，严禁退回裸 Mermaid 或默认 Matplotlib。

## 五条核心作图铁律

1. **按图选引擎，复用 v3.1 现成资产**：
   - **架构/流程/路线/对比/协议/生态/科研框图**：优先复用 `templates/01_*.html`–`07_*.html` + `references/svg_icons.md`（42 枚线性 SVG 图标）+ `scripts/svg_connectors.js` 自动锚点连线，经 `scripts/render_visual.py`（支持 `--theme` 一键换肤）导出 3x PNG 与单页矢量 PDF（多图用 `--batch`）。
   - **实验数据/统计对比图**：使用 `scripts/plot_theme.py` + `scripts/chart_recipes.py`（8 大顶刊配方，内置中文字体、显著性括号、曲线直标、`tikz` 硬核论文风与 `bw_safe=True` 黑白安全，无痕 300 DPI PNG/SVG/PDF 导出）。
   - **空间部署/硬件/物理场景**：用 `templates/03_spatial_callout_overlay.html` 走矢量剖面或**混合管线**（`image-generator` **严格无文字** 3D 等轴测底图 + HTML/SVG 中文引线层）。
   - **二次手动编辑**：用 `scripts/build_drawio.py` 由 JSON 生成克制配色、微软雅黑 `.drawio` 源文件。
   - **交互探索**用 `generative_ui`；仅用户明确索要 Markdown 源码时才用定制配色 Mermaid。

2. **审美底线（75/18/7 克制配色 + 图形语言 + 黑白打印安全）**：
   - 严禁彩虹色块并排！遵循 **75% 中性灰白 + 18% 单领域主色 + 7% 单焦点/告警色**（`rainbow_hue_warning: true` 必改）。
   - 严禁等宽矩形堆字：从 7 大构图原型选型，每张非数据图至少含统一 SVG 图标或领域微示意图；按场景自动选风格（答辩 PPT/展示用 `editorial-swiss`/`soft-bento`，严肃论文/SCI/IEEE/朴素线框风自动切 `latex-tikz-minimal` 与 `plot_theme("tikz")`），并支持通过 `--theme` 3 秒无损换肤。

3. **出图必过 DOM QA 与视觉目检（禁止盲交）**：
   - 核验 `QA_REPORT`：`overflow_count == 0`、`outside_canvas_count == 0`、`overlap_count == 0`、`tiny_font_count == 0`、`rainbow_hue_warning == false`、`broken_image_count == 0`，且 `--pdf` 时 `pdf_pages == 1`。
   - 导出 PNG 后必须在当前会话（<150k token 直接 `read_file`，长会话交只读子代理）目检中文、留白与连线，有瑕必原地修复重出。

4. **Swarm / 子代理作图技能强制透传**：
   - Swarm worker 与子代理不自动继承主会话规则。委派任何作图任务时，**必须在 brief 中显式传入 `visual-craft` 路径**（`~/.gemini/config/plugins/visual-studio/skills/visual-craft/SKILL.md` 及 `templates/`、`references/design_tokens.md`、`scripts/render_visual.py`、`scripts/plot_theme.py`、`scripts/chart_recipes.py`、`scripts/build_drawio.py`），强制执行 75/18/7 克制配色、非对称构图、`QA_REPORT` 全零告警与视觉目检。

5. **长文稿与课设报告全章图文密度规划**：
   - 编写课设报告、论文或长文档时，先对照参考例文核定全章配图密度，在规划阶段为技术路线、系统架构、空间部署、原理协议、实验分析等章节成体系配图，**相邻章节交替切换 6 大构图原型**；严守实验真实性红线，绝不伪造实测照片与数据。
