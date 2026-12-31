/**
 * Visual Studio v3.3 - Zero-Dependency Offline Hand-Drawn Sketch Engine (Excalidraw / Rough.js aesthetic).
 * 100% deterministic (seeded PRNG), zero external CDN fetches.
 * Exposes window.VisualSketch = { version, line, rect, ellipse, hachureRect, roughifySvgPath, applyToCanvas }.
 */
(function (global) {
  'use strict';

  const SVG_NS = 'http://www.w3.org/2000/svg';

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function hashStr(str) {
    let h = 2166136261;
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function svgEl(tag, attrs) {
    const node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      for (const k of Object.keys(attrs)) {
        if (attrs[k] !== undefined && attrs[k] !== null) {
          node.setAttribute(k, String(attrs[k]));
        }
      }
    }
    return node;
  }

  function fmt(n) {
    return Number(n.toFixed(1));
  }

  function jitter(rand, maxAmp) {
    return (rand() * 2 - 1) * maxAmp;
  }

  /**
   * Build one hand-drawn cubic Bezier stroke between (x1, y1) and (x2, y2).
   */
  function singleRoughLineD(x1, y1, x2, y2, roughness, bowing, rand) {
    const len = Math.hypot(x2 - x1, y2 - y1);
    if (len < 1) return '';
    const maxOffset = Math.min(roughness * (len < 80 ? 0.75 : 1.0), len * 0.08, 3.2);
    const diverge = 0.22 + rand() * 0.16;
    const midDispX = bowing * maxOffset * (y2 - y1) / (len || 1) * (rand() - 0.5) * 1.4;
    const midDispY = bowing * maxOffset * (x1 - x2) / (len || 1) * (rand() - 0.5) * 1.4;

    const s1x = x1 + jitter(rand, maxOffset * 0.65);
    const s1y = y1 + jitter(rand, maxOffset * 0.65);
    const e1x = x2 + jitter(rand, maxOffset * 0.65);
    const e1y = y2 + jitter(rand, maxOffset * 0.65);

    const c1x = x1 + (x2 - x1) * diverge + midDispX + jitter(rand, maxOffset * 0.7);
    const c1y = y1 + (y2 - y1) * diverge + midDispY + jitter(rand, maxOffset * 0.7);
    const c2x = x1 + (x2 - x1) * (1 - diverge) + midDispX + jitter(rand, maxOffset * 0.7);
    const c2y = y1 + (y2 - y1) * (1 - diverge) + midDispY + jitter(rand, maxOffset * 0.7);

    return `M ${fmt(s1x)} ${fmt(s1y)} C ${fmt(c1x)} ${fmt(c1y)}, ${fmt(c2x)} ${fmt(c2y)}, ${fmt(e1x)} ${fmt(e1y)}`;
  }

  /**
   * Draw a double-stroked hand-drawn line (returns <g>).
   */
  function line(x1, y1, x2, y2, opts) {
    const o = Object.assign(
      { stroke: '#1C1917', strokeWidth: 1.5, roughness: 1.25, bowing: 1.0, dashed: false, seed: 42, doubleStroke: true },
      opts || {}
    );
    const rand = mulberry32(o.seed);
    const g = svgEl('g', { class: 'vs-sketch-line' });
    const d1 = singleRoughLineD(x1, y1, x2, y2, o.roughness, o.bowing, rand);
    const baseAttrs = {
      fill: 'none',
      stroke: o.stroke,
      'stroke-width': o.strokeWidth,
      'stroke-linecap': 'round',
      'stroke-linejoin': 'round',
    };
    if (o.dashed) baseAttrs['stroke-dasharray'] = typeof o.dashed === 'string' ? o.dashed : '6 5';
    g.appendChild(svgEl('path', Object.assign({ d: d1 }, baseAttrs)));

    if (o.doubleStroke && !o.dashed) {
      const d2 = singleRoughLineD(x1, y1, x2, y2, o.roughness * 0.85, o.bowing * 0.8, rand);
      g.appendChild(
        svgEl(
          'path',
          Object.assign({ d: d2, 'stroke-opacity': 0.78 }, baseAttrs, { 'stroke-width': Math.max(0.9, o.strokeWidth * 0.82) })
        )
      );
    }
    return g;
  }

  /**
   * Draw diagonal pencil hachure lines clipped inside a rectangle (returns <g>).
   */
  function hachureRect(x, y, w, h, opts) {
    const o = Object.assign(
      { color: '#1E40AF', gap: 7.5, strokeWidth: 0.95, opacity: 0.16, angleDeg: -41, seed: 99 },
      opts || {}
    );
    const rand = mulberry32(o.seed);
    const g = svgEl('g', { class: 'vs-sketch-hachure' });
    if (w < 8 || h < 8) return g;

    const pad = 2.5;
    const x0 = x + pad;
    const y0 = y + pad;
    const x1 = x + w - pad;
    const y1 = y + h - pad;
    const rw = x1 - x0;
    const rh = y1 - y0;
    if (rw <= 2 || rh <= 2) return g;

    // 45-deg parallel diagonal sweeps across [x0..x1] x [y0..y1]
    const step = Math.max(4.5, o.gap);
    let dParts = [];
    for (let s = step * 0.6; s < rw + rh; s += step) {
      const p1x = s <= rh ? x0 : x0 + (s - rh);
      const p1y = s <= rh ? y0 + s : y1;
      const p2x = s <= rw ? x0 + s : x1;
      const p2y = s <= rw ? y0 : y0 + (s - rw);
      const seg = singleRoughLineD(p1x, p1y, p2x, p2y, 0.7, 0.5, rand);
      if (seg) dParts.push(seg);
    }

    if (dParts.length > 0) {
      g.appendChild(
        svgEl('path', {
          d: dParts.join(' '),
          fill: 'none',
          stroke: o.color,
          'stroke-width': o.strokeWidth,
          'stroke-opacity': o.opacity,
          'stroke-linecap': 'round',
        })
      );
    }
    return g;
  }

  /**
   * Draw a hand-drawn rectangle with optional solid tint & pencil hachure fill.
   */
  function rect(x, y, w, h, opts) {
    const o = Object.assign(
      {
        stroke: '#1C1917',
        strokeWidth: 1.55,
        fill: '#FFFFFF',
        fillOpacity: 1,
        hachure: false,
        hachureColor: '#1E40AF',
        hachureGap: 8,
        hachureOpacity: 0.14,
        roughness: 1.25,
        bowing: 1.0,
        dashed: false,
        seed: 101,
      },
      opts || {}
    );
    const rand = mulberry32(o.seed);
    const g = svgEl('g', { class: 'vs-sketch-rect' });

    if (o.fill && o.fill !== 'none' && o.fill !== 'transparent') {
      g.appendChild(
        svgEl('rect', {
          x: fmt(x + 0.5),
          y: fmt(y + 0.5),
          width: fmt(Math.max(1, w - 1)),
          height: fmt(Math.max(1, h - 1)),
          rx: 4,
          ry: 4,
          fill: o.fill,
          'fill-opacity': o.fillOpacity,
          stroke: 'none',
        })
      );
    }

    if (o.hachure) {
      g.appendChild(
        hachureRect(x, y, w, h, {
          color: o.hachureColor,
          gap: o.hachureGap,
          opacity: o.hachureOpacity,
          seed: o.seed + 17,
        })
      );
    }

    const corners = [
      [x, y, x + w, y],
      [x + w, y, x + w, y + h],
      [x + w, y + h, x, y + h],
      [x, y + h, x, y],
    ];
    corners.forEach((seg, idx) => {
      g.appendChild(
        line(seg[0], seg[1], seg[2], seg[3], {
          stroke: o.stroke,
          strokeWidth: o.strokeWidth,
          roughness: o.roughness,
          bowing: o.bowing,
          dashed: o.dashed,
          doubleStroke: !o.dashed,
          seed: o.seed + idx * 31 + Math.floor(rand() * 100),
        })
      );
    });
    return g;
  }

  /**
   * Draw a hand-drawn ellipse (two slightly offset organic loops).
   */
  function ellipse(cx, cy, rx, ry, opts) {
    const o = Object.assign(
      { stroke: '#1C1917', strokeWidth: 1.5, fill: '#FFFFFF', roughness: 1.2, seed: 77 },
      opts || {}
    );
    const rand = mulberry32(o.seed);
    const g = svgEl('g', { class: 'vs-sketch-ellipse' });
    if (o.fill && o.fill !== 'none') {
      g.appendChild(svgEl('ellipse', { cx: fmt(cx), cy: fmt(cy), rx: fmt(rx), ry: fmt(ry), fill: o.fill, stroke: 'none' }));
    }
    for (let pass = 0; pass < 2; pass++) {
      const steps = 16;
      const pts = [];
      for (let i = 0; i <= steps; i++) {
        const ang = (i / steps) * Math.PI * 2 + (pass === 1 ? 0.14 : 0);
        const jr = 1 + jitter(rand, 0.035 * o.roughness);
        pts.push([cx + Math.cos(ang) * rx * jr, cy + Math.sin(ang) * ry * jr]);
      }
      let d = `M ${fmt(pts[0][0])} ${fmt(pts[0][1])}`;
      for (let i = 1; i < pts.length; i++) {
        const p0 = pts[i - 1];
        const p1 = pts[i];
        const mx = (p0[0] + p1[0]) / 2;
        const my = (p0[1] + p1[1]) / 2;
        d += ` Q ${fmt(p0[0])} ${fmt(p0[1])}, ${fmt(mx)} ${fmt(my)}`;
      }
      g.appendChild(
        svgEl('path', {
          d,
          fill: 'none',
          stroke: o.stroke,
          'stroke-width': pass === 0 ? o.strokeWidth : o.strokeWidth * 0.8,
          'stroke-opacity': pass === 0 ? 1 : 0.78,
          'stroke-linecap': 'round',
        })
      );
    }
    return g;
  }

  /**
   * Subtle organic jitter along an existing SVG path (used to sketchify connector lines).
   */
  function roughifySvgPath(pathEl, seed) {
    if (!pathEl || typeof pathEl.getTotalLength !== 'function') return;
    let total = 0;
    try {
      total = pathEl.getTotalLength();
    } catch (_) {
      return;
    }
    if (total < 12) return;
    const rand = mulberry32(seed || 313);
    const step = Math.max(14, Math.min(26, total / 6));
    const count = Math.max(3, Math.round(total / step));
    const pts = [];
    for (let i = 0; i <= count; i++) {
      const len = (total * i) / count;
      const pt = pathEl.getPointAtLength(len);
      const isEnd = i === 0 || i === count;
      pts.push({
        x: pt.x + (isEnd ? 0 : jitter(rand, 1.35)),
        y: pt.y + (isEnd ? 0 : jitter(rand, 1.35)),
      });
    }
    let d = `M ${fmt(pts[0].x)} ${fmt(pts[0].y)}`;
    for (let i = 1; i < pts.length - 1; i++) {
      const xc = (pts[i].x + pts[i + 1].x) / 2;
      const yc = (pts[i].y + pts[i + 1].y) / 2;
      d += ` Q ${fmt(pts[i].x)} ${fmt(pts[i].y)}, ${fmt(xc)} ${fmt(yc)}`;
    }
    const last = pts[pts.length - 1];
    d += ` L ${fmt(last.x)} ${fmt(last.y)}`;
    pathEl.setAttribute('d', d);
    pathEl.setAttribute('stroke-linecap', 'round');
  }

  /**
   * Automatically convert any Visual Studio template canvas into an Excalidraw-like
   * hand-drawn whiteboard diagram without altering text sharpness or DOM geometry.
   */
  function applyToCanvas(selector, options) {
    const o = Object.assign(
      {
        boxSelector:
          '.card, [data-node], .block, .lane, .panel, .hero-panel, .subsystem, .term-box, .callout-card, .pillar, .layer, .sketch-box, .sketch-zone',
        roughness: 1.25,
        strokeWidth: 1.5,
      },
      options || {}
    );
    const canvas = document.querySelector(selector || '#canvas') || document.body;
    const cs = window.getComputedStyle(canvas);
    if (cs.position === 'static') canvas.style.position = 'relative';

    // Remove previous sketch layer if re-running
    canvas.querySelectorAll('svg[data-vs-sketch="true"]').forEach((n) => n.remove());

    const cr = canvas.getBoundingClientRect();
    const cw = Math.max(canvas.scrollWidth, Math.round(cr.width));
    const ch = Math.max(canvas.scrollHeight, Math.round(cr.height));

    // Elevate direct children above the sketch underlay while keeping connectors on top
    for (const child of Array.from(canvas.children)) {
      if (child.tagName === 'SVG' || child.tagName === 'SCRIPT' || child.tagName === 'STYLE') continue;
      const cst = window.getComputedStyle(child);
      if (cst.position === 'static') child.style.position = 'relative';
      if (!child.style.zIndex || Number(child.style.zIndex) < 2) child.style.zIndex = '2';
    }

    const svg = svgEl('svg', {
      class: 'vs-sketch-underlay',
      'data-vs-sketch': 'true',
      width: cw,
      height: ch,
      viewBox: `0 0 ${cw} ${ch}`,
    });
    svg.style.position = 'absolute';
    svg.style.left = '0';
    svg.style.top = '0';
    svg.style.width = `${cw}px`;
    svg.style.height = `${ch}px`;
    svg.style.pointerEvents = 'none';
    svg.style.overflow = 'visible';
    svg.style.zIndex = '1';
    canvas.insertBefore(svg, canvas.firstChild);

    const boxes = Array.from(canvas.querySelectorAll(o.boxSelector)).filter((el) => {
      if (el.closest('svg')) return false;
      const st = window.getComputedStyle(el);
      if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) <= 0.01) return false;
      const r = el.getBoundingClientRect();
      return r.width >= 18 && r.height >= 16;
    });

    // Draw outer containers first so child boxes paint cleanly on top
    boxes.forEach((el, idx) => {
      const st = window.getComputedStyle(el);
      const r = el.getBoundingClientRect();
      const x = r.left - cr.left;
      const y = r.top - cr.top;
      const w = r.width;
      const h = r.height;

      const cls = typeof el.className === 'string' ? el.className : '';
      const isCircle =
        (parseFloat(st.borderTopLeftRadius) >= Math.min(w, h) * 0.45 && Math.abs(w - h) <= 8) ||
        cls.includes('sum-node');
      const isDashed = st.borderTopStyle === 'dashed' || cls.includes('subsystem') || cls.includes('sketch-zone') || cls.includes('lane');
      const isPrimary = cls.includes('primary') || cls.includes('core') || cls.includes('hero') || cls.includes('highlight');
      const isAccent = cls.includes('accent') || cls.includes('alarm') || cls.includes('warn');

      const stroke = isAccent ? '#C2410C' : isPrimary ? '#1E40AF' : '#292524';
      const fill = isAccent ? '#FFF7ED' : isPrimary ? '#EFF6FF' : isDashed ? 'rgba(247, 243, 232, 0.55)' : '#FFFFFF';
      const seed = hashStr((el.id || cls || 'box') + ':' + idx);

      if (isCircle) {
        svg.appendChild(
          ellipse(x + w / 2, y + h / 2, w / 2, h / 2, {
            stroke,
            strokeWidth: o.strokeWidth,
            fill,
            roughness: o.roughness,
            seed,
          })
        );
      } else {
        svg.appendChild(
          rect(x, y, w, h, {
            stroke,
            strokeWidth: isPrimary || isAccent ? o.strokeWidth + 0.35 : o.strokeWidth,
            fill,
            hachure: (isPrimary || isAccent) && !isDashed && w * h < 180000,
            hachureColor: stroke,
            hachureGap: 8.5,
            hachureOpacity: 0.13,
            roughness: isDashed ? o.roughness * 0.85 : o.roughness,
            dashed: isDashed ? '7 5' : false,
            seed,
          })
        );
      }

      // Hide rigid CSS border & background so hand-drawn SVG outline takes over cleanly
      el.style.setProperty('border-color', 'transparent', 'important');
      el.style.setProperty('background', 'transparent', 'important');
      el.style.setProperty('box-shadow', 'none', 'important');
    });

    // Roughify existing connector links gently
    const links = canvas.querySelectorAll('svg.vc-connector-layer path.vc-link, svg.vc-connector-layer path.vc-bus-trunk, svg.vc-connector-layer path.vc-bus-branch');
    links.forEach((p, i) => {
      roughifySvgPath(p, 700 + i * 29);
    });

    return { svg, sketchedCount: boxes.length, roughifiedLinks: links.length };
  }

  const VisualSketch = {
    version: '3.3.0',
    line,
    rect,
    ellipse,
    hachureRect,
    roughifySvgPath,
    applyToCanvas,
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = VisualSketch;
  }
  global.VisualSketch = VisualSketch;
})(typeof window !== 'undefined' ? window : globalThis);
