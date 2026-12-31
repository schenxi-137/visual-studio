# Visual Craft v3.3 设计 Token、版幅比例、黑白打印安全与资产索引

> **克制色阶黄金律（75 / 18 / 7）**：75% 灰白底板与中性卡片 + 18% **唯一领域主色**（`--primary`）+ 7% **唯一战略焦点/告警色**（`--accent`）。
> 严禁在同级节点间轮换 4~6 种高饱和彩虹色！同级普通节点统一使用 `--card` / `--surface-muted` + `--card-border`，仅核心创新模块与关键瓶颈激活 `--primary` / `--accent`。

## 1. 七套克制色阶 CSS 变量

```css
/* === Preset 1: academic-blueprint (顶刊工程蓝图 · 论文/IEEE/专利) === */
:root[data-theme="academic-blueprint"] {
  --bg: #FFFFFF;
  --grid-dot: rgba(15, 76, 129, 0.085);
  --surface: #F8FAFC;
  --surface-muted: #F1F5F9;
  --card: #FFFFFF;
  --card-border: #CBD5E1;
  --card-border-subtle: #E2E8F0;
  --text: #0F172A;
  --text-secondary: #334155;
  --muted: #64748B;
  --primary: #0F4C81;        /* 唯一主色：冰川深蓝 */
  --primary-mid: #1D6FA5;
  --primary-soft: #EFF6FF;
  --primary-border: #93C5FD;
  --accent: #DC2626;         /* 唯一焦点/告警色：朱砂红 */
  --accent-soft: #FEF2F2;
  --accent-border: #FCA5A5;
  --warn: #D97706;
  --warn-soft: #FFFBEB;
  --line: #94A3B8;
  --shadow: 0 4px 16px -4px rgba(15, 23, 42, 0.06);
  --shadow-hero: 0 14px 36px -10px rgba(15, 76, 129, 0.16), 0 2px 8px rgba(15, 23, 42, 0.05);
}

/* === Preset 2: editorial-swiss (瑞士杂志/经济学人 · 汇报/答辩PPT) === */
:root[data-theme="editorial-swiss"] {
  --bg: #F7F8FA;
  --grid-dot: rgba(17, 24, 39, 0.06);
  --surface: #FFFFFF;
  --surface-muted: #F1F5F9;
  --card: #FFFFFF;
  --card-border: #D8DEE9;
  --card-border-subtle: #E5E7EB;
  --text: #111827;
  --text-secondary: #374151;
  --muted: #6B7280;
  --primary: #1D4ED8;
  --primary-mid: #3B82F6;
  --primary-soft: #EFF6FF;
  --primary-border: #BFDBFE;
  --accent: #E11D48;
  --accent-soft: #FFF1F2;
  --accent-border: #FDA4AF;
  --warn: #D97706;
  --warn-soft: #FFFBEB;
  --line: #94A3B8;
  --shadow: 0 4px 14px rgba(17, 24, 39, 0.05);
  --shadow-hero: 0 14px 32px -8px rgba(29, 78, 216, 0.14);
}

/* === Preset 3: soft-bento (克制柔光 Bento · 软件/AI 系统架构) === */
:root[data-theme="soft-bento"] {
  --bg: #F5F7FB;
  --grid-dot: rgba(55, 48, 163, 0.065);
  --surface: #FFFFFF;
  --surface-muted: #EEF2F6;
  --card: #FFFFFF;
  --card-border: #CBD5E1;
  --card-border-subtle: #E2E8F0;
  --text: #0F172A;
  --text-secondary: #334155;
  --muted: #64748B;
  --primary: #3730A3;
  --primary-mid: #4F46E5;
  --primary-soft: #EEF2FF;
  --primary-border: #C7D2FE;
  --accent: #D97706;
  --accent-soft: #FFFBEB;
  --accent-border: #FCD34D;
  --warn: #DC2626;
  --warn-soft: #FEF2F2;
  --line: #94A3B8;
  --shadow: 0 6px 20px -6px rgba(15, 23, 42, 0.07);
  --shadow-hero: 0 16px 36px -10px rgba(55, 48, 163, 0.16);
}

/* === Preset 4: warm-paper (暖纸博物插画 · 生态/教学/人文叙事) === */
:root[data-theme="warm-paper"] {
  --bg: #FAF7F2;
  --grid-dot: rgba(120, 113, 108, 0.11);
  --surface: #FFFDF9;
  --surface-muted: #F3EDE2;
  --card: #FFFFFF;
  --card-border: #DFD6C7;
  --card-border-subtle: #EAE3D7;
  --text: #1F2421;
  --text-secondary: #44403C;
  --muted: #78716C;
  --primary: #2F6F5E;
  --primary-mid: #3E8E78;
  --primary-soft: #EFF7F4;
  --primary-border: #A7D7C5;
  --accent: #C2410C;
  --accent-soft: #FFF7ED;
  --accent-border: #FDBA74;
  --warn: #B45309;
  --warn-soft: #FEF3C7;
  --line: #8C857B;
  --shadow: 0 4px 12px rgba(68, 56, 40, 0.06);
  --shadow-hero: 0 14px 30px -8px rgba(47, 111, 94, 0.16);
}

/* === Preset 5: tech-slate-dark (深色展板风 · 仅深色 PPT / Banner) === */
:root[data-theme="tech-slate-dark"] {
  --bg: #0B1120;
  --grid-dot: rgba(148, 163, 184, 0.12);
  --surface: #111827;
  --surface-muted: #1E293B;
  --card: #141E30;
  --card-border: #2A3A54;
  --card-border-subtle: #1F2C42;
  --text: #F1F5F9;
  --text-secondary: #CBD5E1;
  --muted: #94A3B8;
  --primary: #38BDF8;
  --primary-mid: #0EA5E9;
  --primary-soft: rgba(56, 189, 248, 0.12);
  --primary-border: rgba(56, 189, 248, 0.40);
  --accent: #FBBF24;
  --accent-soft: rgba(251, 191, 36, 0.14);
  --accent-border: rgba(251, 191, 36, 0.45);
  --warn: #F87171;
  --warn-soft: rgba(248, 113, 113, 0.14);
  --line: #475569;
  --shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
  --shadow-hero: 0 18px 40px rgba(0, 0, 0, 0.5);
}

/* === Preset 6: latex-tikz-minimal (硬核科研极简风 · SCI/IEEE/LaTeX TikZ 论文) === */
:root[data-theme="latex-tikz-minimal"] {
  --bg: #FFFFFF;
  --grid-dot: transparent;
  --surface: #FFFFFF;
  --surface-muted: #F8FAFC;
  --card: #FFFFFF;
  --card-border: #1F2937;
  --card-border-subtle: #4B5563;
  --text: #111111;
  --text-secondary: #1F2937;
  --muted: #4B5563;
  --primary: #111827;        /* 90%+ 纯黑白灰墨色 */
  --primary-mid: #1E3A5F;    /* 极克制深藏青辅助 */
  --primary-soft: #F1F5F9;   /* 极浅单色底纹（黑白印刷清晰） */
  --primary-border: #111827;
  --accent: #1E3A5F;         /* 极克制深藏青重点（或 #991B1B 暗酒红） */
  --accent-soft: #F8FAFC;
  --accent-border: #1E3A5F;
  --warn: #7C2D12;
  --warn-soft: #F8FAFC;
  --line: #111111;
  --shadow: none;
  --shadow-hero: none;
  --radius-card: 2px;
  --radius-badge: 2px;
}

/* 通用一键去网页感覆盖层：任意模板切 data-theme="latex-tikz-minimal" 即秒变纯正 TikZ 学术线稿 */
html[data-theme="latex-tikz-minimal"] body,
html[data-theme="latex-tikz-minimal"] #canvas {
  background-color: #FFFFFF !important;
  background-image: none !important;
  font-family: "Times New Roman", "SimSun", "Songti SC", "Noto Serif CJK SC", serif !important;
  color: #111111 !important;
}
html[data-theme="latex-tikz-minimal"] #canvas * {
  box-shadow: none !important;
}
html[data-theme="latex-tikz-minimal"] .card,
html[data-theme="latex-tikz-minimal"] [data-node],
html[data-theme="latex-tikz-minimal"] .lane,
html[data-theme="latex-tikz-minimal"] .panel,
html[data-theme="latex-tikz-minimal"] .hero-panel {
  border-radius: 2px !important;
  border-color: #1F2937 !important;
}

/* === Preset 7: hand-drawn-sketch (真人手绘白板风 · 技术博客/README/组会讨论) === */
:root[data-theme="hand-drawn-sketch"] {
  --bg: #FFFDF7;
  --grid-dot: rgba(120, 113, 108, 0.14);
  --surface: #FFFDF7;
  --surface-muted: #F7F3E8;
  --card: #FFFFFF;
  --card-border: #292524;
  --card-border-subtle: #57534E;
  --text: #1C1917;
  --text-secondary: #44403C;
  --muted: #57534E;
  --primary: #1E40AF;
  --primary-mid: #2563EB;
  --primary-soft: #EFF6FF;
  --primary-border: #1E40AF;
  --accent: #C2410C;
  --accent-soft: #FFF7ED;
  --accent-border: #C2410C;
  --warn: #B45309;
  --warn-soft: #FEF3C7;
  --line: #292524;
  --shadow: none;
  --shadow-hero: none;
}
/* 配合 scripts/rough_sketch.js 或 render_visual.py --theme hand-drawn-sketch 自动施加双笔手绘描边与铅笔斜线底纹 */
```

