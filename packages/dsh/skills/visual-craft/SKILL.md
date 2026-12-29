---
name: visual-craft
description: >-
  顶刊级架构图、流程图、课程设计/论文配图与学术实验数据可视化引擎（Visual Studio v3.1）。内置 6 套 75/18/7 克制配色 HTML 构图模板、42 枚统一线性 SVG 图标、DOM 自动锚点连线库、Playwright 3x PNG/严格单页无痕矢量 PDF 批量渲染与 6 项 DOM QA 体检、8 大出版级 Matplotlib 数据图配方（含黑白打印安全与显著性括号）及 JSON 转 .drawio 生成器。
triggers: [画图, 作图, 配图, 架构图, 流程图, 技术路线, 时序图, 空间部署, 实验图, 对比图, 论文图, 课设配图, 统计图, 雷达图, 热力图, 消融实验, tikz, latex, drawio, diagram, flowchart, architecture, chart, plot, visual]
---

# Visual Craft v3.2（DeepSeek Harness 版）

面向课程设计报告、毕业论文、学术投稿与答辩 PPT 的专业作图工作流。彻底告别裸 Mermaid 简陋、默认 Matplotlib 土气、多列彩虹色卡、纯方框堆字与 PDF 空白第二页。

> **资产根目录 `SKILL_DIR`**：即本 `SKILL.md` 所在目录（默认 `~/.dsh/skills/visual-craft`，若通过 Cordis 插件加载则在插件包内 `skills/visual-craft`）。以下所有相对路径均基于 `SKILL_DIR`。

---

## 1. 引擎路由与媒介版幅

| 图表类型 | 首选引擎与资产 | 导出产物 |
| :--- | :--- | :--- |
| 系统架构 / 业务流程 / 技术路线 / 前后对照 / 协议帧与时序 / 生态图 | 复用 `templates/01_*.html`–`06_*.html` + `references/svg_icons.md` + `scripts/svg_connectors.js` → `scripts/render_visual.py`（或调用 `visual_render_html` 工具） | 3x PNG + 精确单页无痕 PDF（+ 可选 `.svg`） |
| 物理空间 / 冷库车间 / 硬件部署 + 精准中文标注 | `templates/03_spatial_callout_overlay.html`（默认矢量等轴测剖面；若宿主/用户提供无字 3D 底图，则嵌入 `<img class="ai-base-img">` 并加 `--bundle-images`） | 3x PNG + 单页 PDF |
| 消融对比 / 收敛曲线 / 分组柱图 / 混淆矩阵 / 雷达 / 帕累托 / 分布 / 时序遥测 | `scripts/plot_theme.py` + `scripts/chart_recipes.py`（8 大出版配方） | 300 DPI PNG + SVG + 单页无痕 PDF |
| 需要手动拖拽微调的框图 / ER / UML | `scripts/build_drawio.py`（或调用 `visual_build_drawio` 工具） | 克制配色微软雅黑 `.drawio` |
| 仅用户明确要求 Markdown 文本源码时 | 克制单主色 `%%{init}%%` Mermaid | Markdown |

### 常用版幅预设与黑白打印安全
- **Word 通栏**：`render_visual.py --preset word-full` / `plot_theme` `preset="word_full"`
- **Word 半栏**：`--preset word-half` / `preset="word_half"`
- **IEEE 双栏通栏**：`--preset ieee-double` / `preset="ieee_double"`
- **IEEE 单栏**：`--preset ieee-single` / `preset="ieee_single"`
- **答辩 PPT 16:9**：`--preset ppt-16x9` / `preset="ppt_wide"`
- **黑白打印安全**：架构图用粗实框+实心徽章（核心）vs 细灰框（常规）vs 虚线框（旧方案/异常）双重编码；数据图传 `bw_safe=True` 自动启用高区分度纹理、线型与标记点。

---

## 2. 六大构图模板与 75/18/7 配色铁律

**同一份报告相邻章节必须交替选用不同构图原型**（全部位于 `templates/`）：
1. `01_overview_hero_cutaway.html` — 全景微轨 + 居中核心显微解剖 + 底部信号总线
2. `02_layered_side_pillars.html` — 四层解耦堆栈 + 左右安全/可观测贯穿双柱
3. `03_spatial_callout_overlay.html` — 等轴测空间剖面 / 无字 3D 底图槽位 + DOM 自动编号引线卡
4. `04_split_before_after.html` — 灰调传统痛点 vs 主色优化闭环 + 底部 KPI 收益带
5. `05_protocol_frame_sequence.html` — 协议字节位域展开 + 时序握手 + 状态机微波形
6. `06_hub_spoke_ecosystem.html` — 中心决策枢纽辐射 + 六场景双向流生态
7. `07_latex_tikz_block_diagram.html` — 纯白无阴影、1px 细黑线、Times+宋体斜体公式、TikZ 燕尾正交箭头科研框图

