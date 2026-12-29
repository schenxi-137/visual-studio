# Visual Studio Plugin (`v3.2.0`)

> **面向课程设计、毕业论文、学术期刊与答辩 PPT 的顶刊级 AI 作图引擎**  
> 一套跨平台内核，双版本原生打包支持 **Antigravity (AGY)** 与 **DeepSeek Harness (DSH)**。

Visual Studio 针对 AI 作图常见的五大顽疾——**裸 Mermaid 简陋、默认 Matplotlib 土气、多列彩虹色卡罗列、等宽纯文字方框堆砌、PDF 导出多出空白第二页**——提供从**非对称构图模板、克制配色系统、矢量图标、自动连线、顶刊数据图配方、可编辑 `.drawio` 生成到自动化双重质检**的完整闭环。

---

## 核心特性

- **75 / 18 / 7 克制学术配色 + 硬核 LaTeX/TikZ 论文风**：提供 `academic-blueprint`、`editorial-swiss`、`soft-bento`、`warm-paper`、`tech-slate-dark` 与全新 **`latex-tikz-minimal`**（纯白无阴影、1px 细黑线、Times+宋体、TikZ 燕尾正交箭头，彻底告别“像 AI 生成图”质疑）六套主题，并支持 `render_visual.py --theme` **同一份源码 3 秒一键无损换肤**。
- **7 大反单调构图模板（`templates/`）**：全景微轨 + 核心显微解剖、四层堆栈 + 安全/观测双柱、等轴测空间剖面 / AI 无字 3D 底图引线叠层、传统痛点 vs 优化闭环对照、协议字节位域 + 时序微波形、中心决策枢纽辐射生态、**LaTeX/TikZ 极简算法与闭环控制框图**。
- **42 枚统一线性 SVG 图标 + 零依赖自动连线库**：覆盖软件云服务、AI 数据、物联网硬件、冷链工业医疗、安全监控、工作流 6 大类；`svg_connectors.js` 自动按 DOM 边界绘制贝塞尔、圆角正交线、展开漏斗与贯穿总线，彻底消除箭头错位。
- **跨平台 3x PNG + 精确单页无痕矢量 PDF + 6 项自动 QA**：`render_visual.py` 自动探测 Windows / macOS / Linux 本机 Chrome / Edge / Chromium（或回退 Playwright 内置浏览器），支持 `--batch` 单浏览器实例极速批渲染、Word / LaTeX / PPT 版幅预设，以及截断、越界、卡片重叠、过小字体、彩虹多色、破损图片 6 项自动体检。
- **8 大出版级 Python 数据图配方（含 `tikz` 向内刻度线与黑白打印安全）**：`plot_theme.py` + `chart_recipes.py` 一键出图（消融柱图、收敛置信带、分组对比、混淆矩阵/热力图、多维雷达、帕累托前沿、小提琴箱线分布、双轴/分栏时序遥测），新增 **`tikz` 主题**（四边细黑框 + 向内刻度线 + Times/宋体衬线）及 `bw_safe=True` 黑白纹理模式，导出无痕 300 DPI PNG/SVG/PDF。
- **可编辑 `.drawio` 生成器 + 环境体检工具**：`build_drawio.py` 将结构化 JSON 一键转成克制配色、微软雅黑 `.drawio` 源文件；`doctor.py` 一键检查运行环境与中文字体。

---

## 仓库结构

```text
visual-studio-plugin/
├── core/visual-craft/          # 单一真相源（跨平台脚本、6 套模板、42 枚图标、设计 Token）
├── packages/
│   ├── agy/                    # Antigravity (AGY) 独立插件包（plugin.json + rules + skill）
│   └── dsh/                    # DeepSeek Harness (DSH) 独立插件包（Cordis 插件 + 原生 Skill + AGENTS.md）
├── scripts/
│   └── sync_and_pack.py        # 同步 core/ 至双版本并打包 GitHub Release ZIP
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

- **方式 A（使用 Release 压缩包）**：下载 `visual-studio-agy-v3.2.0.zip`，解压至 `~/.gemini/config/plugins/visual-studio/`（Windows 为 `%USERPROFILE%\.gemini\config\plugins\visual-studio\`）。
- **方式 B（从本仓库直接复制）**：将 `packages/agy/` 目录完整复制到 `~/.gemini/config/plugins/visual-studio/`。
- Antigravity 语言服务器会自动发现并启用该插件，下一轮对话起即可自然语言自动触发。详见 [packages/agy/README.md](./packages/agy/README.md)。

### 2. DeepSeek Harness (DSH) 版本

支持 **轻量 Skill 直装** 与 **标准 Cordis 运行时插件** 两种模式：

- **方式 A（轻量 Skill 直装，5 秒可用）**：
  1. 将 `packages/dsh/skills/visual-craft/` 复制到 `~/.dsh/skills/visual-craft/`；
  2. 将 `packages/dsh/AGENTS.md` 内容复制或追加到 `~/.dsh/AGENTS.md`。
  3. 重开 DSH 会话即可通过自然语言关键词自动触发，或输入 `/visual-craft` 显式调用。
- **方式 B（Cordis 插件注册原生工具）**：
  ```bash
  dsh plugin --profile desktop add <你的仓库路径或 GitHub URL>/packages/dsh
  # 或 Web Profile：
  dsh plugin --profile web add <你的仓库路径或 GitHub URL>/packages/dsh
  ```
  安装后直接为 DeepSeek 注册 `visual_render_html`、`visual_build_drawio`、`visual_list_assets`、`visual_doctor` 四个结构化工具。详见 [packages/dsh/README.md](./packages/dsh/README.md)。

---

## 维护者打包命令

修改 `core/visual-craft/` 后，运行一条命令即可同步双版本、执行隐私/清单检查并重新生成 `dist/` 下的 Release 压缩包：

```bash
python scripts/sync_and_pack.py
```

---

## License

[MIT License](./LICENSE)
