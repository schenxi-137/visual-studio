/**
 * @module dsh-visual-studio
 *
 * DeepSeek Harness (Cordis) runtime plugin for Visual Studio v3.1.
 * Registers four structured tools backed by the bundled cross-platform Python/Playwright suite:
 *   - visual_doctor        : verify Python, Playwright, browser, Matplotlib, PyMuPDF & CJK fonts
 *   - visual_list_assets   : list bundled 6 templates, 42 SVG icons, 8 chart recipes & exact paths
 *   - visual_render_html   : render HTML/SVG (single or batch) to 3x PNG, 1-page PDF & 6-point QA_REPORT
 *   - visual_build_drawio  : build restrained Microsoft-YaHei .drawio mxGraph XML from JSON spec
 */

import { execFile } from 'node:child_process';
import { existsSync, readdirSync, writeFileSync, unlinkSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import { defineTool } from '@deepseek-ai/dsh-tools';

const execFileAsync = promisify(execFile);
const PKG_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const SKILL_DIR = join(PKG_ROOT, 'skills', 'visual-craft');
const SCRIPTS_DIR = join(SKILL_DIR, 'scripts');

export const name = 'dsh-visual-studio';
export const inject = ['tools'] as const;

export interface PluginConfig {
  pythonPath?: string;
  timeoutMs?: number;
}

const textOutput = {
  schema: {
    type: 'object',
    additionalProperties: false,
    properties: {
      content: { type: 'string', required: true, description: 'Human-readable tool output or JSON report.' },
    },
  },
  render: (_args: unknown, value: { content: string }) => [{ type: 'text', text: value.content }],
};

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

export function apply(ctx: { tools: { register: (tool: unknown) => void } }, config: PluginConfig = {}): void {
  const pythonCmd = config.pythonPath || (process.platform === 'win32' ? 'python' : 'python3');
  const timeoutMs = config.timeoutMs ?? 120_000;

  ctx.tools.register(
    defineTool({
      name: 'visual_doctor',
      description: 'Check Visual Studio v3.1 runtime environment (Python, Playwright, Chrome/Edge/Chromium, Matplotlib, PyMuPDF, and CJK fonts).',
      parameters: {
        json: { type: 'boolean', description: 'Return machine-readable JSON output (default true).' },
      },
      output: textOutput,
      execute: async (args: { json?: boolean }) => {
        const flags = args.json === false ? [] : ['--json'];
        return { content: await runPython(pythonCmd, 'doctor.py', flags, timeoutMs) };
      },
      isConcurrencySafe: () => true,
    })
  );

  ctx.tools.register(
    defineTool({
      name: 'visual_list_assets',
      description: 'Return exact absolute paths to bundled Visual Studio v3.1 templates (6 archetypes), SVG icon catalog (42 icons), design tokens, and Python/JS scripts.',
      parameters: {},
      output: textOutput,
      execute: async () => {
        const templatesDir = join(SKILL_DIR, 'templates');
        const templates = existsSync(templatesDir)
          ? readdirSync(templatesDir).filter((f) => f.endsWith('.html')).sort().map((f) => join(templatesDir, f))
          : [];
        const payload = {
          skill_dir: SKILL_DIR,
          skill_md: join(SKILL_DIR, 'SKILL.md'),
          design_tokens: join(SKILL_DIR, 'references', 'design_tokens.md'),
          svg_icons: join(SKILL_DIR, 'references', 'svg_icons.md'),
          scripts: {
            render_visual: join(SCRIPTS_DIR, 'render_visual.py'),
            svg_connectors: join(SCRIPTS_DIR, 'svg_connectors.js'),
            plot_theme: join(SCRIPTS_DIR, 'plot_theme.py'),
            chart_recipes: join(SCRIPTS_DIR, 'chart_recipes.py'),
            build_drawio: join(SCRIPTS_DIR, 'build_drawio.py'),
            doctor: join(SCRIPTS_DIR, 'doctor.py'),
          },
          templates,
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
    })
  );

  ctx.tools.register(
    defineTool({
      name: 'visual_render_html',
      description: 'Render HTML or SVG diagram(s) via Playwright headless Chrome/Edge into high-DPI PNG, exact 1-page vector PDF, and 6-point QA_REPORT (overflow, outside, overlap, tiny font, rainbow hue warning, broken images).',
      parameters: {
        input: { type: 'string', description: 'Single input .html or .svg file path (mutually exclusive with batch).' },
        output: { type: 'string', description: 'Single output .png file path (required when input is set).' },
        batch: { type: 'string', description: 'Directory or glob pattern for multi-figure single-browser batch rendering.' },
        out_dir: { type: 'string', description: 'Output directory for batch mode.' },
        preset: {
          type: 'string',
          enum: ['auto', 'word-full', 'word-half', 'ppt-16x9', 'ieee-single', 'ieee-double', 'poster'],
          description: 'Target medium sizing preset (default word-full).',
        },
        selector: { type: 'string', description: 'CSS selector for main diagram container (default #canvas).' },
        pdf: { type: 'boolean', description: 'Export exact 1-page metadata-clean vector PDF alongside PNG.' },
        extract_svg: { type: 'boolean', description: 'Also extract primary standalone <svg> to .svg file.' },
        bundle_images: { type: 'boolean', description: 'Inline local file:// images as base64 before rendering.' },
        transparent: { type: 'boolean', description: 'Render PNG with transparent background.' },
      },
      output: textOutput,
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
        return { content: await runPython(pythonCmd, 'render_visual.py', cli, timeoutMs) };
      },
      isConcurrencySafe: () => true,
    })
  );

  ctx.tools.register(
    defineTool({
      name: 'visual_build_drawio',
      description: 'Generate an editable restrained-palette Microsoft-YaHei .drawio (mxGraph XML) diagram from a JSON spec file or inline JSON string.',
      parameters: {
        output: { type: 'string', required: true, description: 'Destination .drawio file path.' },
        input_json_path: { type: 'string', description: 'Path to JSON spec file (lanes, nodes, edges).' },
        spec_json: { type: 'string', description: 'Inline JSON spec string (alternative to input_json_path).' },
        theme: {
          type: 'string',
          enum: ['academic-blueprint', 'editorial-swiss', 'soft-bento', 'warm-paper', 'tech-slate-dark'],
          description: 'Restrained visual theme override.',
        },
        demo: { type: 'boolean', description: 'Generate built-in demo .drawio when no spec is supplied.' },
      },
      output: textOutput,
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
    })
  );
}