## 2. 工程微点阵背景 + 块级精确画布约束

```css
html, body { margin: 0; padding: 0; background: var(--bg); }
#canvas {
  width: 1120px; /* 按下方目标版幅调整 */
  position: relative;
  box-sizing: border-box;
  background-color: var(--bg);
  background-image: radial-gradient(var(--grid-dot) 1px, transparent 1px);
  background-size: 18px 18px;
}
```
> **重要**：禁止在 `body` 上使用 `display: inline-block`（会导致 Chromium PDF 导出多出空白第 2 页）；画布内所有可见文字字号严格 `>= 10px`（微标签推荐 `10.5px`，正文 `11.5–12.5px`，标题 `18–22px`）。

## 3. Word / LaTeX / PPT 目标版幅与比例指南

| 交付载体 | 推荐 `#canvas` 宽度 | 推荐宽高比 | 最小字号底线 | 对应渲染/绘图预设 |
| :--- | :--- | :--- | :--- | :--- |
| **Word 通栏插图（A4 课程设计/学位论文）** | `1080–1160px` | `16:10` ~ `16:9` | `11px`（缩放后等效 8.5pt） | `word-full` / `word_full` |
| **Word 半栏/并排双图** | `640–760px` | `4:3` ~ `1:1` | `12px` | `word-half` / `word_half` |
| **LaTeX / IEEE 双栏通栏 (`figure*`)** | `1120–1240px` | `2.1:1` ~ `16:9` | `10.5px` | `ieee-double` / `ieee_double` |
| **LaTeX / IEEE 单栏 (`figure`)** | `580–680px` | `4:3` ~ `1.2:1` | `11.5px` | `ieee-single` / `ieee_single` |
| **答辩 / 汇报 PPT（16:9 宽屏）** | `1200–1280px` | `16:9` | `12px`（投影远距可读） | `ppt-16x9` / `ppt_wide` |
| **展板 / 复杂全景系统海报** | `1440–1600px` | `16:10` | `11px` | `poster` |