**配色铁律（严禁彩虹色卡）与自动风格路由**：
- **75% 中性灰白基底 + 18% 唯一领域主色 + 7% 唯一焦点/告警色**。
- 6 套预设（`<html data-theme="...">` 或 `render_visual.py --theme` 一键无损换肤，完整变量见 `references/design_tokens.md`）：`academic-blueprint`、`editorial-swiss`、`soft-bento`、`warm-paper`、`tech-slate-dark`、`latex-tikz-minimal`（硬核 SCI/IEEE/TikZ 极简白纸线稿风，配套数据图主题 `plot_theme.apply_theme("tikz")`）。
- **自动风格分流**：答辩 PPT/展示用 `editorial-swiss` / `soft-bento`；用户提到“严谨论文风/期刊/TikZ/朴素线框/黑白印刷”时自动选用 `latex-tikz-minimal` + `tikz`，并支持随时通过 `--theme` 3 秒无损换肤。
- 42 枚统一线宽内联 SVG 图标见 `references/svg_icons.md`（禁止贴廉价系统 Emoji）。
- 块级画布硬约束：`#canvas` 必须为块级容器，**严禁 `body { display: inline-block }`**，所有可见字号 `>= 10px`。

---

## 3. 脚本精确调用方式

如首次运行不确定环境依赖，先执行 `python "<SKILL_DIR>/scripts/doctor.py"`（支持 `--json`）。

### 3.1 HTML/SVG 渲染与 DOM QA（`scripts/render_visual.py`）
```bash
# 单图渲染（Word 通栏 3x PNG + 精确单页无痕矢量 PDF）
python "<SKILL_DIR>/scripts/render_visual.py" \
  --input "./arch.html" --output "./arch.png" --preset word-full --pdf --bundle-images

# 批量渲染（单 Chromium 实例极速渲染整章配图）
python "<SKILL_DIR>/scripts/render_visual.py" \
  --batch "./figs/*.html" --out-dir "./out" --preset ieee-double --pdf
```
- 支持 `--selector`（默认 `#canvas`）、`--preset {auto,word-full,word-half,ppt-16x9,ieee-single,ieee-double,poster}`、`--theme {academic-blueprint,editorial-swiss,soft-bento,warm-paper,tech-slate-dark,latex-tikz-minimal}`（运行时一键换肤）、`--width`/`--height`/`--scale`、`--pdf`、`--extract-svg`、`--bundle-images`、`--transparent`。
- **自动连线库**：HTML 内引入 `scripts/svg_connectors.js` 后可调用 `VisualConnectors.drawLinks(...)`、`drawFunnel(...)`、`drawBus(...)`、`clear(...)`。

### 3.2 出版级学术数据图（`scripts/plot_theme.py` & `scripts/chart_recipes.py`）
```python
import sys
sys.path.insert(0, "<SKILL_DIR>/scripts")
import plot_theme as vt
import chart_recipes as cr

vt.apply_theme("academic", bw_safe=False)  # 黑白交稿设 bw_safe=True
fig, ax = cr.ablation_bar(
    labels=["Baseline", "+Attention", "+Kalman", "Ours"],
    values=[81.2, 85.6, 88.4, 92.7],
    errors=[1.1, 0.9, 0.8, 0.6],
    sig_pairs=[(0, 3, "p < 0.001 ***")],
    ylabel="F1-Score (%)",
    title="完整模型较基线提升 +11.5 个百分点",
    subtitle="5 折交叉验证均值 ± 标准差",
    preset="word_full",
)
vt.save_fig(fig, "./ablation.png", also_svg=True, also_pdf=True)
```
8 大配方：`ablation_bar`、`convergence_band`、`grouped_bar`、`confusion_heatmap`、`radar_profile`、`pareto_scatter`、`distribution_compare`、`telemetry_dual`。

### 3.3 可编辑 `.drawio` 生成器（`scripts/build_drawio.py`）
```bash
python "<SKILL_DIR>/scripts/build_drawio.py" --input "./spec.json" --output "./arch.drawio" --theme academic-blueprint
```

---

## 4. 强制双重质检闭环（出图必检，禁止盲交）

1. **机器自动体检（`QA_REPORT`）**：必须全部达标——`overflow_count == 0`、`outside_canvas_count == 0`、`overlap_count == 0`、`tiny_font_count == 0`、`rainbow_hue_warning == false`、`broken_image_count == 0`，且 `--pdf` 时 `pdf_pages == 1`。
2. **视觉目检**：若当前会话模型支持查看图片，打开生成的 PNG 核查中文无截断、箭头无穿字、75/18/7 配色克制与留白均衡；若当前模型不支持看图，则严格依赖 `QA_REPORT` 全零结果并提醒用户目检成品。发现瑕疵必须原地修复重出后再交付。
3. **实验真实性红线**：严禁伪造实测照片、系统截图或实验数据；重绘报告配图时，真实照片与后台截图必须原样保留。
