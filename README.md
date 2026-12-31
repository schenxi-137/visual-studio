# Visual Studio Plugin (`v3.3.0`)

> **面向课程设计、毕业论文、学术期刊、技术博客与答辩 PPT 的顶刊级去 AI 味作图引擎**  
> 一套跨平台零依赖内核，双版本原生打包支持 **Antigravity (AGY)** 与 **DeepSeek Harness (DSH)**。

Visual Studio 针对 AI 作图常见的六大顽疾——**裸 Mermaid 简陋、默认 Matplotlib 土气、多列彩虹色卡、等宽纯文字方框堆砌、论文插图带 PPT 海报外壳与营销八股文、PDF 导出多出空白第二页**——提供从**9 大非对称/科研/手绘/CAD 模板、7 套克制配色、`--bare` 纯论文脱壳模式、离线手绘白板与 CAD 制图组件、Origin 风格科研数据图配方、可编辑 `.drawio` 到 8 项自动化双重质检**的完整闭环。

---

## v3.3.0 核心特性（四大去 AI 味全面升级）

- **方向 1 · 纯论文内核模式（`--bare` + Origin `paper_strict=True`）**：
  - `render_visual.py --bare` 在页面布局前一键剥离海报大标题、英文 Kicker、副标题、底注与点阵底纹，仅输出纯净图体直接嵌入 Word/LaTeX `\caption`，支持按场景三层自动判定 + 2 秒无损开关。
  - `plot_theme.apply_theme("tikz", paper_strict=True)` 启用纯正 **Origin / MATLAB / IEEE** 风格：四边细黑框、向内主刻度 + **向内次刻度线（`minor ticks`）**、紧凑直角黑框图例、自动隐藏图内大标题，并提供 `add_panel_label(ax, "(a)")` 子图角标。
- **方向 2 · 去 AI 八股文纪律与 8 项自动 QA**：
  - `render_visual.py` 升级为 **8 项 QA**：除截断、越界、卡片重叠、过小字体、彩虹色警告、破损图片外，新增**单节点平均/最大字数统计**、**中英文 AI 营销套话扫描（`ai_cliche_count`）**与**论文模式装饰小胶囊告警（`paper_tag_pill_warning`）**。
- **方向 3 · 零依赖离线手绘白板风（`hand-drawn-sketch` + 模板 08）**：
  - 内置纯离线、确定性随机种子的 `scripts/rough_sketch.js`（零 CDN 依赖），新增第 7 套主题 **`hand-drawn-sketch`**（双笔微抖描边 + 铅笔斜线底纹）与模板 `08_hand_drawn_whiteboard.html`，任意模板均可通过 `--theme hand-drawn-sketch` 3 秒转手绘；`build_drawio.py` 同步支持 Draw.io 原生 `sketch=1` 手绘模式。
- **方向 4 · 真实 CAD 工程制图微组件库（`cad_drafting.js` + 模板 09）**：
  - 内置 GB/T 4457 & ISO 128 规范的 `scripts/cad_drafting.js` 与 `references/cad_components.md`：6 种标准 `<pattern>` 剖面斜线填充（45° 金属、-45° 配合件、交叉绝热层、硅胶垫片、混凝土、PCB）、带间隙与出头的公差尺寸标注线（`160 ±0.2`）、中心点画线（`— · —`）、`A–A` 剖切面、ISO 128 折线引出、比例尺与指北针，配套双视图模板 `09_cad_engineering_blueprint.html`。
- **9 大反单调构图模板 + 42 枚线性 SVG 图标 + 8 大顶刊数据图配方**：
  - 覆盖端边云显微解剖、四层堆栈+双侧柱、等轴测空间/AI 无字 3D 混合图、前后对照、协议字节位域+时序、中心辐射生态、LaTeX/TikZ 极简框图、手绘白板草图、CAD 双视图工程剖面。

---

## 仓库结构

```text
visual-studio-plugin/
├── core/visual-craft/          # 单一真相源（跨平台脚本、9 套模板、42 枚图标、CAD 组件、手绘引擎）
├── packages/
│   ├── agy/                    # Antigravity (AGY) 独立插件包（plugin.json + rules + skill）
│   └── dsh/                    # DeepSeek Harness (DSH) 独立插件包（零依赖 Cordis 插件 + 原生 Skill + AGENTS.md）
├── scripts/
│   └── sync_and_pack.py        # 同步 core/ 至双版本、隐私扫描并打包 Release ZIP
├── requirements.txt            # Python 依赖清单
├── LICENSE                     # MIT License
└── README.md
```

---

## 环境准备（AGY 与 DSH 共用）

需要 **Python 3.10+** 以及本机 **Chrome / Edge / Chromium**（若本机未装浏览器，可额外运行 `python -m playwright install chromium`）：

```bash
pip install -r requirements.txt
python core/visual-craft/scripts/doctor.py
```

---

## 安装指南

### 1. Antigravity (AGY) 版本

- **方式 A（Release 压缩包）**：下载 `visual-studio-agy-v3.3.0.zip`，解压至 `~/.gemini/config/plugins/visual-studio/`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\visual-studio\`）。
- **方式 B（从本仓库直接复制）**：将 `packages/agy/` 目录完整复制到 `~/.gemini/config/plugins/visual-studio/`。
- Antigravity 自动发现并启用插件，下一轮对话起自然语言自动触发。详见 [packages/agy/README.md](./packages/agy/README.md)。

### 2. DeepSeek Harness (DSH) 版本

支持 **轻量 Skill 直装** 与 **标准 Cordis 运行时插件** 两种模式：

- **方式 A（轻量 Skill 直装，5 秒可用）**：
  1. 将 `packages/dsh/skills/visual-craft/` 复制到 `~/.dsh/skills/visual-craft/`；
  2. 将 `packages/dsh/AGENTS.md` 内容复制或追加到 `~/.dsh/AGENTS.md`。
- **方式 B（Cordis 插件注册 4 个原生工具）**：
  ```bash
  dsh plugin --profile web add <仓库路径或 GitHub URL>/packages/dsh
  ```
  安装后直接为 DeepSeek 注册 `visual_render_html`（支持 `theme` 与 `bare`）、`visual_build_drawio`、`visual_list_assets`、`visual_doctor` 四个结构化工具。详见 [packages/dsh/README.md](./packages/dsh/README.md)。

---

## 维护者打包命令

```bash
python scripts/sync_and_pack.py
```

---

## License

[MIT License](./LICENSE)
