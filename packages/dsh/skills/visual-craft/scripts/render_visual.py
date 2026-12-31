#!/usr/bin/env python3
"""
Visual Studio v3.3 - High-DPI HTML/SVG Diagram Renderer & 8-Point Layout/Copy QA Checker.
Renders self-contained HTML or SVG files via Playwright + local Chrome/Edge
into crisp high-DPI PNG, exact-fit 1-page vector PDF, and optional extracted SVG,
with single-browser --batch mode, --bare pure paper/kernel mode, runtime --theme
re-skinning (including latex-tikz-minimal & offline hand-drawn-sketch), sizing
presets, local image bundling, and automated 8-point DOM/palette/image/copy QA.
"""

import argparse
import base64
import glob
import json
import math
import mimetypes
import os
import platform
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote, urlparse
from playwright.sync_api import sync_playwright

try:
    import pymupdf as _pymupdf
except ImportError:
    try:
        import fitz as _pymupdf
    except ImportError:
        _pymupdf = None


PRESETS = {
    "auto": {"width": 1280, "height": 900, "scale": 3.0},
    "word-full": {"width": 1200, "height": 800, "scale": 3.0},
    "word-half": {"width": 640, "height": 520, "scale": 3.0},
    "ppt-16x9": {"width": 1600, "height": 900, "scale": 2.5},
    "ieee-single": {"width": 525, "height": 420, "scale": 4.0},
    "ieee-double": {"width": 1080, "height": 640, "scale": 3.5},
    "poster": {"width": 1920, "height": 1280, "scale": 3.0},
}

SUPPORTED_EXTS = {".html", ".htm", ".svg"}

SUPPORTED_THEMES = [
    "academic-blueprint",
    "editorial-swiss",
    "soft-bento",
    "warm-paper",
    "tech-slate-dark",
    "latex-tikz-minimal",
    "hand-drawn-sketch",
]

TIKZ_OVERRIDE_CSS = """
:root[data-theme="latex-tikz-minimal"] {
  --bg: #FFFFFF !important;
  --grid-dot: transparent !important;
  --surface: #FFFFFF !important;
  --surface-muted: #F8FAFC !important;
  --card: #FFFFFF !important;
  --card-border: #1F2937 !important;
  --card-border-subtle: #4B5563 !important;
  --text: #111111 !important;
  --text-secondary: #1F2937 !important;
  --muted: #4B5563 !important;
  --primary: #111827 !important;
  --primary-mid: #1E3A5F !important;
  --primary-soft: #F1F5F9 !important;
  --primary-border: #111827 !important;
  --accent: #1E3A5F !important;
  --accent-soft: #F8FAFC !important;
  --accent-border: #1E3A5F !important;
  --line: #111111 !important;
  --shadow: none !important;
  --shadow-hero: none !important;
}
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
"""

SKETCH_OVERRIDE_CSS = """
:root[data-theme="hand-drawn-sketch"] {
  --bg: #FFFDF7 !important;
  --grid-dot: rgba(120, 113, 108, 0.14) !important;
  --surface: #FFFDF7 !important;
  --surface-muted: #F7F3E8 !important;
  --card: #FFFFFF !important;
  --card-border: #2C2A29 !important;
  --card-border-subtle: #57534E !important;
  --text: #1C1917 !important;
  --text-secondary: #44403C !important;
  --muted: #57534E !important;
  --primary: #1E40AF !important;
  --primary-mid: #2563EB !important;
  --primary-soft: #EFF6FF !important;
  --primary-border: #1E40AF !important;
  --accent: #C2410C !important;
  --accent-soft: #FFF7ED !important;
  --accent-border: #C2410C !important;
  --line: #292524 !important;
  --shadow: none !important;
  --shadow-hero: none !important;
}
html[data-theme="hand-drawn-sketch"] body,
html[data-theme="hand-drawn-sketch"] #canvas {
  background-color: #FFFDF7 !important;
  background-image: radial-gradient(rgba(120, 113, 108, 0.15) 1px, transparent 1px) !important;
  background-size: 20px 20px !important;
  font-family: "Segoe Print", "Comic Sans MS", "KaiTi", "STKaiti", "LXGW WenKai", "Microsoft YaHei", cursive, sans-serif !important;
  color: #1C1917 !important;
}
html[data-theme="hand-drawn-sketch"] #canvas * {
  box-shadow: none !important;
}
"""

BARE_OVERRIDE_CSS = """
html[data-bare="true"] body,
html[data-bare="true"] #canvas {
  background-image: none !important;
}
html[data-bare="true"] #canvas {
  padding: 16px 20px !important;
}
html[data-bare="true"] header.header,
html[data-bare="true"] .header,
html[data-bare="true"] .canvas-header,
html[data-bare="true"] .canvas-footer,
html[data-bare="true"] .viewport-footer,
html[data-bare="true"] .watermark,
html[data-bare="true"] .fig-tag,
html[data-bare="true"] .notation-bar .mono,
html[data-bare="true"] [data-bare-hide] {
  display: none !important;
}
"""


def find_browser_executable():
    """Cross-platform browser auto-detection (Windows / macOS / Linux + env override)."""
    env_browser = os.environ.get("VISUAL_STUDIO_BROWSER") or os.environ.get("CHROME_PATH")
    if env_browser and os.path.exists(env_browser):
        return env_browser

    system = platform.system()
    candidates = []
    if system == "Windows":
        local_app = os.environ.get("LOCALAPPDATA", "")
        candidates = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.join(local_app, r"Google\Chrome\Application\chrome.exe") if local_app else "",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        ]
    elif system == "Darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        ]
    else:
        for cmd in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"):
            found = shutil.which(cmd)
            if found:
                return found
        candidates = [
            "/usr/bin/google-chrome",
            "/usr/bin/chromium",
            "/usr/bin/chromium-browser",
        ]

    for candidate in candidates:
        if candidate and os.path.exists(candidate):
            return candidate
    return None


