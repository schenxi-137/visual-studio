# Visual Studio 作图引擎 · DeepSeek Harness (DSH) 版 (`v3.3.0`)

面向 **DeepSeek Harness (DSH)** 的双模式插件包：既支持 **零构建轻量 Skill 直装**，也支持 **标准 Cordis 运行时插件**（向 DeepSeek 注册 4 个原生结构化工具）。

## 环境准备

```bash
pip install playwright matplotlib seaborn numpy pillow pymupdf
python skills/visual-craft/scripts/doctor.py
```

---

## 方式 A：轻量 Skill + 全局规则直装（推荐，5 秒生效）

1. 复制 `skills/visual-craft/` 到 `~/.dsh/skills/visual-craft/`（Windows 为 `%USERPROFILE%\.dsh\skills\visual-craft\`）。
2. 将本目录下的 `AGENTS.md` 复制或追加到 `~/.dsh/AGENTS.md`。
3. 新开一个 DSH 会话，直接说“画一张系统架构图 / 消融对比图”自动触发，或输入 `/visual-craft` 显式调用。

## 方式 B：标准 Cordis 运行时插件安装

将本目录（`packages/dsh/`）作为本地包或 GitHub 仓库注册进 DSH Profile：

```bash
# Desktop Profile
dsh plugin --profile desktop add ./packages/dsh

# Web Profile
dsh plugin --profile web add ./packages/dsh
```

*(Windows PowerShell 如遇执行策略限制 `dsh.ps1`，改用 `dsh.cmd` 或 `cmd /c dsh ...`。)*

启用后自动注册以下 4 个原生工具：
- `visual_doctor` — 一键检查 Python / 浏览器 / 依赖 / 中文字体环境
- `visual_list_assets` — 返回内置 9 大模板、42 枚图标、CAD 工程制图组件、8 大数据图配方与脚本路径
- `visual_render_html` — 单图/批量渲染 HTML/SVG 为 3x PNG + 精确单页无痕矢量 PDF + 8 项 DOM/文本 QA（支持 `--theme` 换肤与 `--bare` 纯论文脱壳模式）
- `visual_build_drawio` — 由 JSON 规范生成克制配色 `.drawio` 源文件（支持 `latex-tikz-minimal` 与原生 `sketch=1` 手绘白板主题）
