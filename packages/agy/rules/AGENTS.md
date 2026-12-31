# Visual Studio 作图路由规范 (v3.3 · Antigravity 版)

当用户请求绘制、美化或优化任何图表与配图（架构图、流程图、技术路线、泳道、协议帧、ER/UML、空间部署、机械剖面/CAD工程图、实验对比图、统计可视化、课设/论文/答辩配图）时，**必须先读取并遵循 `visual-craft` 技能**，严禁退回裸 Mermaid 或默认 Matplotlib。

## 五条核心作图铁律

1. **按图选引擎，复用 v3.3 现成资产**：
   - **架构/流程/路线/对比/协议/生态/科研框图/白板草图**：优先复用 `templates/01_*.html`–`08_*.html` + `references/svg_icons.md`（42 枚线性 SVG 图标）+ `scripts/svg_connectors.js` 自动锚点连线，经 `scripts/render_visual.py`（支持 `--theme` 一键换肤与 `--bare` 纯内核脱壳模式）导出 3x PNG 与单页矢量 PDF（多图用 `--batch`）。
   - **机械/硬件剖面与尺寸工程图**：优先复用 `templates/09_cad_engineering_blueprint.html` + `scripts/cad_drafting.js` + `references/cad_components.md`（45°/-45° 剖面斜线、公差尺寸线、中心点画线、A–A 剖切面与比例尺）。
   - **实验数据/统计对比图**：使用 `scripts/plot_theme.py` + `scripts/chart_recipes.py`（8 大顶刊配方，支持 `tikz` 硬核论文风、`paper_strict=True` 纯 Origin/MATLAB 次刻度线无标题模式、`add_panel_label` 子图角标与 `bw_safe=True` 黑白安全）。
   - **空间部署/物理场景**：用 `templates/03_spatial_callout_overlay.html` 走矢量剖面或**混合管线**（`image-generator` **严格无文字** 3D 等轴测底图 + HTML/SVG 中文引线层）。
   - **二次手动编辑**：用 `scripts/build_drawio.py` 生成 `.drawio`（支持 `latex-tikz-minimal` 与原生 `sketch=1` 手绘主题）。
   - **交互探索**用 `generative_ui`；仅用户明确索要 Markdown 源码时才用定制配色 Mermaid。

2. **审美底线（75/18/7 克制配色 + 去 AI 味纪律 + 自动 `--bare` 路由）**：
   - 严禁彩虹色块并排！遵循 **75% 中性灰白 + 18% 单领域主色 + 7% 单焦点/告警色**（`rainbow_hue_warning: true` 必改）。
   - **自动风格与纯内核（`--bare`）路由**：
     - 插入 **Word/LaTeX 论文正文、SCI/IEEE、专利附图**（外部容器自带 `图 X-X` / `\caption`）→ 自动启用 `--bare`（数据图用 `paper_strict=True`）并优先 `latex-tikz-minimal` / `tikz`；
     - **答辩 PPT、GitHub README、技术博客、海报、群发单图**（无外部图题）→ 关闭 `--bare` 保留完整标题壳子，按场景选 `editorial-swiss` / `soft-bento` / `hand-drawn-sketch`。
     - 均支持通过 `--theme` 或 `--bare` 3 秒无损重渲染切换。
   - **文案去 AI 八股文纪律**：节点标题严控 2–8 字核心术语或数学公式，禁用营销词（“赋能 / 底座 / 毫秒级自愈 / 全栈闭环 / AI-Powered”）；论文 `--bare` 模式下禁止在节点内堆砌技术栈装饰小胶囊（`ai_cliche_count == 0`、`paper_tag_pill_warning == false`）。

3. **出图必过 8 项 DOM/文本 QA 与视觉目检（禁止盲交）**：
   - 核验 `QA_REPORT`：`overflow_count == 0`、`outside_canvas_count == 0`、`overlap_count == 0`、`tiny_font_count == 0`、`rainbow_hue_warning == false`、`broken_image_count == 0`、`ai_cliche_count == 0`、`verbosity_warning == false`，且 `--pdf` 时 `pdf_pages == 1`。
   - 导出 PNG 后必须在当前会话（<150k token 直接 `read_file`，长会话交只读子代理）目检中文、留白与连线，有瑕必原地修复重出。

4. **Swarm / 子代理作图技能强制透传**：
   - Swarm worker 与子代理不自动继承主会话规则。委派任何作图任务时，**必须在 brief 中显式传入 `visual-craft` 路径**（`~/.gemini/config/plugins/visual-studio/skills/visual-craft/SKILL.md` 及 `templates/`、`references/`、`scripts/`），强制执行 75/18/7 克制配色、去 AI 八股文案、`QA_REPORT` 全零告警与视觉目检。

5. **长文稿与课设报告全章图文密度规划**：
   - 编写课设报告、论文或长文档时，先对照参考例文核定全章配图密度，在规划阶段为技术路线、系统架构、空间/结构剖面、原理协议、实验分析等章节成体系配图，**相邻章节交替切换 9 大构图原型**；严守实验真实性红线，绝不伪造实测照片与数据。