QA_JS = r"""
(selector) => {
  const target = document.querySelector(selector) || document.body;
  const tr = target.getBoundingClientRect();
  const overflows = [];
  const outside = [];
  const overlaps = [];
  const tinyFonts = [];
  const brokenImages = [];

  function describeEl(el) {
    const tag = (el.tagName || '').toLowerCase();
    const id = el.id ? '#' + el.id : '';
    const cls = typeof el.className === 'string' && el.className.trim()
      ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.')
      : '';
    const txt = (el.innerText || el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 28);
    return `${tag}${id}${cls}${txt ? `("${txt}")` : ''}`;
  }

  function isHidden(el, style) {
    if (style.display === 'none' || style.visibility === 'hidden') return true;
    const op = parseFloat(style.opacity);
    if (!Number.isNaN(op) && op <= 0.01) return true;
    return false;
  }

  function parseRgbString(str) {
    if (!str || str === 'none' || str === 'transparent') return null;
    const m = str.match(/rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,/\s]+([\d.]+))?\s*\)/i);
    if (!m) return null;
    const r = Math.min(255, Math.max(0, parseFloat(m[1])));
    const g = Math.min(255, Math.max(0, parseFloat(m[2])));
    const b = Math.min(255, Math.max(0, parseFloat(m[3])));
    const a = m[4] !== undefined ? parseFloat(m[4]) : 1.0;
    return { r, g, b, a };
  }

  function extractAllRgbFromCss(str) {
    if (!str || str === 'none') return [];
    const out = [];
    const re = /rgba?\(\s*[\d.]+[,\s]+[\d.]+[,\s]+[\d.]+(?:[,/\s]+[\d.]+)?\s*\)/gi;
    let m;
    while ((m = re.exec(str)) !== null) {
      const parsed = parseRgbString(m[0]);
      if (parsed) out.push(parsed);
    }
    return out;
  }

  function rgbToHslChroma(c) {
    const r = c.r / 255;
    const g = c.g / 255;
    const b = c.b / 255;
    const max = Math.max(r, g, b);
    const min = Math.min(r, g, b);
    const chroma = max - min;
    const l = (max + min) / 2;
    let s = 0;
    let h = 0;
    if (chroma > 1e-6) {
      s = chroma / (1 - Math.abs(2 * l - 1));
      if (max === r) h = 60 * (((g - b) / chroma) % 6);
      else if (max === g) h = 60 * ((b - r) / chroma + 2);
      else h = 60 * ((r - g) / chroma + 4);
      if (h < 0) h += 360;
    }
    const toHex = (v) => Math.round(v).toString(16).padStart(2, '0');
    const hex = `#${toHex(c.r)}${toHex(c.g)}${toHex(c.b)}`;
    return { h, s, l, chroma, hex };
  }

  function isSaturatedChromatic(c) {
    if (!c || c.a < 0.25) return null;
    const hc = rgbToHslChroma(c);
    // Reject near-black, near-white, and neutral slate/gray/stone tones
    if (hc.l <= 0.12 || hc.l >= 0.965) return null;
    const strong = hc.s >= 0.40 && hc.chroma >= 0.18;
    const pastelChromatic = hc.s >= 0.72 && hc.chroma >= 0.085;
    if (strong || pastelChromatic) {
      return hc;
    }
    return null;
  }

  function angDist(a, b) {
    const d = Math.abs(a - b);
    return Math.min(d, 360 - d);
  }

  const hueSamples = new Map();
  function recordColor(c, weight) {
    const hc = isSaturatedChromatic(c);
    if (!hc) return;
    const bin = Math.round(hc.h / 5) * 5 % 360;
    const prev = hueSamples.get(bin);
    if (prev) {
      prev.count += weight;
    } else {
      hueSamples.set(bin, { hue: hc.h, count: weight, sample: hc.hex });
    }
  }

  const allNodes = [target, ...target.querySelectorAll('*')];
  for (const el of allNodes) {
    const tag = (el.tagName || '').toUpperCase();
    if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'DEFS' || tag === 'NOSCRIPT') continue;
    if (el.closest && el.closest('defs, clipPath, mask, pattern, marker')) continue;

    const style = window.getComputedStyle(el);
    if (isHidden(el, style)) continue;

    const isSvg = el instanceof SVGElement;
    const r = el.getBoundingClientRect();

    // 1. Overflow check (non-SVG containers with overflow hidden/clip; skip IMG so broken img isn't double-counted)
    if (!isSvg && tag !== 'IMG' && el !== document.documentElement) {
      const ovX = style.overflowX;
      const ovY = style.overflowY;
      if ((ovX === 'hidden' || ovX === 'clip') && el.scrollWidth > el.clientWidth + 3) {
        overflows.push({
          tag: tag.toLowerCase(),
          id: el.id || '',
          text: (el.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 40),
          axis: 'x',
          diff: Math.round(el.scrollWidth - el.clientWidth),
        });
      }
      if ((ovY === 'hidden' || ovY === 'clip') && el.scrollHeight > el.clientHeight + 3) {
        overflows.push({
          tag: tag.toLowerCase(),
          id: el.id || '',
          text: (el.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 40),
          axis: 'y',
          diff: Math.round(el.scrollHeight - el.clientHeight),
        });
      }
    }

    // 2. Outside canvas check
    if (el !== target && (el.children.length === 0 || tag === 'TEXT')) {
      if (r.width > 0 && r.height > 0) {
        if (r.right > tr.right + 4 || r.bottom > tr.bottom + 4 || r.left < tr.left - 4 || r.top < tr.top - 4) {
          outside.push({
            tag: tag.toLowerCase(),
            id: el.id || '',
            text: (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40),
          });
        }
      }
    }

    // 3. Tiny font check (< 9.5px on visible elements with direct non-whitespace text)
    let hasDirectText = false;
    let directTextSample = '';
    for (const cn of el.childNodes) {
      if (cn.nodeType === 3) {
        const t = cn.textContent.trim();
        if (t.length > 0) {
          hasDirectText = true;
          if (!directTextSample) directTextSample = t.replace(/\s+/g, ' ').slice(0, 40);
        }
      }
    }
    if (hasDirectText && r.width > 0 && r.height > 0) {
      let effFs = parseFloat(style.fontSize);
      if (isSvg && typeof el.getScreenCTM === 'function') {
        try {
          const ctm = el.getScreenCTM();
          if (ctm) {
            const sy = Math.hypot(ctm.c, ctm.d);
            if (sy > 0.05) effFs = effFs * sy;
          }
        } catch (_) {}
      }
      if (!Number.isNaN(effFs) && effFs > 0 && effFs < 9.5) {
        tinyFonts.push({
          tag: tag.toLowerCase(),
          id: el.id || '',
          font_size: Number(effFs.toFixed(2)),
          text: directTextSample,
        });
      }
    }

    // 4. Broken image check
    if (tag === 'IMG') {
      if (!el.complete || el.naturalWidth === 0) {
        brokenImages.push({
          id: el.id || '',
          src: (el.getAttribute('src') || '').slice(0, 120),
          alt: (el.getAttribute('alt') || '').slice(0, 40),
        });
      }
    }

    // 5. Saturated hue sampling across visible cards/headers/shapes
    if (r.width >= 8 && r.height >= 8) {
      if (!isSvg) {
        const bg = parseRgbString(style.backgroundColor);
        if (bg) recordColor(bg, 2);
        if (style.backgroundImage && style.backgroundImage.includes('gradient')) {
          for (const gc of extractAllRgbFromCss(style.backgroundImage)) {
            recordColor(gc, 2);
          }
        }
        const borders = [
          [style.borderTopWidth, style.borderTopStyle, style.borderTopColor],
          [style.borderLeftWidth, style.borderLeftStyle, style.borderLeftColor],
          [style.borderRightWidth, style.borderRightStyle, style.borderRightColor],
          [style.borderBottomWidth, style.borderBottomStyle, style.borderBottomColor],
        ];
        for (const [bw, bs, bc] of borders) {
          if (bs !== 'none' && parseFloat(bw) >= 1) {
            const parsed = parseRgbString(bc);
            if (parsed) recordColor(parsed, 1);
          }
        }
      } else if (['RECT', 'CIRCLE', 'ELLIPSE', 'POLYGON', 'PATH', 'LINE'].includes(tag)) {
        const fillC = parseRgbString(style.fill);
        if (fillC) recordColor(fillC, 2);
        if (parseFloat(style.strokeWidth) >= 1) {
          const strokeC = parseRgbString(style.stroke);
          if (strokeC) recordColor(strokeC, 1);
        }
      }
    }
  }

  // 6. Sibling / non-nested .card and [data-node] bounding-box overlap detection
  const cardNodes = Array.from(target.querySelectorAll('.card, [data-node]')).filter((el) => {
    const st = window.getComputedStyle(el);
    if (isHidden(el, st)) return false;
    const r = el.getBoundingClientRect();
    return r.width > 4 && r.height > 4;
  });
  const cardRects = cardNodes.map((el) => ({ el, r: el.getBoundingClientRect() }));
  for (let i = 0; i < cardRects.length; i++) {
    for (let j = i + 1; j < cardRects.length; j++) {
      const a = cardRects[i];
      const b = cardRects[j];
      if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
      const ix = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
      const iy = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
      if (ix > 3 && iy > 3) {
        overlaps.push({
          a: describeEl(a.el),
          b: describeEl(b.el),
          overlap_w: Math.round(ix),
          overlap_h: Math.round(iy),
        });
      }
    }
  }

  // Cluster saturated hues into distinct buckets >= 30 deg apart
  const sortedBins = Array.from(hueSamples.values()).sort((a, b) => b.count - a.count);
  const clusters = [];
  for (const bin of sortedBins) {
    let matched = false;
    for (const cl of clusters) {
      if (angDist(bin.hue, cl.hue) < 30) {
        cl.count += bin.count;
        matched = true;
        break;
      }
    }
    if (!matched) {
      clusters.push({ hue: Math.round(bin.hue), count: bin.count, sample: bin.sample });
    }
  }

  const distinctSaturatedHues = clusters.length;
  const rainbowHueWarning = distinctSaturatedHues > 3;

  // 7. Direction 2: Academic conciseness & anti-AI-fluff text QA
  const activeTheme = (document.documentElement.getAttribute('data-theme') || '').toLowerCase();
  const isBareMode = document.documentElement.getAttribute('data-bare') === 'true';
  const isStrictPaper = isBareMode || activeTheme === 'latex-tikz-minimal';
  const nodeCharLimit = isStrictPaper ? 36 : 56;

  const semanticNodes = Array.from(
    target.querySelectorAll('.card, [data-node], .block, .callout-card, .term-box, .spoke-card, .step-card')
  ).filter((el) => {
    const st = window.getComputedStyle(el);
    if (isHidden(el, st)) return false;
    const r = el.getBoundingClientRect();
    return r.width > 12 && r.height > 12;
  });

  // Keep leaf-most semantic nodes (skip outer containers that wrap child nodes)
  const leafNodes = semanticNodes.filter(
    (el) => !semanticNodes.some((other) => other !== el && el.contains(other))
  );

  function extractVisibleNodeText(el) {
    const clone = el.cloneNode(true);
    clone.querySelectorAll('svg, style, script').forEach((n) => n.remove());
    return (clone.textContent || '').replace(/\s+/g, ' ').trim();
  }

  let totalNodeChars = 0;
  let maxNodeChars = 0;
  const longNodes = [];
  for (const el of leafNodes) {
    const txt = extractVisibleNodeText(el);
    const len = txt.length;
    totalNodeChars += len;
    if (len > maxNodeChars) maxNodeChars = len;
    if (len > nodeCharLimit) {
      longNodes.push({
        node: describeEl(el),
        chars: len,
        limit: nodeCharLimit,
      });
    }
  }
  const avgNodeChars = leafNodes.length > 0 ? Number((totalNodeChars / leafNodes.length).toFixed(1)) : 0;

  // Scan visible text for AI marketing buzzwords / fluff cliches
  const clichePatterns = [
    /全景赋能/g, /智能赋能/g, /深度赋能/g, /数字底座/g, /智慧底座/g, /生态底座/g,
    /全栈闭环/g, /毫秒级自愈/g, /降本增效/g, /一网统管/g, /数智化/g,
    /多模态智能决策引擎/g, /高可用弹性底座/g,
    /\bZero-Trust\b/gi, /\bCloud-Native\b/gi, /\bAI-Powered\b/gi,
    /\bNext-Gen\b/gi, /\bSynergy\b/gi, /\bEnd-to-End Intelligent\b/gi,
  ];
  const canvasClone = target.cloneNode(true);
  canvasClone.querySelectorAll('style, script').forEach((n) => n.remove());
  // Remove hidden nodes before text scan
  const allCanvasText = (target.innerText || '').replace(/\s+/g, ' ');
  const aiCliches = [];
  for (const rx of clichePatterns) {
    const matches = allCanvasText.match(rx);
    if (matches) {
      for (const m of matches) {
        if (!aiCliches.includes(m)) aiCliches.push(m);
      }
    }
  }

  // 8. Decorative tag pills inside nodes (flag in strict paper / bare mode)
  const pillEls = Array.from(
    target.querySelectorAll('.badge, .tag, .pill, .chip, .tag-pill, .spec-chip, [data-pill]')
  ).filter((el) => {
    const st = window.getComputedStyle(el);
    if (isHidden(el, st)) return false;
    const r = el.getBoundingClientRect();
    return r.width > 4 && r.height > 4;
  });
  const tagPillCount = pillEls.length;
  const paperTagPillWarning = isStrictPaper && tagPillCount > 2;
  const verbosityWarning = aiCliches.length > 0 || (isStrictPaper && avgNodeChars > 42);

  return {
    selector: selector,
    active_theme: activeTheme || 'default',
    bare_mode: isBareMode,
    canvas_width: Math.round(tr.width),
    canvas_height: Math.round(tr.height),
    overflow_count: overflows.length,
    outside_canvas_count: outside.length,
    overlap_count: overlaps.length,
    tiny_font_count: tinyFonts.length,
    distinct_saturated_hues: distinctSaturatedHues,
    rainbow_hue_warning: rainbowHueWarning,
    broken_image_count: brokenImages.length,
    node_count: leafNodes.length,
    avg_node_chars: avgNodeChars,
    max_node_chars: maxNodeChars,
    long_node_count: longNodes.length,
    ai_cliche_count: aiCliches.length,
    tag_pill_count: tagPillCount,
    paper_tag_pill_warning: paperTagPillWarning,
    verbosity_warning: verbosityWarning,
    overflows: overflows.slice(0, 8),
    outside: outside.slice(0, 8),
    overlaps: overlaps.slice(0, 8),
    tiny_fonts: tinyFonts.slice(0, 8),
    saturated_hue_buckets: clusters.slice(0, 12),
    broken_images: brokenImages.slice(0, 8),
    long_nodes: longNodes.slice(0, 8),
    ai_cliches: aiCliches.slice(0, 12),
  };
}
"""

