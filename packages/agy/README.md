# Visual Studio 作图引擎 · Antigravity (AGY) 版 (`v3.3.0`)

面向 **Google Antigravity** 的完整插件包，开箱即用，支持自然语言自动触发、Swarm 子代理作图透传、内置 `image-generator` 3D 混合管线与 `generative_ui` 交互预览。

## 安装步骤

1. 安装 Python 依赖并检查环境：
   ```bash
   pip install playwright matplotlib seaborn numpy pillow pymupdf
   python skills/visual-craft/scripts/doctor.py
   ```
   *(若本机未安装 Chrome / Edge / Chromium，补充执行 `python -m playwright install chromium`。)*
2. 将本目录（`packages/agy/`）完整复制到 Antigravity 全局插件目录：
   - **Windows**：`%USERPROFILE%\.gemini\config\plugins\visual-studio\`
   - **macOS / Linux**：`~/.gemini/config/plugins/visual-studio/`
3. Antigravity 语言服务器会自动发现并启用该插件；之后直接用自然语言提出作图需求即可自动生效。

## 目录结构

```text
visual-studio/
├── plugin.json               # AGY 插件清单 (v3.3.0)
├── assets/logo.svg           # 插件图标
├── rules/AGENTS.md           # 全局常驻作图路由与去 AI 味审美规则
└── skills/visual-craft/      # 完整技能手册、9 大模板、42 枚图标、CAD 组件与跨平台脚本
```
