/**
 * @module dsh-visual-studio
 *
 * Zero-dependency DeepSeek Harness (Cordis) runtime plugin for Visual Studio v3.3.
 * Registers:
 *   1. Four native structured tools on `ctx.tools`:
 *      - visual_doctor        : verify Python, Playwright, browser, Matplotlib, PyMuPDF & CJK fonts
 *      - visual_list_assets   : return exact paths to 9 templates, 42 SVG icons, CAD kit, 8 chart recipes & scripts
 *      - visual_render_html   : render HTML/SVG (single/batch) to 3x PNG, 1-page PDF & 8-point QA_REPORT (supports --theme & --bare)
 *      - visual_build_drawio  : build restrained .drawio mxGraph XML (including TikZ & native sketch=1 whiteboard themes)
 *   2. Bundled skill provider on `ctx.skills` (auto-expands `<SKILL_DIR>` to real installed path).
 */

import { execFile } from 'node:child_process';
import { existsSync, readdirSync, writeFileSync, unlinkSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

const execFileAsync = promisify(execFile);
const PKG_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const SKILL_DIR = join(PKG_ROOT, 'skills', 'visual-craft');
const SKILL_DIR_POSIX = SKILL_DIR.replaceAll('\\', '/');
const SCRIPTS_DIR = join(SKILL_DIR, 'scripts');
const BUNDLED_SKILL_RANK = 600;
const PROVIDER_NAME = 'visual-studio';

export const name = 'dsh-visual-studio';
export const inject = ['tools', 'skills'] as const;

export interface PluginConfig {
  pythonPath?: string;
  timeoutMs?: number;
  tools?: boolean;
  skill?: boolean;
  rank?: number;
  providerName?: string;
}

const OUTPUT_SCHEMA = {
  type: 'object',
  additionalProperties: false,
  properties: {
    content: { type: 'string', description: 'Tool execution output or JSON report.' },
  },
  required: ['content'],
};

const renderTextOutput = (_args: unknown, value: { content: string }) => [
  { type: 'text', text: value?.content ?? '' },
];

async function runPython(pythonCmd: string, scriptName: string, args: string[], timeoutMs: number): Promise<string> {
  const scriptPath = join(SCRIPTS_DIR, scriptName);
  if (!existsSync(scriptPath)) {
    throw new Error(`Bundled script not found: ${scriptPath}`);
  }
  const { stdout, stderr } = await execFileAsync(pythonCmd, [scriptPath, ...args], {
    timeout: timeoutMs,
    maxBuffer: 10 * 1024 * 1024,
    windowsHide: true,
  });
  const out = (stdout || '').trim();
  const err = (stderr || '').trim();
  return err ? `${out}\n[stderr]\n${err}`.trim() : out;
}

async function loadBundledSkill() {
  const skillMdPath = join(SKILL_DIR, 'SKILL.md');
  const raw = await readFile(skillMdPath, 'utf-8');
  const match = raw.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/);
  const body = (match ? match[2] : raw)
    .replaceAll('<SKILL_DIR>', SKILL_DIR_POSIX)
    .replaceAll('${SKILL_DIR}', SKILL_DIR_POSIX);
  const description =
    '顶刊级架构图、流程图、课程设计/论文配图与学术实验数据可视化引擎（Visual Studio v3.3）：9 套克制模板（含 LaTeX/TikZ、离线手绘白板与 GB/T CAD 工程剖面）、--bare 纯论文脱壳、8 项 DOM/反八股文 QA、Origin 风格次刻度数据图配方及 .drawio 生成器。';

  return {
    name: 'visual-craft',
    description,
    whenToUse:
      'Use whenever drawing, redesigning, or polishing architecture diagrams, flowcharts, roadmaps, spatial layouts, CAD cross-sections, whiteboard sketches, protocol frames, academic plots, or Draw.io files.',
    metadata: { version: '3.3.0', plugin: 'dsh-visual-studio' },
    resourceBase: SKILL_DIR_POSIX,
    locator: skillMdPath.replaceAll('\\', '/'),
    path: skillMdPath.replaceAll('\\', '/'),
    content: body,
  };
}