EXTRACT_SVG_JS = r"""
(selector) => {
  const target = document.querySelector(selector) || document.body;
  const tr = target.getBoundingClientRect();
  let primary = null;

  if (target.tagName && target.tagName.toLowerCase() === 'svg') {
    primary = target;
  } else {
    const svgs = Array.from(target.querySelectorAll('svg')).filter((s) => {
      if (s.classList.contains('vc-connector-layer') || s.hasAttribute('data-vc-layer')) return false;
      const st = window.getComputedStyle(s);
      if (st.display === 'none' || st.visibility === 'hidden') return false;
      const r = s.getBoundingClientRect();
      return r.width >= 120 && r.height >= 80;
    });
    if (svgs.length > 0) {
      svgs.sort((a, b) => {
        const ra = a.getBoundingClientRect();
        const rb = b.getBoundingClientRect();
        return (rb.width * rb.height) - (ra.width * ra.height);
      });
      const best = svgs[0];
      const br = best.getBoundingClientRect();
      const targetArea = Math.max(1, tr.width * tr.height);
      if ((br.width * br.height) / targetArea >= 0.35 || svgs.length === 1) {
        primary = best;
      }
    }
  }

  if (!primary) return null;

  const clone = primary.cloneNode(true);
  const pr = primary.getBoundingClientRect();
  if (!clone.getAttribute('xmlns')) {
    clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
  }
  if (!clone.getAttribute('width') && pr.width > 0) {
    clone.setAttribute('width', String(Math.round(pr.width)));
  }
  if (!clone.getAttribute('height') && pr.height > 0) {
    clone.setAttribute('height', String(Math.round(pr.height)));
  }
  if (!clone.getAttribute('viewBox') && pr.width > 0 && pr.height > 0) {
    clone.setAttribute('viewBox', `0 0 ${Math.round(pr.width)} ${Math.round(pr.height)}`);
  }
  const xml = new XMLSerializer().serializeToString(clone);
  return '<?xml version="1.0" encoding="UTF-8"?>\n' + xml;
}
"""

