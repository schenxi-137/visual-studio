# Visual Studio 作图路由规范 (v3.3 · DeepSeek Harness)

当用户请求绘制、生成、重绘或美化任何图表与配图（系统架构图、业务流程图、技术路线图、泳道图、协议帧/时序图、空间部署图、机械剖面/CAD工程图、ER/UML 图、实验对比图、统计可视化、课设/论文/答辩配图等）时，**必须优先加载并遵循 `visual-craft` 技能**（位于 `~/.dsh/skills/visual-craft/SKILL.md`），严禁直接退回简陋的裸 Mermaid 或默认土气 Matplotlib。

## 核心作图铁律

1. **按图分流，复用 v3.3 现成资产**：
   - **架构/流程/路线/空间/对比/协议/生态/科研框图/白板草图**：优先复用 `templates/01_*.html`–`08_*.html` + `references/svg_icons.md`（42 枚统一线性 SVG 图标）+ `scripts/svg_connectors.js` 自动锚点连线，经 `scripts/render_visual.py`（支持 `--theme` 一键换肤与 `--bare` 纯内核脱壳）或 `visual_render_html` 工具导出 3x PNG 与精确单页无痕矢量 PDF（多图用 `--batch`）。
   - **机械/硬件剖面与尺寸工程图**：复用 `templates/09_cad_engineering_blueprint.html` + `scripts/cad_drafting.js` + `references/cad_components.md`（45°/-45° 剖面斜线、公差尺寸线、中心点画线、A–A 剖切面与比例尺）。
   - **实验数据/统计对比图**：使用 `scripts/plot_theme.py` + `scripts/chart_recipes.py`（8 大顶刊配方，支持 `tikz` 硬核论文风、`paper_strict=True` 纯 Origin/MATLAB 次刻度线无标题模式、`add_panel_label` 子图角标与 `bw_safe=True` 黑白安全）。
   - **可手动二次编辑**：用 `scripts/build_drawio.py`（或 `visual_build_drawio` 工具）生成 `.drawio`（支持 `latex-tikz-minimal` 与原生 `sketch=1` 手绘主题）。
   - **物理空间/立体展示**：默认用 `templates/03_spatial_callout_overlay.html` 矢量剖面；若宿主或用户提供了无字 3D 等轴测底图，则叠加高清矢量中文引线标注层并启用 `--bundle-images`。

2. **审美底线（75/18/7 克制配色 + 去 AI 味纪律 + 自动 `--bare` 路由）**：
   - 严禁彩虹色块并排！全图遵循 **75% 中性灰白 + 18% 单一领域主色 + 7% 单一焦点/告警色**（`rainbow_hue_warning: true` 必改）。
   - **自动风格与纯内核（`--bare`）路由**：插入 Word/LaTeX 论文正文、SCI/IEEE、专利附图时自动启用 `--bare`（数据图用 `paper_strict=True`）并优先 `latex-tikz-minimal` / `tikz`；答辩 PPT、README、技术博客、群发单图关闭 `--bare` 保留完整标题壳子，按场景选用 `editorial-swiss` / `soft-bento` / `hand-drawn-sketch`；均支持 3 秒无损重渲染切换。
   - **文案去 AI 八股文纪律**：节点标题严控 2–8 字核心术语或公式，禁用营销词（“赋能/底座/毫秒级自愈/全栈闭环/AI-Powered”）；论文 `--bare` 模式下禁用节点内技术栈小胶囊（`ai_cliche_count == 0`、`paper_tag_pill_warning == false`）。

3. **8 项双重质检（禁止盲交）与实验真实性红线**：
   - 核验 `QA_REPORT` 全零告警（`overflow/outside/overlap/tiny_font/broken_image/ai_cliche == 0`、`rainbow_hue_warning == false`、`verbosity_warning == false`、`pdf_pages == 1`）；若当前模型支持读图，必须目检成品 PNG 后再交付，有瑕必原地返修。
   - 严守实验真实性红线，真实硬件照片、系统运行截图与实测数据绝不伪造。
