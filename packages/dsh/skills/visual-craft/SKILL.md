---
name: visual-craft
description: >-
  顶刊级架构图、流程图、CAD 工程剖面、手绘白板草图、课程设计/论文配图与学术实验数据可视化引擎（Visual Studio v3.3）。内置 9 套克制模板（含 LaTeX/TikZ、离线手绘白板与 GB/T CAD 剖面）、--bare 纯论文脱壳、42 枚 SVG 图标、CAD 制图组件、DOM 自动连线、Playwright 3x PNG/单页 PDF 渲染与 8 项 DOM/反八股文 QA、8 大 Origin/paper_strict 数据图配方及 .drawio 生成器。
triggers: [画图, 作图, 配图, 架构图, 流程图, 技术路线, 时序图, 空间部署, 剖面图, CAD, 工程图, 手绘, 白板图, 实验图, 对比图, 论文图, 课设配图, 统计图, 雷达图, 热力图, 消融实验, tikz, latex, drawio, diagram, flowchart, architecture, chart, plot, visual]
---

# Visual Craft v3.3（DeepSeek Harness 版）

面向课程设计报告、毕业论文、学术投稿、技术博客与答辩 PPT 的专业去 AI 味作图工作流。

> **资产根目录 `SKILL_DIR`**：即本 `SKILL.md` 所在目录（默认 `~/.dsh/skills/visual-craft`，若通过 Cordis 插件加载则在插件包内 `skills/visual-craft`）。以下所有相对路径均基于 `SKILL_DIR`。

---

## 1. 引擎路由与纯内核（`--bare`）自动判定

| 图表类型 | 首选引擎与资产 | 导出产物 |
| :--- | :--- | :--- |
| 系统架构 / 业务流程 / 技术路线 / 前后对照 / 协议帧与时序 / 生态 / 科研框图 | `templates/01_*.html`–`07_*.html` + `references/svg_icons.md` + `scripts/svg_connectors.js` → `scripts/render_visual.py`（或 `visual_render_html`） | 3x PNG + 单页无痕 PDF |
| 技术博客 / 开源 README / 组会白板草图 | `templates/08_hand_drawn_whiteboard.html` + `scripts/rough_sketch.js`（或 `--theme hand-drawn-sketch`） | 3x PNG + 单页 PDF |
| 机械壳体 / 硬件剖面 / 工程尺寸图 | `templates/09_cad_engineering_blueprint.html` + `scripts/cad_drafting.js` + `references/cad_components.md` | 3x PNG + 单页 PDF |
| 物理空间 / 冷库车间 + 精准中文标注 | `templates/03_spatial_callout_overlay.html`（矢量等轴测或无字 3D 底图 + `--bundle-images`） | 3x PNG + 单页 PDF |
| 消融 / 收敛 / 分组柱 / 混淆矩阵 / 雷达 / 帕累托 / 分布 / 时序遥测 | `scripts/plot_theme.py` + `scripts/chart_recipes.py`（支持 `paper_strict=True` 与 `bw_safe=True`） | 300 DPI PNG + SVG + 无痕 PDF |
| 需要手动拖拽微调的框图 / ER / UML | `scripts/build_drawio.py`（或 `visual_build_drawio`，支持 `latex-tikz-minimal` 与 `hand-drawn-sketch`） | `.drawio` |
| 仅用户明确要求 Markdown 源码时 | 克制单主色 `%%{init}%%` Mermaid | Markdown |

### 纯内核模式（`--bare` / `paper_strict=True`）自动路由规则
- **开启 `--bare` / `paper_strict=True`**（去图内大标题/副标题/页脚外壳，仅留纯净图体）：用户提到 `论文`、`SCI`、`IEEE`、`LaTeX`、`毕设正文`、`插入 Word`、`专利附图`，或主题为 `latex-tikz-minimal`、版幅为 `ieee-single`/`ieee-double`/`word-half`。
- **关闭 `--bare`**（保留完整标题与副标题壳子）：用户提到 `PPT`、`答辩`、`汇报`、`海报`、`README`、`博客`、`发朋友圈`、`一图看懂`，或版幅为 `ppt-16x9`/`poster`。
- 事后随时通过加/减 `--bare` 或 `--theme` 2 秒无损重渲染，无需重画。

### 常用版幅预设
- **Word 通栏**：`--preset word-full` / `preset="word_full"`；**Word 半栏**：`--preset word-half` / `preset="word_half"`
- **IEEE 双栏/单栏**：`--preset ieee-double` / `ieee-single`；**答辩 PPT 16:9**：`--preset ppt-16x9` / `preset="ppt_wide"`

---

## 2. 九大构图模板、七套预设与去 AI 八股文案纪律