ISOLATE_PDF_JS = r"""
({ selector, pdfW, pdfH, pad }) => {
  const target = document.querySelector(selector) || document.body;

  // Hide any elements outside the ancestor chain of target so nothing overflows page 1
  if (target !== document.body && target !== document.documentElement) {
    const keep = new Set();
    let cur = target;
    while (cur && cur !== document.documentElement) {
      keep.add(cur);
      cur = cur.parentElement;
    }
    const hideSiblings = (parent) => {
      if (!parent || !parent.children) return;
      for (const child of Array.from(parent.children)) {
        if (child.tagName === 'STYLE' || child.tagName === 'LINK' || child.tagName === 'SCRIPT') continue;
        if (!keep.has(child)) {
          child.style.setProperty('display', 'none', 'important');
        } else if (child !== target) {
          child.style.setProperty('margin', '0', 'important');
          child.style.setProperty('padding', '0', 'important');
          child.style.setProperty('border', 'none', 'important');
          hideSiblings(child);
        }
      }
    };
    hideSiblings(document.body);
  }

  // Force clean block layout on html & body (eliminates inline-block baseline strut blank page 2)
  const rootStyle = document.documentElement.style;
  rootStyle.setProperty('display', 'block', 'important');
  rootStyle.setProperty('margin', '0', 'important');
  rootStyle.setProperty('padding', '0', 'important');
  rootStyle.setProperty('width', `${pdfW}px`, 'important');
  rootStyle.setProperty('height', `${pdfH}px`, 'important');
  rootStyle.setProperty('min-height', '0', 'important');
  rootStyle.setProperty('max-height', `${pdfH}px`, 'important');
  rootStyle.setProperty('overflow', 'hidden', 'important');

  const bodyStyle = document.body.style;
  bodyStyle.setProperty('display', 'block', 'important');
  bodyStyle.setProperty('position', 'relative', 'important');
  bodyStyle.setProperty('margin', '0', 'important');
  bodyStyle.setProperty('padding', `${pad}px`, 'important');
  bodyStyle.setProperty('box-sizing', 'border-box', 'important');
  bodyStyle.setProperty('width', `${pdfW}px`, 'important');
  bodyStyle.setProperty('height', `${pdfH}px`, 'important');
  bodyStyle.setProperty('min-height', '0', 'important');
  bodyStyle.setProperty('max-height', `${pdfH}px`, 'important');
  bodyStyle.setProperty('overflow', 'hidden', 'important');

  if (target !== document.body && target !== document.documentElement) {
    const tcs = window.getComputedStyle(target);
    if (tcs.display === 'inline-block' || tcs.display === 'inline') {
      target.style.setProperty('display', 'block', 'important');
    }
    target.style.setProperty('margin', '0', 'important');
    target.style.setProperty('break-inside', 'avoid', 'important');
    target.style.setProperty('page-break-inside', 'avoid', 'important');
  }
}
"""