## 4. 黑白/灰度打印安全规范（B&W Print-Safe）

课程设计、毕业论文与期刊审稿常需黑白打印，设计时必须满足**去色后依然 100% 可辨识**：
1. **双重编码原则**：切勿仅靠色相区分状态——核心模块采用 `1.8px` 实线粗边框 + 实心徽章，常规模块用 `1.2px` 中性细边框，弱关联/异常/旧方案用 `dashed` 虚线边框 + 文字徽章（如 `[瓶颈]` / `[核心]`）。
2. **明度阶梯对比**：正文与背景对比度 `>= 7:1`（`#0F172A` on `#FFFFFF`），浅底标签文字对比度 `>= 4.5:1`，避免浅灰字配浅灰底。
3. **线条与图例分化**：在架构图中用“实线粗箭头 vs 虚线细箭头 vs 双向箭头”区分控制流与数据流；在数据统计图中优先开启 `plot_theme.py` 的 `bw_safe=True`（自动附带 `HATCHES` 柱纹、`LINESTYLES` 线型与 `MARKERS` 标记）。
4. **快速自检**：在浏览器 DevTools 或导出后临时叠加 `filter: grayscale(100%)`，若所有层级与主次仍一眼分明，即通过黑白打印校验。

## 5. Visual Craft v3.3 核心资产速查