function createSkillProvider(providerName: string, rank: number) {
  let cached: Awaited<ReturnType<typeof loadBundledSkill>> | null = null;
  async function ensureLoaded() {
    if (!cached) cached = await loadBundledSkill();
    return cached;
  }
  return {
    name: providerName,
    async list() {
      const row = await ensureLoaded();
      return [
        {
          name: row.name,
          description: row.description,
          invocation: { modelInvocable: true, userInvocable: true },
          provider: providerName,
          source: 'bundled',
          resourceBase: row.resourceBase,
          rank,
          locator: row.locator,
          metadata: row.metadata,
        },
      ];
    },
    async get(candidate: string | { name?: string }) {
      const wanted = typeof candidate === 'string' ? candidate : candidate?.name || 'visual-craft';
      const row = await ensureLoaded();
      if (wanted !== row.name) return undefined;
      return {
        name: row.name,
        description: row.description,
        whenToUse: row.whenToUse,
        metadata: row.metadata,
        invocation: { modelInvocable: true, userInvocable: true },
        provider: providerName,
        source: 'bundled',
        resourceBase: row.resourceBase,
        content: row.content,
        path: row.path,
      };
    },
  };
}

export function apply(
  ctx: {
    tools?: { register: (tool: Record<string, unknown>) => void };
    skills?: { registerProvider: (factory: () => unknown) => void };
  },
  config: PluginConfig = {}
): void {
  const pythonCmd = config.pythonPath || (process.platform === 'win32' ? 'python' : 'python3');
  const timeoutMs = config.timeoutMs ?? 120_000;

  if (config.tools !== false && ctx.tools) {
    ctx.tools.register({
      name: 'visual_doctor',
      description:
        'Check Visual Studio v3.3 runtime environment (Python, Playwright, Chrome/Edge/Chromium, Matplotlib, PyMuPDF, and CJK fonts).',
      parameters: {
        type: 'object',
        properties: {
          json: { type: 'boolean', description: 'Return machine-readable JSON output (default true).' },
        },
      },
      timeoutMs,
      output: { schema: OUTPUT_SCHEMA, render: renderTextOutput },
      execute: async (args: { json?: boolean } = {}) => {
        const flags = args.json === false ? [] : ['--json'];
        return { content: await runPython(pythonCmd, 'doctor.py', flags, timeoutMs) };
      },
      isConcurrencySafe: () => true,
    });

    ctx.tools.register({
      name: 'visual_list_assets',
      description:
        'Return exact absolute paths to bundled Visual Studio v3.3 templates (9 archetypes including TikZ, hand-drawn sketch & CAD), SVG icon catalog (42 icons), CAD drafting components, design tokens, and Python/JS scripts.',
      parameters: { type: 'object', properties: {} },
      timeoutMs: 30_000,
      output: { schema: OUTPUT_SCHEMA, render: renderTextOutput },
      execute: async () => {
        const templatesDir = join(SKILL_DIR, 'templates');
        const templates = existsSync(templatesDir)
          ? readdirSync(templatesDir)
              .filter((f) => f.endsWith('.html'))
              .sort()
              .map((f) => join(templatesDir, f).replaceAll('\\', '/'))
          : [];
        const payload = {
          version: '3.3.0',
          skill_dir: SKILL_DIR_POSIX,
          skill_md: join(SKILL_DIR, 'SKILL.md').replaceAll('\\', '/'),
          design_tokens: join(SKILL_DIR, 'references', 'design_tokens.md').replaceAll('\\', '/'),
          svg_icons: join(SKILL_DIR, 'references', 'svg_icons.md').replaceAll('\\', '/'),
          cad_components: join(SKILL_DIR, 'references', 'cad_components.md').replaceAll('\\', '/'),
          scripts: {
            render_visual: join(SCRIPTS_DIR, 'render_visual.py').replaceAll('\\', '/'),
            svg_connectors: join(SCRIPTS_DIR, 'svg_connectors.js').replaceAll('\\', '/'),
            rough_sketch: join(SCRIPTS_DIR, 'rough_sketch.js').replaceAll('\\', '/'),
            cad_drafting: join(SCRIPTS_DIR, 'cad_drafting.js').replaceAll('\\', '/'),
            plot_theme: join(SCRIPTS_DIR, 'plot_theme.py').replaceAll('\\', '/'),
            chart_recipes: join(SCRIPTS_DIR, 'chart_recipes.py').replaceAll('\\', '/'),
            build_drawio: join(SCRIPTS_DIR, 'build_drawio.py').replaceAll('\\', '/'),
            doctor: join(SCRIPTS_DIR, 'doctor.py').replaceAll('\\', '/'),
          },
          templates,
          themes: [
            'academic-blueprint',
            'editorial-swiss',
            'soft-bento',
            'warm-paper',
            'tech-slate-dark',
            'latex-tikz-minimal',
            'hand-drawn-sketch',
          ],
          chart_recipes: [
            'ablation_bar',
            'convergence_band',
            'grouped_bar',
            'confusion_heatmap',
            'radar_profile',
            'pareto_scatter',
            'distribution_compare',
            'telemetry_dual',
          ],
        };
        return { content: JSON.stringify(payload, null, 2) };
      },
      isConcurrencySafe: () => true,
    });

    ctx.tools.register({
      name: 'visual_render_html',
      description:
        'Render HTML or SVG diagram(s) via Playwright headless Chrome/Edge into high-DPI PNG, exact 1-page vector PDF, and 8-point DOM/anti-AI-fluff QA_REPORT. Supports --theme instant re-skinning and --bare pure paper mode.',
      parameters: {
        type: 'object',
        properties: {
          input: { type: 'string', description: 'Single input .html or .svg file path.' },
          output: { type: 'string', description: 'Single output .png file path.' },
          batch: { type: 'string', description: 'Directory or glob for single-browser batch rendering.' },
          out_dir: { type: 'string', description: 'Output directory for batch mode.' },
          preset: {
            type: 'string',
            enum: ['auto', 'word-full', 'word-half', 'ppt-16x9', 'ieee-single', 'ieee-double', 'poster'],
            description: 'Target medium sizing preset (default word-full).',
          },
          selector: { type: 'string', description: 'CSS selector for diagram container (default #canvas).' },
          pdf: { type: 'boolean', description: 'Export exact 1-page metadata-clean vector PDF alongside PNG.' },
          extract_svg: { type: 'boolean', description: 'Extract primary standalone <svg> to .svg file.' },
          bundle_images: { type: 'boolean', description: 'Inline local file:// images as base64.' },
          transparent: { type: 'boolean', description: 'Render PNG with transparent background.' },
          bare: {
            type: 'boolean',
            description: 'Pure paper/kernel mode (--bare): hide poster header, kicker, subtitle, watermark and dot grid for Word/LaTeX captions.',
          },
          theme: {
            type: 'string',
            enum: [
              'academic-blueprint',
              'editorial-swiss',
              'soft-bento',
              'warm-paper',
              'tech-slate-dark',
              'latex-tikz-minimal',
              'hand-drawn-sketch',
            ],
            description: 'Optional runtime data-theme override for instant re-skinning (e.g. latex-tikz-minimal, hand-drawn-sketch).',
          },
        },
      },
      timeoutMs,
      output: { schema: OUTPUT_SCHEMA, render: renderTextOutput },
      execute: async (args: {
        input?: string;
        output?: string;
        batch?: string;
        out_dir?: string;
        preset?: string;
        selector?: string;
        pdf?: boolean;
        extract_svg?: boolean;
        bundle_images?: boolean;
        transparent?: boolean;
        bare?: boolean;
        theme?: string;
      }) => {
        const cli: string[] = [];
        if (args.batch) {
          cli.push('--batch', args.batch);
          if (args.out_dir) cli.push('--out-dir', args.out_dir);
        } else {
          if (!args.input || !args.output) {
            throw new Error('Provide either (input + output) or batch.');
          }
          cli.push('--input', args.input, '--output', args.output);
        }
        cli.push('--preset', args.preset || 'word-full');
        if (args.selector) cli.push('--selector', args.selector);
        if (args.pdf) cli.push('--pdf');
        if (args.extract_svg) cli.push('--extract-svg');
        if (args.bundle_images) cli.push('--bundle-images');
        if (args.transparent) cli.push('--transparent');
        if (args.bare) cli.push('--bare');
        if (args.theme) cli.push('--theme', args.theme);
        return { content: await runPython(pythonCmd, 'render_visual.py', cli, timeoutMs) };
      },
      isConcurrencySafe: () => true,
    });

    ctx.tools.register({
      name: 'visual_build_drawio',
      description:
        'Generate an editable restrained-palette Microsoft-YaHei .drawio (mxGraph XML) diagram from a JSON spec file or inline JSON string.',
      parameters: {
        type: 'object',
        properties: {
          output: { type: 'string', description: 'Destination .drawio file path.' },
          input_json_path: { type: 'string', description: 'Path to JSON spec file (lanes, nodes, edges).' },
          spec_json: { type: 'string', description: 'Inline JSON spec string.' },
          theme: {
            type: 'string',
            enum: [
              'academic-blueprint',
              'editorial-swiss',
              'soft-bento',
              'warm-paper',
              'tech-slate-dark',
              'latex-tikz-minimal',
              'hand-drawn-sketch',
            ],
            description: 'Restrained visual theme override (supports latex-tikz-minimal & native sketch=1 hand-drawn-sketch).',
          },
          demo: { type: 'boolean', description: 'Generate built-in demo .drawio when no spec is supplied.' },
        },
        required: ['output'],
      },
      timeoutMs,
      output: { schema: OUTPUT_SCHEMA, render: renderTextOutput },
      execute: async (args: {
        output: string;
        input_json_path?: string;
        spec_json?: string;
        theme?: string;
        demo?: boolean;
      }) => {
        const cli: string[] = ['--output', args.output];
        let tmpPath: string | null = null;
        try {
          if (args.demo) {
            cli.push('--demo');
          } else if (args.input_json_path) {
            cli.push('--input', args.input_json_path);
          } else if (args.spec_json) {
            tmpPath = join(tmpdir(), `dsh-visual-spec-${Date.now()}.json`);
            writeFileSync(tmpPath, args.spec_json, 'utf-8');
            cli.push('--input', tmpPath);
          } else {
            throw new Error('Provide input_json_path, spec_json, or demo=true.');
          }
          if (args.theme) cli.push('--theme', args.theme);
          return { content: await runPython(pythonCmd, 'build_drawio.py', cli, timeoutMs) };
        } finally {
          if (tmpPath && existsSync(tmpPath)) {
            try { unlinkSync(tmpPath); } catch { /* ignore cleanup error */ }
          }
        }
      },
      isConcurrencySafe: () => true,
    });
  }

  if (config.skill !== false && ctx.skills && typeof ctx.skills.registerProvider === 'function') {
    const providerName =
      typeof config.providerName === 'string' && config.providerName !== '' ? config.providerName : PROVIDER_NAME;
    const rank = Number.isInteger(config.rank) && (config.rank as number) > 0 ? (config.rank as number) : BUNDLED_SKILL_RANK;
    ctx.skills.registerProvider(() => createSkillProvider(providerName, rank));
  }
}