def _resolve_local_asset(raw_ref: str, base_dir: Path) -> Path | None:
    ref = raw_ref.strip().strip('"').strip("'")
    if not ref or ref.startswith(("data:", "http://", "https://", "#", "blob:")):
        return None
    if ref.lower().startswith("file://"):
        parsed = urlparse(ref)
        p = unquote(parsed.path)
        if os.name == "nt" and re.match(r"^/[A-Za-z]:", p):
            p = p[1:]
        candidate = Path(p)
        return candidate if candidate.is_file() else None
    # Raw Windows drive path (e.g., C:\dir\img.png) or POSIX absolute path
    candidate = Path(ref)
    if candidate.is_absolute():
        return candidate if candidate.is_file() else None
    rel = (base_dir / ref).resolve()
    return rel if rel.is_file() else None


def _file_to_data_uri(path: Path) -> str | None:
    mime, _ = mimetypes.guess_type(str(path))
    if not mime:
        ext = path.suffix.lower()
        mime = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".webp": "image/webp",
            ".gif": "image/gif",
            ".svg": "image/svg+xml",
            ".bmp": "image/bmp",
        }.get(ext, "application/octet-stream")
    if not mime.startswith("image/"):
        return None
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _bundle_html_images(html_text: str, base_dir: Path) -> str:
    """Replace local image references in <img>, SVG <image>, and CSS url() with base64 data URIs."""
    cache: dict[Path, str] = {}

    def to_uri(raw_ref: str) -> str | None:
        resolved = _resolve_local_asset(raw_ref, base_dir)
        if not resolved:
            return None
        if resolved not in cache:
            uri = _file_to_data_uri(resolved)
            if uri:
                cache[resolved] = uri
        return cache.get(resolved)

    # 1. <img ... src="..."> and <image ... href="..." / xlink:href="...">
    def repl_attr(match: re.Match) -> str:
        prefix, quote, ref = match.group(1), match.group(2), match.group(3)
        uri = to_uri(ref)
        return f"{prefix}{quote}{uri}{quote}" if uri else match.group(0)

    out = re.sub(
        r'(<(?:img|image)\b[^>]*?\b(?:src|xlink:href|href)\s*=\s*)(["\'])([^"\']+)\2',
        repl_attr,
        html_text,
        flags=re.IGNORECASE,
    )

    # 2. CSS url(...)
    def repl_css_url(match: re.Match) -> str:
        ref = match.group(1)
        uri = to_uri(ref)
        return f'url("{uri}")' if uri else match.group(0)

    out = re.sub(r"url\(\s*([^)]+?)\s*\)", repl_css_url, out, flags=re.IGNORECASE)
    return out