| 资产路径 | 用途说明 |
| :--- | :--- |
| `references/svg_icons.md` | 42 枚统一线性内联 SVG 图标库（`viewBox="0 0 24 24"`, `stroke-width="1.7"`，6 大领域分类），彻底替代廉价 Emoji |
| `templates/01_overview_hero_cutaway.html` | 原型 1：宏观微轨 + 居中核心显微解剖 + 底部信号总线（适合端边云/系统总览） |
| `templates/02_layered_side_pillars.html` | 原型 2：四层解耦堆栈 + 左右贯穿安全/可观测双柱（适合微服务/云原生/IoT 平台） |
| `templates/03_spatial_callout_overlay.html` | 原型 3：等轴测空间剖面 / AI 无字 3D 底图槽位 + DOM 自动编号引线与参数卡（混合管线首选） |
| `templates/04_split_before_after.html` | 原型 4：低饱和传统痛点（瓶颈标）vs 主色优化闭环（量化收益徽章 + 对比微曲线） |
| `templates/05_protocol_frame_sequence.html` | 原型 5：协议字节位域分段展开 + 三端时序交互 + 状态机跃迁与占空比微波形 |
| `templates/06_hub_spoke_ecosystem.html` | 原型 6：中心决策枢纽辐射 + 六大语义场景节点（带双向流向胶囊标签） |
| `scripts/svg_connectors.js` | 零依赖 DOM 自动锚点连线引擎（`VisualConnectors.drawLinks / drawFunnel / drawBus`），消除手工坐标错位 |
| `references/cad_components.md` | GB/T 4457 & ISO 128 CAD 工程制图规范手册（6 种剖面斜线、公差尺寸线、中心线、剖切面与比例尺） |
| `templates/07_latex_tikz_block_diagram.html` | 原型 7：LaTeX/TikZ 极简科研闭环控制与算法框图（纯白无阴影、1px 细黑线、Times+宋体斜体公式） |
| `templates/08_hand_drawn_whiteboard.html` | 原型 8：真人手绘白板架构草图（离线 Rough-SVG 双笔描边 + 铅笔斜线底纹，零 AI 味） |
| `templates/09_cad_engineering_blueprint.html` | 原型 9：真实 CAD 双视图工程剖面图（45°/-45° 剖面填充、公差尺寸、中心线、A–A 剖切面、比例尺与标题栏） |
| `scripts/rough_sketch.js` | 零依赖离线手绘白板引擎（`VisualSketch.applyToCanvas`），支持 `--theme hand-drawn-sketch` 一键转手绘 |
| `scripts/cad_drafting.js` | 零依赖 GB/T & ISO CAD 制图库（`VisualCAD.ensureDefs / drawDimension / drawCenterline / drawSectionLine / drawLeader / drawScaleBar`） |
| `scripts/build_drawio.py` | JSON 规范一键转克制配色、微软雅黑 `.drawio`（mxGraph XML）可编辑源文件（支持自动布局与 `--demo`） |

## 6. 混合管线速览：AI 无字 3D 底图 + 矢量精准中文标注层

需要真实 3D 硬件/空间立体感但严禁 AI 中文乱码时，直接基于 `templates/03_spatial_callout_overlay.html` 施工：
1. 用 `image-generator` 生成纯图形无字底图，Prompt 必含：
   `clean architectural isometric cutaway illustration, soft studio daylight, pale slate and glacial blue palette, pure white background, strictly NO TEXT, NO LETTERS, NO NUMBERS, NO LABELS, NO WATERMARKS`
2. 取消注释模板内的 `<img class="ai-base-img" src="..." />` 并移除 `.iso-placeholder`，按锚点百分比调整 `data-ax` / `data-ay`，最后运行 `render_visual.py --pdf` 导出 3x 高清 PNG 与单页矢量 PDF。