**同一份报告相邻章节必须交替选用不同构图原型**（`templates/`）：
1. `01_overview_hero_cutaway.html` — 全景微轨 + 居中核心显微解剖 + 底部信号总线
2. `02_layered_side_pillars.html` — 四层解耦堆栈 + 左右安全/可观测贯穿双柱
3. `03_spatial_callout_overlay.html` — 等轴测空间剖面 / 无字 3D 底图槽位 + DOM 自动引线卡
4. `04_split_before_after.html` — 灰调传统痛点 vs 主色优化闭环 + 底部 KPI 收益带
5. `05_protocol_frame_sequence.html` — 协议字节位域展开 + 时序握手 + 状态机微波形
6. `06_hub_spoke_ecosystem.html` — 中心决策枢纽辐射 + 六场景双向流生态
7. `07_latex_tikz_block_diagram.html` — 纯白无阴影、1px 细黑线、Times+宋体斜体公式、TikZ 燕尾箭头科研框图
8. `08_hand_drawn_whiteboard.html` — 离线 Rough-SVG 双笔手绘白板架构草图（技术博客/README 零 AI 味）
9. `09_cad_engineering_blueprint.html` — GB/T 4457 双视图 CAD 剖面工程图（45°/-45° 剖面线、公差尺寸、中心线、比例尺）

**75/18/7 配色与 7 套主题**（`<html data-theme="...">` 或 `--theme` 一键切换，见 `references/design_tokens.md`）：
- `academic-blueprint`、`editorial-swiss`、`soft-bento`、`warm-paper`、`tech-slate-dark`、`latex-tikz-minimal`、`hand-drawn-sketch`。

**文案去 AI 八股文纪律（方向 2）**：
- 节点标题严控 **2–8 字核心术语**或数学公式，禁止堆砌营销词（`全景赋能`、`数字底座`、`全栈闭环`、`毫秒级自愈`、`降本增效`、`Zero-Trust`、`AI-Powered`、`Next-Gen`）。
- `--bare` / `latex-tikz-minimal` 论文模式下严禁节点内堆砌技术栈小胶囊（`.badge`/`.pill`/`.tag`）。
- 块级画布硬约束：`#canvas` 为块级容器，严禁 `body { display: inline-block }`，所有可见字号 `>= 10px`。

---

## 3. 脚本精确调用方式

如首次运行不确定依赖，先执行 `python "<SKILL_DIR>/scripts/doctor.py"`（支持 `--json`）。

### 3.1 HTML/SVG 渲染与 8 项 QA（`scripts/render_visual.py`）
```bash
# 完整模式（PPT / README）
python "<SKILL_DIR>/scripts/render_visual.py" \
  --input "./arch.html" --output "./arch.png" --preset word-full --pdf --bundle-images

# 纯论文模式（--bare 脱壳 + latex-tikz-minimal 换肤）
python "<SKILL_DIR>/scripts/render_visual.py" \
  --input "./arch.html" --output "./arch_paper.png" --preset ieee-double --theme latex-tikz-minimal --bare --pdf

# 手绘白板模式（离线 Rough-SVG，支持任意模板一键切换）
python "<SKILL_DIR>/scripts/render_visual.py" \
  --input "./arch.html" --output "./arch_sketch.png" --preset word-full --theme hand-drawn-sketch --pdf
```

### 3.2 出版级学术数据图（`scripts/plot_theme.py` & `scripts/chart_recipes.py`）
```python
import sys
sys.path.insert(0, "<SKILL_DIR>/scripts")
import plot_theme as vt
import chart_recipes as cr

# 严肃论文 Origin 风格：四边黑框 + 向内主/次刻度线 + 自动去图内大标题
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

### 3.3 可编辑 `.drawio` 生成器（`scripts/build_drawio.py`）
```bash
python "<SKILL_DIR>/scripts/build_drawio.py" --input "./spec.json" --output "./arch.drawio" --theme hand-drawn-sketch
```

---

## 4. 强制 8 项双重质检闭环（出图必检，禁止盲交）

1. **8 项机器体检（`QA_REPORT`）**：必须全部达标——`overflow_count == 0`、`outside_canvas_count == 0`、`overlap_count == 0`、`tiny_font_count == 0`、`rainbow_hue_warning == false`、`broken_image_count == 0`、`ai_cliche_count == 0`、`verbosity_warning == false`，且 `--pdf` 时 `pdf_pages == 1`。
2. **视觉目检**：若当前会话模型支持查看图片，打开生成的 PNG 核查中文无截断、箭头无穿字、配色克制与留白均衡；发现瑕疵必须原地修复重出。
3. **实验真实性红线**：严禁伪造实测照片、系统截图或实验数据；重绘报告配图时，真实照片与后台截图必须原样保留。