def _normalize_windows_img_paths(html_text: str) -> str:
    """Auto-fix raw Windows drive paths like src='C:\\foo\\bar.png' to file:/// URIs."""
    def repl(match: re.Match) -> str:
        prefix, quote, ref = match.group(1), match.group(2), match.group(3)
        if re.match(r"^[A-Za-z]:[\\/]", ref):
            p = Path(ref)
            if p.exists():
                return f"{prefix}{quote}{p.as_uri()}{quote}"
        return match.group(0)

    return re.sub(
        r'(<(?:img|image)\b[^>]*?\b(?:src|xlink:href|href)\s*=\s*)(["\'])([^"\']+)\2',
        repl,
        html_text,
        flags=re.IGNORECASE,
    )


def _inject_base_tag(html_text: str, base_dir: Path) -> str:
    if re.search(r"<base\b", html_text, flags=re.IGNORECASE):
        return html_text
    base_href = base_dir.resolve().as_uri().rstrip("/") + "/"
    base_tag = f'<base href="{base_href}"/>'
    if re.search(r"<head\b[^>]*>", html_text, flags=re.IGNORECASE):
        return re.sub(r"(<head\b[^>]*>)", rf"\1\n{base_tag}", html_text, count=1, flags=re.IGNORECASE)
    return base_tag + "\n" + html_text


def _inject_runtime_overrides(html_text: str, theme: str | None = None, bare: bool = False) -> str:
    """Inject data-theme / data-bare attributes and CSS BEFORE scripts run so connectors measure exact final geometry."""
    out = html_text
    if theme:
        if re.search(r'<html\b[^>]*\bdata-theme\s*=', out, flags=re.IGNORECASE):
            out = re.sub(
                r'(<html\b[^>]*?\bdata-theme\s*=\s*)(["\'])[^"\']*\2',
                rf'\1"{theme}"',
                out,
                count=1,
                flags=re.IGNORECASE,
            )
        elif re.search(r"<html\b", out, flags=re.IGNORECASE):
            out = re.sub(r"(<html\b)", rf'\1 data-theme="{theme}"', out, count=1, flags=re.IGNORECASE)

    if bare:
        if re.search(r'<html\b[^>]*\bdata-bare\s*=', out, flags=re.IGNORECASE):
            out = re.sub(
                r'(<html\b[^>]*?\bdata-bare\s*=\s*)(["\'])[^"\']*\2',
                r'\1"true"',
                out,
                count=1,
                flags=re.IGNORECASE,
            )
        elif re.search(r"<html\b", out, flags=re.IGNORECASE):
            out = re.sub(r"(<html\b)", r'\1 data-bare="true"', out, count=1, flags=re.IGNORECASE)

    css_parts = []
    if theme == "latex-tikz-minimal":
        css_parts.append(TIKZ_OVERRIDE_CSS)
    elif theme == "hand-drawn-sketch":
        css_parts.append(SKETCH_OVERRIDE_CSS)
    if bare:
        css_parts.append(BARE_OVERRIDE_CSS)

    if css_parts:
        style_block = "\n<style id=\"vs-runtime-overrides\">\n" + "\n".join(css_parts) + "\n</style>\n"
        if re.search(r"</head>", out, flags=re.IGNORECASE):
            out = re.sub(r"</head>", lambda _: style_block + "</head>", out, count=1, flags=re.IGNORECASE)
        else:
            out = style_block + out
    return out


def prepare_input_html(
    input_path: Path,
    bundle_images: bool = False,
    theme: str | None = None,
    bare: bool = False,
):
    """Wrap standalone .svg into HTML, inject pre-layout theme/bare overrides, and optionally bundle local images."""
    base_dir = input_path.parent.resolve()
    base_href = base_dir.as_uri().rstrip("/") + "/"

    if input_path.suffix.lower() == ".svg":
        svg_text = input_path.read_text(encoding="utf-8")
        wrapped = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<base href="{base_href}"/>
