# Visual Studio 作图路由规范 (v3.2 · DeepSeek Harness)

当用户请求绘制、生成、重绘或美化任何图表与配图（系统架构图、业务流程图、技术路线图、泳道图、协议帧/时序图、空间部署图、ER/UML 图、实验对比图、统计可视化、课设/论文/答辩配图等）时，**必须优先加载并遵循 `visual-craft` 技能**（位于 `~/.dsh/skills/visual-craft/SKILL.md`），严禁直接退回简陋的裸 Mermaid 或默认土气 Matplotlib。

## 核心作图铁律

1. **按图分流，复用现成资产**：
   - **架构/流程/路线/空间/对比/协议/生态/科研框图**：优先复用 `templates/01_*.html`–`07_*.html` + `references/svg_icons.md`（42 枚统一线性 SVG 图标）+ `scripts/svg_connectors.js` 自动锚点连线，经 `scripts/render_visual.py`（支持 `--theme` 一键换肤）或 `visual_render_html` 工具导出 3x PNG 与精确单页无痕矢量 PDF（多图用 `--batch`）。
   - **实验数据/统计对比图**：使用 `scripts/plot_theme.py` + `scripts/chart_recipes.py`（8 大顶刊配方，内置中文字体、显著性括号、曲线直标、`tikz` 硬核论文风与 `bw_safe=True` 黑白安全，无痕 300 DPI PNG/SVG/PDF 导出）。
   - **可手动二次编辑**：用 `scripts/build_drawio.py`（或 `visual_build_drawio` 工具）生成克制配色、微软雅黑 `.drawio` 源文件。
   - **物理空间/立体展示**：默认用 `templates/03_spatial_callout_overlay.html` 矢量剖面；若宿主或用户提供了无字 3D 等轴测底图，则叠加高清矢量中文引线标注层并启用 `--bundle-images`。

2. **审美底线（75/18/7 克制配色 + 反方框堆砌）**：
   - 严禁彩虹色块并排！全图遵循 **75% 中性灰白 + 18% 单一领域主色 + 7% 单一焦点/告警色**（`rainbow_hue_warning: true` 必改）。
   - 严禁等宽矩形堆字：从 7 大构图原型选型，相邻章节交替切换构图；按场景自动路由风格（答辩 PPT/展示用 `editorial-swiss`/`soft-bento`，严肃论文/期刊/TikZ/朴素线框风自动切 `latex-tikz-minimal` 与 `plot_theme("tikz")`），并支持 `--theme` 3 秒无损换肤。

3. **双重质检（禁止盲交）与实验真实性红线**：
   - 核验 `QA_REPORT` 全零告警（`overflow/outside/overlap/tiny_font/broken_image == 0`、`rainbow_hue_warning == false`、`pdf_pages == 1`）；若当前模型支持读图，必须目检成品 PNG 后再交付，有瑕必原地返修。
   - 严守实验真实性红线，真实硬件照片、系统运行截图与实测数据绝不伪造。