<style>
  html, body {{ margin: 0; padding: 0; background: #FFFFFF; }}
  #canvas {{ display: inline-block; padding: 16px; background: #FFFFFF; }}
</style>
</head>
<body><div id="canvas">{svg_text}</div></body>
</html>"""
        if bundle_images:
            wrapped = _bundle_html_images(wrapped, base_dir)
        if theme or bare:
            wrapped = _inject_runtime_overrides(wrapped, theme=theme, bare=bare)
        tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
        tmp.write(wrapped)
        tmp.close()
        return Path(tmp.name), Path(tmp.name)

    html_text = input_path.read_text(encoding="utf-8")
    needs_temp = False

    if bundle_images:
        bundled = _bundle_html_images(html_text, base_dir)
        if bundled != html_text:
            html_text = bundled
            needs_temp = True
    else:
        normalized = _normalize_windows_img_paths(html_text)
        if normalized != html_text:
            html_text = normalized
            needs_temp = True

    if theme or bare:
        overridden = _inject_runtime_overrides(html_text, theme=theme, bare=bare)
        if overridden != html_text:
            html_text = overridden
            needs_temp = True

    if not needs_temp:
        return input_path, None

    html_text = _inject_base_tag(html_text, base_dir)
    tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    tmp.write(html_text)
    tmp.close()
    return Path(tmp.name), Path(tmp.name)


def postprocess_pdf(pdf_path: Path) -> int | None:
    """
    Ensure strictly 1 page and strip Chromium/Skia/PyMuPDF generator metadata cleanly.
    Returns verified page count if PyMuPDF is available, else None.
    """
    if _pymupdf is None:
        return None

    doc = _pymupdf.open(str(pdf_path))
    try:
        if doc.page_count > 1:
            doc.select([0])
        doc.set_metadata({
            "title": "",
            "author": "",
            "subject": "",
            "keywords": "",
            "creator": "",
            "producer": "",
            "creationDate": "",
            "modDate": "",
        })
        try:
            doc.del_xml_metadata()
        except Exception:
            pass
        page_count = doc.page_count
        tmp_pdf = pdf_path.with_suffix(".clean.pdf")
        doc.save(str(tmp_pdf), garbage=3, deflate=True, clean=True)
    finally:
        doc.close()

    # Strip any residual generator comment line (preserving exact byte length so PDF xref stays valid)
    raw = tmp_pdf.read_bytes()
    cleaned = re.sub(
        rb"%[^\r\n]*(?:MuPDF|PyMuPDF|Chromium|Skia)[^\r\n]*",
        lambda m: b"%" + b" " * (len(m.group(0)) - 1),
        raw,
        flags=re.IGNORECASE,
    )
    if cleaned != raw:
        tmp_pdf.write_bytes(cleaned)

    os.replace(str(tmp_pdf), str(pdf_path))
    return page_count


def render_one(browser, input_path: Path, output_path: Path, opts: dict) -> dict:
    """Render a single HTML/SVG file using an existing Playwright browser instance."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    html_path, temp_file = prepare_input_html(
        input_path,
        bundle_images=opts["bundle_images"],
        theme=opts.get("theme"),
        bare=opts.get("bare", False),
    )

    context = None
    try:
        context = browser.new_context(
            viewport={"width": opts["width"], "height": opts["height"]},
            device_scale_factor=opts["scale"],
        )
        page = context.new_page()
        page_errors = []
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.goto(html_path.as_uri(), wait_until="networkidle")

        # Wait for fonts and two animation frames so JS connector scripts finish
        page.evaluate(
            "() => document.fonts.ready.then(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))))"
        )
        if opts["wait_ms"] > 0:
            page.wait_for_timeout(opts["wait_ms"])

        # Resolve target selector with graceful fallback
        selector = opts["selector"]
        if not page.locator(selector).count():
            for fallback in ("#diagram", "svg", "body"):
                if page.locator(fallback).count():
                    selector = fallback
                    break

        # Direction 3: If active theme is hand-drawn-sketch, run offline rough_sketch.js overlay
        active_theme = page.evaluate("() => (document.documentElement.getAttribute('data-theme') || '').toLowerCase()")
        if active_theme == "hand-drawn-sketch":
            has_sketch = page.evaluate("() => Boolean(window.VisualSketch)")
            if not has_sketch:
                sketch_js = Path(__file__).resolve().parent / "rough_sketch.js"
                if sketch_js.exists():
                    page.add_script_tag(content=sketch_js.read_text(encoding="utf-8"))
            page.evaluate(
                "(sel) => { if (window.VisualSketch && !window.__vsSketchApplied) { window.VisualSketch.applyToCanvas(sel); window.__vsSketchApplied = true; } }",
                selector,
            )
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")

        locator = page.locator(selector).first
        box = locator.bounding_box()
        if not box or box["width"] <= 0 or box["height"] <= 0:
            raise RuntimeError(f"target '{selector}' has invalid bounding box: {box}")

        # Expand viewport if diagram exceeds initial viewport height/width
        pad = opts["padding"]
        need_w = max(opts["width"], int(math.ceil(box["x"] + box["width"] + pad * 2 + 32)))
        need_h = max(opts["height"], int(math.ceil(box["y"] + box["height"] + pad * 2 + 32)))
        if need_w > opts["width"] or need_h > opts["height"]:
            page.set_viewport_size({"width": need_w, "height": need_h})
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            box = locator.bounding_box()

        qa_report = page.evaluate(QA_JS, selector)
        if page_errors:
            print(f"WARNING: JS pageerror in {input_path.name}: {page_errors}", file=sys.stderr)

        if pad > 0:
            clip = {
                "x": max(0, box["x"] - pad),
                "y": max(0, box["y"] - pad),
                "width": box["width"] + pad * 2,
                "height": box["height"] + pad * 2,
            }
            page.screenshot(path=str(output_path), clip=clip, omit_background=opts["transparent"])
        else:
            locator.screenshot(path=str(output_path), omit_background=opts["transparent"])

        svg_path = None
        if opts["extract_svg"]:
            svg_xml = page.evaluate(EXTRACT_SVG_JS, selector)
            if svg_xml:
                svg_path = output_path.with_suffix(".svg")
                svg_path.write_text(svg_xml, encoding="utf-8")

        pdf_path = None
        pdf_pages = None
        if opts["pdf"]:
            pdf_path = output_path.with_suffix(".pdf")
            pdf_w = int(math.ceil(box["width"] + pad * 2))
            pdf_h = int(math.ceil(box["height"] + pad * 2))

            page.evaluate(
                ISOLATE_PDF_JS,
                {"selector": selector, "pdfW": pdf_w, "pdfH": pdf_h, "pad": pad},
            )
            page.add_style_tag(
                content=f"""
                @page {{ margin: 0; size: {pdf_w}px {pdf_h}px; }}
                html, body {{
                  display: block !important;
                  margin: 0 !important;
                  padding: {pad}px !important;
                  width: {pdf_w}px !important;
                  height: {pdf_h}px !important;
                  overflow: hidden !important;
                  box-sizing: border-box !important;
                }}
                """
            )
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            page.pdf(
                path=str(pdf_path),
                width=f"{pdf_w}px",
                height=f"{pdf_h}px",
                print_background=True,
                prefer_css_page_size=True,
                page_ranges="1",
                margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"},
            )
            pdf_pages = postprocess_pdf(pdf_path)

        return {
            "status": "ok",
            "preset": opts["preset"],
            "theme": opts.get("theme") or active_theme or "default",
            "bare": bool(opts.get("bare", False)),
            "input": str(input_path),
            "output_png": str(output_path),
            "output_pdf": str(pdf_path) if pdf_path else None,
            "pdf_pages": pdf_pages,
            "output_svg": str(svg_path) if svg_path else None,
            "pixel_size": [
                int(round((box["width"] + pad * 2) * opts["scale"])),
                int(round((box["height"] + pad * 2) * opts["scale"])),
            ],
            "qa_report": qa_report,
        }
    finally:
        if context is not None:
            context.close()
        if temp_file and temp_file.exists():
            temp_file.unlink(missing_ok=True)


def collect_batch_inputs(spec: str) -> list[Path]:
    p = Path(spec)
    if p.is_dir():
        files = [
            f.resolve()
            for f in sorted(p.iterdir())
            if f.is_file() and f.suffix.lower() in SUPPORTED_EXTS
        ]
        return files
    if p.is_file():
        return [p.resolve()]
    matches = sorted(glob.glob(spec, recursive=True))
    return [
        Path(m).resolve()
        for m in matches
        if Path(m).is_file() and Path(m).suffix.lower() in SUPPORTED_EXTS
    ]


def resolve_options(args) -> dict:
    preset_cfg = PRESETS[args.preset]
    return {
        "preset": args.preset,
        "selector": args.selector,
        "scale": args.scale if args.scale is not None else preset_cfg["scale"],
        "width": args.width if args.width is not None else preset_cfg["width"],
        "height": args.height if args.height is not None else preset_cfg["height"],
        "padding": args.padding,
        "wait_ms": args.wait_ms,
        "pdf": args.pdf,
        "extract_svg": args.extract_svg,
        "bundle_images": args.bundle_images,
        "transparent": args.transparent,
        "theme": args.theme,
        "bare": args.bare,
    }


def run(args):
    opts = resolve_options(args)
    exe_path = find_browser_executable()
    launch_opts = {"headless": True}
    if exe_path:
        launch_opts["executable_path"] = exe_path

    if args.batch:
        inputs = collect_batch_inputs(args.batch)
        if not inputs:
            print(f"ERROR: no .html/.svg files matched --batch '{args.batch}'", file=sys.stderr)
            sys.exit(1)

        if args.out_dir:
            out_dir = Path(args.out_dir).resolve()
        else:
            batch_path = Path(args.batch)
            out_dir = (batch_path if batch_path.is_dir() else inputs[0].parent).resolve() / "rendered"
        out_dir.mkdir(parents=True, exist_ok=True)

        items = []
        succeeded = 0
        failed = 0
        with sync_playwright() as p:
            browser = p.chromium.launch(**launch_opts)
            try:
                for inp in inputs:
                    out_png = out_dir / f"{inp.stem}.png"
                    try:
                        res = render_one(browser, inp, out_png, opts)
                        items.append(res)
                        succeeded += 1
                    except Exception as exc:
                        items.append({
                            "status": "error",
                            "input": str(inp),
                            "error": str(exc),
                        })
                        failed += 1
            finally:
                browser.close()

        summary = {
            "status": "ok" if failed == 0 else "partial_error",
            "mode": "batch",
            "preset": opts["preset"],
            "out_dir": str(out_dir),
            "total": len(inputs),
            "succeeded": succeeded,
            "failed": failed,
            "items": items,
        }
        print("QA_REPORT:", json.dumps(summary, ensure_ascii=False, indent=2))
        if failed > 0:
            sys.exit(2)
        return

    # Single-file mode
    if not args.input or not args.output:
        print("ERROR: --input and --output are required unless --batch is specified.", file=sys.stderr)
        sys.exit(1)

    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"ERROR: input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    output_path = Path(args.output).resolve()
    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_opts)
        try:
            result = render_one(browser, input_path, output_path, opts)
        finally:
            browser.close()

    print("QA_REPORT:", json.dumps(result, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description="Render HTML/SVG diagrams to high-DPI PNG, exact-fit 1-page PDF, and SVG with automated layout & palette QA."
    )
    parser.add_argument("--input", "-i", help="Path to input .html or .svg file (single mode)")
    parser.add_argument("--output", "-o", help="Path to output .png file (single mode)")
    parser.add_argument("--batch", "-b", help="Directory or glob pattern of .html/.svg files to render with a single browser instance")
    parser.add_argument("--out-dir", help="Output directory for --batch mode (default: <input_dir>/rendered)")
    parser.add_argument(
        "--preset",
        choices=list(PRESETS.keys()),
        default="auto",
        help="Viewport/scale sizing preset (default: auto)",
    )
    parser.add_argument("--selector", "-s", default="#canvas", help="CSS selector for main diagram container (default: #canvas)")
    parser.add_argument("--scale", type=float, default=None, help="Device scale factor (overrides preset)")
    parser.add_argument("--width", type=int, default=None, help="Initial viewport width in px (overrides preset)")
    parser.add_argument("--height", type=int, default=None, help="Initial viewport height in px (overrides preset)")
    parser.add_argument("--padding", type=int, default=0, help="Extra outer crop padding in px (default: 0)")
    parser.add_argument("--wait-ms", type=int, default=120, help="Extra wait after fonts ready in ms (default: 120)")
    parser.add_argument("--pdf", action="store_true", help="Also export an exact-fit 1-page vector PDF alongside the PNG")
    parser.add_argument("--extract-svg", action="store_true", help="Extract primary standalone <svg> to .svg alongside the PNG")
    parser.add_argument("--bundle-images", action="store_true", help="Inline local images as base64 data URIs before rendering")
    parser.add_argument(
        "--theme",
        choices=SUPPORTED_THEMES,
        default=None,
        help="Optional runtime data-theme override for instant re-skinning (e.g. latex-tikz-minimal, hand-drawn-sketch)",
    )
    parser.add_argument(
        "--bare",
        action="store_true",
        help="Pure paper/kernel mode: strip poster header, kicker, subtitle, watermark and dot grid for Word/LaTeX captions",
    )
    parser.add_argument("--transparent", action="store_true", help="Use transparent background for PNG")
    args = parser.parse_args()
    run(args)


if __name__ == "__main__":
    main()
