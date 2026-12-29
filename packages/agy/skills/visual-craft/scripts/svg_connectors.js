/**
 * Visual Studio v3.0 - Zero-dependency SVG Connector, Zoom Funnel & Signal Bus Engine.
 * Exposes window.VisualConnectors = { drawLinks, drawFunnel, drawBus, clear, version }.
 *
 * Usage:
 *   <script src="../scripts/svg_connectors.js"></script>
 *   <script>
 *     VisualConnectors.drawLinks([
 *       { from: '#a', to: '#b', type: 'bezier', label: 'TCP/TLS', arrow: 'both' }
 *     ], { canvas: '#canvas' });
 *     VisualConnectors.drawFunnel('#overview-card', '#hero-panel', { canvas: '#canvas' });
 *     VisualConnectors.drawBus(['#n1', '#n2', '#n3'], { canvas: '#canvas', busLabel: 'Event Bus' });
 *   </script>
 */
(function (global) {
  'use strict';

  const SVG_NS = 'http://www.w3.org/2000/svg';

  const DEFAULTS = {
    canvas: '#canvas',
    zIndex: 30,
    color: '#475569',
    strokeWidth: 1.75,
    type: 'bezier',
    curvature: 0.42,
    radius: 10,
    arrow: 'end',
    arrowStyle: 'classic',
    arrowSize: 7,
    autoSpread: true,
    avoidObstacles: true,
    obstacleSelector: '.card, [data-node], [data-obstacle]',
    labelBg: '#FFFFFF',
    labelColor: '#1E293B',
    labelFontSize: 11,
    fontFamily: '"Microsoft YaHei", "PingFang SC", "Segoe UI", system-ui, sans-serif',
  };

  function isTikzThemeActive() {
    try {
      return document.documentElement && document.documentElement.getAttribute('data-theme') === 'latex-tikz-minimal';
    } catch (_) {
      return false;
    }
  }

  function el(tag, attrs) {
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

  function resolveElement(ref, root) {
    if (!ref) return null;
    if (ref instanceof Element) return ref;
    if (typeof ref === 'string') {
      const scope = root && root.querySelector ? root : document;
      return scope.querySelector(ref) || document.querySelector(ref);
    }
    return null;
  }

  function resolveCanvas(canvasRef) {
    const c = resolveElement(canvasRef || DEFAULTS.canvas, document);
    return c || document.body;
  }

  function ensureSvgLayer(canvas, svgRef, zIndex, role) {
    const layerRole = role || 'overlay';
    let svg = resolveElement(svgRef, canvas);
    if (!svg) {
      svg = canvas.querySelector(`:scope > svg[data-vc-layer="${layerRole}"]`) ||
            canvas.querySelector(`svg[data-vc-layer="${layerRole}"]`);
    }
    const cw = Math.max(canvas.scrollWidth, Math.round(canvas.getBoundingClientRect().width));
    const ch = Math.max(canvas.scrollHeight, Math.round(canvas.getBoundingClientRect().height));

    if (!svg) {
      const cs = window.getComputedStyle(canvas);
      if (cs.position === 'static') {
        canvas.style.position = 'relative';
      }
      svg = el('svg', {
        class: `vc-connector-layer vc-${layerRole}-layer`,
        'data-vc-layer': layerRole,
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
      svg.style.zIndex = String(zIndex !== undefined ? zIndex : DEFAULTS.zIndex);
      canvas.appendChild(svg);
    } else {
      if (zIndex !== undefined && !svgRef) {
        svg.style.zIndex = String(zIndex);
      }
      if (!svg.getAttribute('width') && cw > 0) svg.setAttribute('width', String(cw));
      if (!svg.getAttribute('height') && ch > 0) svg.setAttribute('height', String(ch));
      if (!svg.getAttribute('viewBox') && cw > 0 && ch > 0) {
        svg.setAttribute('viewBox', `0 0 ${cw} ${ch}`);
      }
    }

    let defs = svg.querySelector(':scope > defs');
    if (!defs) {
      defs = el('defs');
      svg.insertBefore(defs, svg.firstChild);
    }
    return { svg, defs };
  }

  function getRelativeRect(elem, originRect) {
    const r = elem.getBoundingClientRect();
    return {
      left: r.left - originRect.left,
      top: r.top - originRect.top,
      right: r.right - originRect.left,
      bottom: r.bottom - originRect.top,
      width: r.width,
      height: r.height,
      cx: r.left - originRect.left + r.width / 2,
      cy: r.top - originRect.top + r.height / 2,
    };
  }

  function sanitizeId(str) {
    return String(str).replace(/[^a-zA-Z0-9_-]/g, '_');
  }

  function ensureArrowMarker(defs, color, size, direction, arrowStyle) {
    const sz = size || DEFAULTS.arrowSize;
    const style = arrowStyle || 'classic';
    const id = sanitizeId(`vc-arr-${style}-${direction}-${color}-${sz}`);
    if (defs.querySelector(`[id="${id}"]`)) return id;

    const isStealth = style === 'stealth' || style === 'latex' || style === 'tikz';
    const marker = el('marker', {
      id,
      viewBox: '0 0 10 10',
      refX: direction === 'start' ? (isStealth ? '1.2' : '1.5') : (isStealth ? '8.8' : '8.5'),
      refY: '5',
      markerWidth: sz,
      markerHeight: sz,
      orient: 'auto',
      markerUnits: 'userSpaceOnUse',
    });

    const d = isStealth
      ? (direction === 'start'
          ? 'M 9 1.6 L 1.2 5 L 9 8.4 L 6.9 5 z'
          : 'M 1 1.6 L 8.8 5 L 1 8.4 L 3.1 5 z')
      : (direction === 'start'
          ? 'M 9 1.5 L 1.5 5 L 9 8.5 z'
          : 'M 1 1.5 L 8.5 5 L 1 8.5 z');

    marker.appendChild(el('path', { d, fill: color }));
    defs.appendChild(marker);
    return id;
  }

  function inferAutoSides(ra, rb) {
    const dx = rb.cx - ra.cx;
    const dy = rb.cy - ra.cy;
    const horizGap = Math.max(rb.left - ra.right, ra.left - rb.right);
    const vertGap = Math.max(rb.top - ra.bottom, ra.top - rb.bottom);

    if (horizGap >= vertGap) {
      return dx >= 0 ? ['right', 'left'] : ['left', 'right'];
    }
    return dy >= 0 ? ['bottom', 'top'] : ['top', 'bottom'];
  }

  function anchorPoint(rect, side, port, offset) {
    const p = typeof port === 'number' ? Math.max(0.05, Math.min(0.95, port)) : 0.5;
    const ox = (offset && offset[0]) || 0;
    const oy = (offset && offset[1]) || 0;

    if (side && typeof side === 'object' && typeof side.x === 'number' && typeof side.y === 'number') {
      return {
        x: rect.left + rect.width * side.x + ox,
        y: rect.top + rect.height * side.y + oy,
        side: side.x <= 0.15 ? 'left' : side.x >= 0.85 ? 'right' : side.y <= 0.15 ? 'top' : 'bottom',
      };
    }

    switch (side) {
      case 'top':
        return { x: rect.left + rect.width * p + ox, y: rect.top + oy, side: 'top' };
      case 'bottom':
        return { x: rect.left + rect.width * p + ox, y: rect.bottom + oy, side: 'bottom' };
      case 'left':
        return { x: rect.left + ox, y: rect.top + rect.height * p + oy, side: 'left' };
      case 'right':
        return { x: rect.right + ox, y: rect.top + rect.height * p + oy, side: 'right' };
      case 'top-left':
        return { x: rect.left + ox, y: rect.top + oy, side: 'top' };
      case 'top-right':
        return { x: rect.right + ox, y: rect.top + oy, side: 'top' };
      case 'bottom-left':
        return { x: rect.left + ox, y: rect.bottom + oy, side: 'bottom' };
      case 'bottom-right':
        return { x: rect.right + ox, y: rect.bottom + oy, side: 'bottom' };
      case 'center':
      default:
        return { x: rect.cx + ox, y: rect.cy + oy, side: 'center' };
    }
  }

  function sideVector(side) {
    switch (side) {
      case 'right': return [1, 0];
      case 'left': return [-1, 0];
      case 'bottom': return [0, 1];
      case 'top': return [0, -1];
      default: return [0, 0];
    }
  }

  function fmt(n) {
    return Number(n.toFixed(1));
  }

  function buildStraightPath(p1, p2, via) {
    const pts = [p1];
    if (Array.isArray(via)) {
      for (const v of via) pts.push({ x: v.x, y: v.y });
    }
    pts.push(p2);
    return pts.map((p, idx) => `${idx === 0 ? 'M' : 'L'} ${fmt(p.x)} ${fmt(p.y)}`).join(' ');
  }

  function buildBezierPath(p1, p2, curvature) {
    const dx = p2.x - p1.x;
    const dy = p2.y - p1.y;
    const dist = Math.hypot(dx, dy);
    const k = Math.max(24, Math.min(180, dist * (curvature || DEFAULTS.curvature)));

    let [vx1, vy1] = sideVector(p1.side);
    let [vx2, vy2] = sideVector(p2.side);

    if (vx1 === 0 && vy1 === 0) {
      const len = dist || 1;
      vx1 = dx / len;
      vy1 = dy / len;
    }
    if (vx2 === 0 && vy2 === 0) {
      const len = dist || 1;
      vx2 = -dx / len;
      vy2 = -dy / len;
    }

    const c1x = p1.x + vx1 * k;
    const c1y = p1.y + vy1 * k;
    const c2x = p2.x + vx2 * k;
    const c2y = p2.y + vy2 * k;

    return `M ${fmt(p1.x)} ${fmt(p1.y)} C ${fmt(c1x)} ${fmt(c1y)}, ${fmt(c2x)} ${fmt(c2y)}, ${fmt(p2.x)} ${fmt(p2.y)}`;
  }

  function dedupeCollinear(points) {
    const out = [];
    for (const p of points) {
      if (out.length > 0) {
        const prev = out[out.length - 1];
        if (Math.hypot(p.x - prev.x, p.y - prev.y) < 0.5) continue;
      }
      out.push(p);
    }
    if (out.length <= 2) return out;
    const clean = [out[0]];
    for (let i = 1; i < out.length - 1; i++) {
      const a = clean[clean.length - 1];
      const b = out[i];
      const c = out[i + 1];
      const cross = (b.x - a.x) * (c.y - b.y) - (b.y - a.y) * (c.x - b.x);
      if (Math.abs(cross) > 0.5) {
        clean.push(b);
      }
    }
    clean.push(out[out.length - 1]);
    return clean;
  }

  function roundedPolylinePath(points, radius) {
    const pts = dedupeCollinear(points);
    if (pts.length < 2) return '';
    if (pts.length === 2 || !radius || radius <= 0) {
      return pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${fmt(p.x)} ${fmt(p.y)}`).join(' ');
    }

    let d = `M ${fmt(pts[0].x)} ${fmt(pts[0].y)}`;
    for (let i = 1; i < pts.length - 1; i++) {
      const prev = pts[i - 1];
      const curr = pts[i];
      const next = pts[i + 1];

      const v1x = curr.x - prev.x;
      const v1y = curr.y - prev.y;
      const len1 = Math.hypot(v1x, v1y);

      const v2x = next.x - curr.x;
      const v2y = next.y - curr.y;
      const len2 = Math.hypot(v2x, v2y);

      const r = Math.min(radius, len1 * 0.45, len2 * 0.45);
      if (r < 0.5) {
        d += ` L ${fmt(curr.x)} ${fmt(curr.y)}`;
        continue;
      }

      const sx = curr.x - (v1x / len1) * r;
      const sy = curr.y - (v1y / len1) * r;
      const ex = curr.x + (v2x / len2) * r;
      const ey = curr.y + (v2y / len2) * r;

      d += ` L ${fmt(sx)} ${fmt(sy)} Q ${fmt(curr.x)} ${fmt(curr.y)}, ${fmt(ex)} ${fmt(ey)}`;
    }
    const last = pts[pts.length - 1];
    d += ` L ${fmt(last.x)} ${fmt(last.y)}`;
    return d;
  }

  function buildOrthoWaypoints(p1, p2, via) {
    if (Array.isArray(via) && via.length > 0) {
      return [p1, ...via, p2];
    }

    const s1 = p1.side;
    const s2 = p2.side;
    const h1 = s1 === 'left' || s1 === 'right';
    const h2 = s2 === 'left' || s2 === 'right';
    const stub = 22;

    if (h1 && h2) {
      const midX = typeof via === 'number' ? via : (p1.x + p2.x) / 2;
      const forward = (s1 === 'right' && p2.x >= p1.x + 8) || (s1 === 'left' && p2.x <= p1.x - 8);
      if (forward && s1 !== s2) {
        return [p1, { x: midX, y: p1.y }, { x: midX, y: p2.y }, p2];
      }
      // Same-side U-bend or backwards route
      const dir1 = s1 === 'right' ? 1 : -1;
      const dir2 = s2 === 'right' ? 1 : -1;
      const xA = s1 === s2
        ? (dir1 > 0 ? Math.max(p1.x, p2.x) + stub : Math.min(p1.x, p2.x) - stub)
        : p1.x + dir1 * stub;
      if (s1 === s2) {
        return [p1, { x: xA, y: p1.y }, { x: xA, y: p2.y }, p2];
      }
      const midY = (p1.y + p2.y) / 2;
      return [
        p1,
        { x: p1.x + dir1 * stub, y: p1.y },
        { x: p1.x + dir1 * stub, y: midY },
        { x: p2.x + dir2 * stub, y: midY },
        { x: p2.x + dir2 * stub, y: p2.y },
        p2,
      ];
    }

    if (!h1 && !h2) {
      const midY = typeof via === 'number' ? via : (p1.y + p2.y) / 2;
      const forward = (s1 === 'bottom' && p2.y >= p1.y + 8) || (s1 === 'top' && p2.y <= p1.y - 8);
      if (forward && s1 !== s2) {
        return [p1, { x: p1.x, y: midY }, { x: p2.x, y: midY }, p2];
      }
      const dir1 = s1 === 'bottom' ? 1 : -1;
      const dir2 = s2 === 'bottom' ? 1 : -1;
      if (s1 === s2) {
        const yA = dir1 > 0 ? Math.max(p1.y, p2.y) + stub : Math.min(p1.y, p2.y) - stub;
        return [p1, { x: p1.x, y: yA }, { x: p2.x, y: yA }, p2];
      }
      const midX = (p1.x + p2.x) / 2;
      return [
        p1,
        { x: p1.x, y: p1.y + dir1 * stub },
        { x: midX, y: p1.y + dir1 * stub },
        { x: midX, y: p2.y + dir2 * stub },
        { x: p2.x, y: p2.y + dir2 * stub },
        p2,
      ];
    }

    // Perpendicular L-bend (horizontal to vertical or vertical to horizontal)
    if (h1 && !h2) {
      const dir1 = s1 === 'right' ? 1 : -1;
      const dir2 = s2 === 'bottom' ? 1 : -1;
      const okX = dir1 > 0 ? p2.x > p1.x + 6 : p2.x < p1.x - 6;
      const okY = dir2 > 0 ? p1.y > p2.y + 6 : p1.y < p2.y - 6;
      if (okX && okY) {
        return [p1, { x: p2.x, y: p1.y }, p2];
      }
      const x1 = p1.x + dir1 * stub;
      const y2 = p2.y + dir2 * stub;
      return [p1, { x: x1, y: p1.y }, { x: x1, y: y2 }, { x: p2.x, y: y2 }, p2];
    } else {
      const dir1 = s1 === 'bottom' ? 1 : -1;
      const dir2 = s2 === 'right' ? 1 : -1;
      const okY = dir1 > 0 ? p2.y > p1.y + 6 : p2.y < p1.y - 6;
      const okX = dir2 > 0 ? p1.x > p2.x + 6 : p1.x < p2.x - 6;
      if (okX && okY) {
        return [p1, { x: p1.x, y: p2.y }, p2];
      }
      const y1 = p1.y + dir1 * stub;
      const x2 = p2.x + dir2 * stub;
      return [p1, { x: p1.x, y: y1 }, { x: x2, y: y1 }, { x: x2, y: p2.y }, p2];
    }
  }

  function boxesOverlap(a, b, pad) {
    const p = pad || 0;
    return !(
      a.right + p <= b.left ||
      a.left - p >= b.right ||
      a.bottom + p <= b.top ||
      a.top - p >= b.bottom
    );
  }

  function collectObstacles(canvas, originRect, selector) {
    if (!selector) return [];
    const list = [];
    const nodes = canvas.querySelectorAll(selector);
    for (const node of nodes) {
      if (node.closest('svg.vc-connector-layer')) continue;
      const st = window.getComputedStyle(node);
      if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) === 0) continue;
      const r = getRelativeRect(node, originRect);
      if (r.width > 4 && r.height > 4) {
        list.push(r);
      }
    }
    return list;
  }

  function placePillLabel(container, pathEl, text, cfg, obstacles, placedPills) {
    const fontSize = Math.max(10, cfg.labelFontSize || DEFAULTS.labelFontSize);
    const padX = 7;
    const padY = 3;

    const g = el('g', { class: 'vc-label-pill' });
    const textEl = el('text', {
      x: 0,
      y: 0,
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      fill: cfg.labelColor || DEFAULTS.labelColor,
      'font-size': fontSize,
      'font-weight': cfg.labelFontWeight || '600',
      'font-family': cfg.fontFamily || DEFAULTS.fontFamily,
    });
    textEl.textContent = text;

    const rectEl = el('rect', {
      rx: 9,
      ry: 9,
      fill: cfg.labelBg || DEFAULTS.labelBg,
      stroke: cfg.labelBorder || cfg.color || '#CBD5E1',
      'stroke-width': 1,
    });

    g.appendChild(rectEl);
    g.appendChild(textEl);
    container.appendChild(g);

    let tw = text.length * fontSize * 0.62;
    let th = fontSize * 1.25;
    try {
      const bb = textEl.getBBox();
      if (bb.width > 0 && bb.height > 0) {
        tw = bb.width;
        th = bb.height;
      }
    } catch (_) {
      // Fallback to estimated dimensions
    }

    const pw = tw + padX * 2;
    const ph = Math.max(18, th + padY * 2);

    let totalLen = 0;
    try {
      totalLen = pathEl.getTotalLength();
    } catch (_) {
      totalLen = 0;
    }

    const baseT = typeof cfg.labelPos === 'number' ? Math.max(0.1, Math.min(0.9, cfg.labelPos)) : 0.5;
    const offX = (cfg.labelOffset && cfg.labelOffset[0]) || 0;
    const offY = (cfg.labelOffset && cfg.labelOffset[1]) || 0;

    function sampleAt(t, normalShift) {
      if (totalLen <= 0) {
        return { x: offX, y: offY };
      }
      const len = totalLen * t;
      const pt = pathEl.getPointAtLength(len);
      if (!normalShift) {
        return { x: pt.x + offX, y: pt.y + offY };
      }
      const pA = pathEl.getPointAtLength(Math.max(0, len - 2));
      const pB = pathEl.getPointAtLength(Math.min(totalLen, len + 2));
      const tx = pB.x - pA.x;
      const ty = pB.y - pA.y;
      const tl = Math.hypot(tx, ty) || 1;
      const nx = -ty / tl;
      const ny = tx / tl;
      return { x: pt.x + nx * normalShift + offX, y: pt.y + ny * normalShift + offY };
    }

    const allBlockers = cfg.avoidObstacles ? obstacles.concat(placedPills) : placedPills;
    const tCandidates = [baseT];
    for (const dt of [0.08, -0.08, 0.16, -0.16, 0.24, -0.24]) {
      const cand = baseT + dt;
      if (cand >= 0.16 && cand <= 0.84) tCandidates.push(cand);
    }
    const nCandidates = [0, -14, 14, -24, 24];

    let bestPos = sampleAt(baseT, 0);
    let bestScore = Infinity;

    for (const t of tCandidates) {
      for (const n of nCandidates) {
        const pos = sampleAt(t, n);
        const box = {
          left: pos.x - pw / 2,
          right: pos.x + pw / 2,
          top: pos.y - ph / 2,
          bottom: pos.y + ph / 2,
        };
        let hits = 0;
        for (const obs of allBlockers) {
          if (boxesOverlap(box, obs, 2)) hits++;
        }
        const penalty = hits * 1000 + Math.abs(t - baseT) * 40 + Math.abs(n) * 1.5;
        if (penalty < bestScore) {
          bestScore = penalty;
          bestPos = pos;
          if (hits === 0 && t === baseT && n === 0) break;
        }
      }
      if (bestScore === 0) break;
    }

    const finalBox = {
      left: bestPos.x - pw / 2,
      right: bestPos.x + pw / 2,
      top: bestPos.y - ph / 2,
      bottom: bestPos.y + ph / 2,
    };
    placedPills.push(finalBox);

    const pillR = cfg.preset === 'tikz' || isTikzThemeActive() ? '2' : fmt(ph / 2);
    rectEl.setAttribute('x', fmt(finalBox.left));
    rectEl.setAttribute('y', fmt(finalBox.top));
    rectEl.setAttribute('width', fmt(pw));
    rectEl.setAttribute('height', fmt(ph));
    rectEl.setAttribute('rx', pillR);
    rectEl.setAttribute('ry', pillR);
    textEl.setAttribute('x', fmt(bestPos.x));
    textEl.setAttribute('y', fmt(bestPos.y));

    return g;
  }

  /**
   * Draw smart SVG connector links between elements or points.
   * Supports 'bezier', 'ortho-round', and 'straight' paths, bidirectional arrows,
   * TikZ stealth preset (`preset: 'tikz'` or auto when data-theme="latex-tikz-minimal"),
   * automatic multi-port edge spreading, and obstacle-aware pill labels.
   */
  function drawLinks(links, options) {
    const useTikz = (options && options.preset === 'tikz') || (!(options && options.preset) && isTikzThemeActive());
    const tikzDefaults = useTikz
      ? {
          color: '#111111',
          strokeWidth: 1.15,
          type: 'ortho-round',
          radius: 2,
          arrowStyle: 'stealth',
          arrowSize: 6.5,
          labelBg: '#FFFFFF',
          labelColor: '#111111',
          fontFamily: '"Times New Roman", "SimSun", "Songti SC", serif',
        }
      : {};
    const opts = Object.assign({}, DEFAULTS, tikzDefaults, options || {});
    const canvas = resolveCanvas(opts.canvas);
    const { svg, defs } = ensureSvgLayer(canvas, opts.svg, opts.zIndex, 'overlay');

    if (opts.clear) {
      svg.querySelectorAll('.vc-links-group').forEach((n) => n.remove());
    }

    const originRect = svg.getBoundingClientRect();
    const obstacles = opts.avoidObstacles
      ? collectObstacles(canvas, originRect, opts.obstacleSelector)
      : [];
    const placedPills = [];

    const group = el('g', { class: 'vc-links-group' });
    svg.appendChild(group);

    // Pre-resolve geometry and optionally spread shared edge ports
    const resolved = [];
    const portBuckets = new Map();

    function registerPort(elObj, side, idx, endKey, explicitPort) {
      if (!opts.autoSpread || !elObj || typeof explicitPort === 'number') return;
      if (!['top', 'bottom', 'left', 'right'].includes(side)) return;
      if (!elObj.__vcUid) elObj.__vcUid = 'n' + Math.random().toString(36).slice(2, 9);
      const key = `${elObj.__vcUid}:${side}`;
      if (!portBuckets.has(key)) portBuckets.set(key, []);
      portBuckets.get(key).push({ idx, endKey });
    }

    (links || []).forEach((spec, idx) => {
      const fromIsPoint = spec.from && typeof spec.from === 'object' && !(spec.from instanceof Element) && typeof spec.from.x === 'number';
      const toIsPoint = spec.to && typeof spec.to === 'object' && !(spec.to instanceof Element) && typeof spec.to.x === 'number';

      const fromEl = fromIsPoint ? null : resolveElement(spec.from, canvas);
      const toEl = toIsPoint ? null : resolveElement(spec.to, canvas);
      if ((!fromIsPoint && !fromEl) || (!toIsPoint && !toEl)) return;

      const ra = fromIsPoint
        ? { left: spec.from.x, right: spec.from.x, top: spec.from.y, bottom: spec.from.y, width: 0, height: 0, cx: spec.from.x, cy: spec.from.y }
        : getRelativeRect(fromEl, originRect);
      const rb = toIsPoint
        ? { left: spec.to.x, right: spec.to.x, top: spec.to.y, bottom: spec.to.y, width: 0, height: 0, cx: spec.to.x, cy: spec.to.y }
        : getRelativeRect(toEl, originRect);

      const [autoFrom, autoTo] = inferAutoSides(ra, rb);
      const fromSide = (!spec.fromAnchor || spec.fromAnchor === 'auto') ? (spec.fromSide || autoFrom) : spec.fromAnchor;
      const toSide = (!spec.toAnchor || spec.toAnchor === 'auto') ? (spec.toSide || autoTo) : spec.toAnchor;

      const entry = {
        spec,
        fromEl,
        toEl,
        ra,
        rb,
        fromSide,
        toSide,
        fromPort: spec.fromPort,
        toPort: spec.toPort,
      };
      resolved.push(entry);
      const rIdx = resolved.length - 1;
      registerPort(fromEl, fromSide, rIdx, 'fromPort', spec.fromPort);
      registerPort(toEl, toSide, rIdx, 'toPort', spec.toPort);
    });

    // Distribute ports evenly along [0.28, 0.72] when multiple links share an edge
    for (const entries of portBuckets.values()) {
      if (entries.length <= 1) continue;
      entries.forEach((item, i) => {
        const frac = 0.28 + (0.44 * i) / (entries.length - 1);
        resolved[item.idx][item.endKey] = frac;
      });
    }

    const created = [];
    for (const item of resolved) {
      const s = item.spec;
      const p1 = anchorPoint(item.ra, item.fromSide, item.fromPort, s.fromOffset);
      const p2 = anchorPoint(item.rb, item.toSide, item.toPort, s.toOffset);

      const type = s.type || opts.type;
      let d;
      if (type === 'straight') {
        d = buildStraightPath(p1, p2, s.via);
      } else if (type === 'ortho-round' || type === 'ortho') {
        const wps = buildOrthoWaypoints(p1, p2, s.via);
        d = roundedPolylinePath(wps, type === 'ortho' ? 0 : (s.radius !== undefined ? s.radius : opts.radius));
      } else {
        d = buildBezierPath(p1, p2, s.curvature !== undefined ? s.curvature : opts.curvature);
      }

      const color = s.color || opts.color;
      const strokeWidth = s.strokeWidth !== undefined ? s.strokeWidth : opts.strokeWidth;
      const arrowMode = s.bidirectional ? 'both' : (s.arrow !== undefined ? s.arrow : opts.arrow);
      const arrowSize = s.arrowSize || opts.arrowSize;

      const pathAttrs = {
        d,
        fill: 'none',
        stroke: color,
        'stroke-width': strokeWidth,
        'stroke-linecap': 'round',
        'stroke-linejoin': 'round',
        class: s.className ? `vc-link ${s.className}` : 'vc-link',
      };

      if (s.dashed === true) {
        pathAttrs['stroke-dasharray'] = '5 4';
      } else if (typeof s.dashed === 'string' && s.dashed) {
        pathAttrs['stroke-dasharray'] = s.dashed;
      }

      const arrowStyle = s.arrowStyle || opts.arrowStyle;
      if (arrowMode === 'end' || arrowMode === 'both') {
        const endId = ensureArrowMarker(defs, color, arrowSize, 'end', arrowStyle);
        pathAttrs['marker-end'] = `url(#${endId})`;
      }
      if (arrowMode === 'start' || arrowMode === 'both') {
        const startId = ensureArrowMarker(defs, color, arrowSize, 'start', arrowStyle);
        pathAttrs['marker-start'] = `url(#${startId})`;
      }

      const pathEl = el('path', pathAttrs);
      group.appendChild(pathEl);

      let labelEl = null;
      if (s.label) {
        const labelCfg = Object.assign({}, opts, s, { color });
        labelEl = placePillLabel(group, pathEl, s.label, labelCfg, obstacles, placedPills);
      }

      created.push({ path: pathEl, label: labelEl, from: p1, to: p2 });
    }

    return { svg, group, links: created };
  }

  /**
   * Draw a pixel-accurate zoom funnel connecting a source overview card
   * to an expanded hero cutaway panel.
   */
  function drawFunnel(sourceRef, targetRef, options) {
    const opts = Object.assign({
      canvas: DEFAULTS.canvas,
      svg: null,
      direction: 'auto',
      curve: 'bezier',
      fill: 'rgba(37, 99, 235, 0.09)',
      gradient: true,
      gradientColor: null,
      gradientFromOpacity: 0.14,
      gradientToOpacity: 0.025,
      stroke: '#2563EB',
      strokeWidth: 1.4,
      strokeDasharray: '5 4',
      sourceInset: 4,
      targetInset: 10,
      zIndex: 5,
      clear: false,
    }, options || {});

    const canvas = resolveCanvas(opts.canvas);
    const srcEl = resolveElement(sourceRef, canvas);
    const tgtEl = resolveElement(targetRef, canvas);
    if (!srcEl || !tgtEl) return null;

    const { svg, defs } = ensureSvgLayer(canvas, opts.svg, opts.zIndex, 'underlay');
    if (opts.clear) {
      svg.querySelectorAll('.vc-funnel-group').forEach((n) => n.remove());
    }

    const originRect = svg.getBoundingClientRect();
    const rs = getRelativeRect(srcEl, originRect);
    const rt = getRelativeRect(tgtEl, originRect);

    let dir = opts.direction;
    if (!dir || dir === 'auto') {
      const dx = rt.cx - rs.cx;
      const dy = rt.cy - rs.cy;
      if (Math.abs(dy) >= Math.abs(dx)) {
        dir = dy >= 0 ? 'down' : 'up';
      } else {
        dir = dx >= 0 ? 'right' : 'left';
      }
    }

    const si = opts.sourceInset;
    const ti = opts.targetInset;
    let s1, s2, t1, t2;

    if (dir === 'down') {
      s1 = { x: rs.left + si, y: rs.bottom };
      s2 = { x: rs.right - si, y: rs.bottom };
      t1 = { x: rt.left + ti, y: rt.top };
      t2 = { x: rt.right - ti, y: rt.top };
    } else if (dir === 'up') {
      s1 = { x: rs.left + si, y: rs.top };
      s2 = { x: rs.right - si, y: rs.top };
      t1 = { x: rt.left + ti, y: rt.bottom };
      t2 = { x: rt.right - ti, y: rt.bottom };
    } else if (dir === 'right') {
      s1 = { x: rs.right, y: rs.top + si };
      s2 = { x: rs.right, y: rs.bottom - si };
      t1 = { x: rt.left, y: rt.top + ti };
      t2 = { x: rt.left, y: rt.bottom - ti };
    } else {
      s1 = { x: rs.left, y: rs.top + si };
      s2 = { x: rs.left, y: rs.bottom - si };
      t1 = { x: rt.right, y: rt.top + ti };
      t2 = { x: rt.right, y: rt.bottom - ti };
    }

    const vertical = dir === 'down' || dir === 'up';
    let edge1D, edge2D, fillD;

    if (opts.curve === 'straight') {
      edge1D = `M ${fmt(s1.x)} ${fmt(s1.y)} L ${fmt(t1.x)} ${fmt(t1.y)}`;
      edge2D = `M ${fmt(s2.x)} ${fmt(s2.y)} L ${fmt(t2.x)} ${fmt(t2.y)}`;
      fillD = `M ${fmt(s1.x)} ${fmt(s1.y)} L ${fmt(t1.x)} ${fmt(t1.y)} L ${fmt(t2.x)} ${fmt(t2.y)} L ${fmt(s2.x)} ${fmt(s2.y)} Z`;
    } else if (vertical) {
      const midY = (s1.y + t1.y) / 2;
      edge1D = `M ${fmt(s1.x)} ${fmt(s1.y)} C ${fmt(s1.x)} ${fmt(midY)}, ${fmt(t1.x)} ${fmt(midY)}, ${fmt(t1.x)} ${fmt(t1.y)}`;
      edge2D = `M ${fmt(s2.x)} ${fmt(s2.y)} C ${fmt(s2.x)} ${fmt(midY)}, ${fmt(t2.x)} ${fmt(midY)}, ${fmt(t2.x)} ${fmt(t2.y)}`;
      fillD = `M ${fmt(s1.x)} ${fmt(s1.y)} C ${fmt(s1.x)} ${fmt(midY)}, ${fmt(t1.x)} ${fmt(midY)}, ${fmt(t1.x)} ${fmt(t1.y)} L ${fmt(t2.x)} ${fmt(t2.y)} C ${fmt(t2.x)} ${fmt(midY)}, ${fmt(s2.x)} ${fmt(midY)}, ${fmt(s2.x)} ${fmt(s2.y)} Z`;
    } else {
      const midX = (s1.x + t1.x) / 2;
      edge1D = `M ${fmt(s1.x)} ${fmt(s1.y)} C ${fmt(midX)} ${fmt(s1.y)}, ${fmt(midX)} ${fmt(t1.y)}, ${fmt(t1.x)} ${fmt(t1.y)}`;
      edge2D = `M ${fmt(s2.x)} ${fmt(s2.y)} C ${fmt(midX)} ${fmt(s2.y)}, ${fmt(midX)} ${fmt(t2.y)}, ${fmt(t2.x)} ${fmt(t2.y)}`;
      fillD = `M ${fmt(s1.x)} ${fmt(s1.y)} C ${fmt(midX)} ${fmt(s1.y)}, ${fmt(midX)} ${fmt(t1.y)}, ${fmt(t1.x)} ${fmt(t1.y)} L ${fmt(t2.x)} ${fmt(t2.y)} C ${fmt(midX)} ${fmt(t2.y)}, ${fmt(midX)} ${fmt(s2.y)}, ${fmt(s2.x)} ${fmt(s2.y)} Z`;
    }

    let fillAttr = opts.fill;
    if (opts.gradient) {
      const gid = 'vc-funnel-grad-' + Math.random().toString(36).slice(2, 8);
      const gradColor = opts.gradientColor || opts.stroke || '#2563EB';
      const lg = el('linearGradient', {
        id: gid,
        x1: dir === 'left' ? '100%' : '0%',
        y1: dir === 'up' ? '100%' : '0%',
        x2: dir === 'right' ? '100%' : '0%',
        y2: dir === 'down' ? '100%' : '0%',
      });
      lg.appendChild(el('stop', { offset: '0%', 'stop-color': gradColor, 'stop-opacity': opts.gradientFromOpacity }));
      lg.appendChild(el('stop', { offset: '100%', 'stop-color': gradColor, 'stop-opacity': opts.gradientToOpacity }));
      defs.appendChild(lg);
      fillAttr = `url(#${gid})`;
    }

    const group = el('g', { class: 'vc-funnel-group' });
    const fillPath = el('path', { d: fillD, fill: fillAttr, stroke: 'none', class: 'vc-funnel-fill' });
    const edgeAttrs = {
      fill: 'none',
      stroke: opts.stroke,
      'stroke-width': opts.strokeWidth,
      'stroke-linecap': 'round',
      class: 'vc-funnel-edge',
    };
    if (opts.strokeDasharray) edgeAttrs['stroke-dasharray'] = opts.strokeDasharray;

    const e1 = el('path', Object.assign({ d: edge1D }, edgeAttrs));
    const e2 = el('path', Object.assign({ d: edge2D }, edgeAttrs));

    group.appendChild(fillPath);
    group.appendChild(e1);
    group.appendChild(e2);
    svg.appendChild(group);

    return { svg, group, fillPath, edges: [e1, e2] };
  }

  /**
   * Draw a shared horizontal or vertical signal/data bus with tap branches
   * to multiple nodes.
   */
  function drawBus(nodes, options) {
    const opts = Object.assign({
      canvas: DEFAULTS.canvas,
      svg: null,
      orientation: 'horizontal',
      position: 'below',
      gap: 28,
      radius: 8,
      color: '#334155',
      trunkWidth: 2.4,
      branchWidth: 1.6,
      dashed: false,
      arrow: 'both',       // 'to-node' | 'to-bus' | 'both' | 'none'
      arrowSize: 6.5,
      busLabel: '',
      busLabelPos: 0.5,
      labelBg: '#FFFFFF',
      labelColor: '#1E293B',
      labelFontSize: 11,
      extend: 14,
      endCaps: true,
      zIndex: 30,
      clear: false,
    }, options || {});

    const canvas = resolveCanvas(opts.canvas);
    const { svg, defs } = ensureSvgLayer(canvas, opts.svg, opts.zIndex, 'overlay');
    if (opts.clear) {
      svg.querySelectorAll('.vc-bus-group').forEach((n) => n.remove());
    }

    const originRect = svg.getBoundingClientRect();
    const targets = [];
    for (const item of (nodes || [])) {
      const spec = (typeof item === 'string' || item instanceof Element)
        ? { target: item }
        : item;
      const nodeEl = resolveElement(spec.target, canvas);
      if (!nodeEl) continue;
      targets.push({ spec, el: nodeEl, rect: getRelativeRect(nodeEl, originRect) });
    }
    if (targets.length === 0) return null;

    const group = el('g', { class: 'vc-bus-group' });
    svg.appendChild(group);

    const horizontal = opts.orientation !== 'vertical';
    let trunkCoord;
    if (typeof opts.position === 'number') {
      trunkCoord = opts.position;
    } else if (horizontal) {
      if (opts.position === 'above') {
        trunkCoord = Math.min(...targets.map((t) => t.rect.top)) - opts.gap;
      } else {
        trunkCoord = Math.max(...targets.map((t) => t.rect.bottom)) + opts.gap;
      }
    } else {
      if (opts.position === 'left') {
        trunkCoord = Math.min(...targets.map((t) => t.rect.left)) - opts.gap;
      } else {
        trunkCoord = Math.max(...targets.map((t) => t.rect.right)) + opts.gap;
      }
    }

    let trunkD;
    let startPt, endPt;
    if (horizontal) {
      const xs = targets.map((t) => t.rect.cx);
      const minX = Math.min(...xs) - opts.extend;
      const maxX = Math.max(...xs) + opts.extend;
      startPt = { x: minX, y: trunkCoord };
      endPt = { x: maxX, y: trunkCoord };
      trunkD = `M ${fmt(minX)} ${fmt(trunkCoord)} L ${fmt(maxX)} ${fmt(trunkCoord)}`;
    } else {
      const ys = targets.map((t) => t.rect.cy);
      const minY = Math.min(...ys) - opts.extend;
      const maxY = Math.max(...ys) + opts.extend;
      startPt = { x: trunkCoord, y: minY };
      endPt = { x: trunkCoord, y: maxY };
      trunkD = `M ${fmt(trunkCoord)} ${fmt(minY)} L ${fmt(trunkCoord)} ${fmt(maxY)}`;
    }

    const trunkAttrs = {
      d: trunkD,
      fill: 'none',
      stroke: opts.color,
      'stroke-width': opts.trunkWidth,
      'stroke-linecap': 'round',
      class: 'vc-bus-trunk',
    };
    if (opts.dashed === true) trunkAttrs['stroke-dasharray'] = '6 4';
    else if (typeof opts.dashed === 'string' && opts.dashed) trunkAttrs['stroke-dasharray'] = opts.dashed;

    const trunkEl = el('path', trunkAttrs);
    group.appendChild(trunkEl);

    if (opts.endCaps) {
      const capR = Math.max(2.5, opts.trunkWidth * 1.25);
      group.appendChild(el('circle', { cx: fmt(startPt.x), cy: fmt(startPt.y), r: capR, fill: opts.color, class: 'vc-bus-cap' }));
      group.appendChild(el('circle', { cx: fmt(endPt.x), cy: fmt(endPt.y), r: capR, fill: opts.color, class: 'vc-bus-cap' }));
    }

    const placedPills = [];
    const obstacles = collectObstacles(canvas, originRect, DEFAULTS.obstacleSelector);
    const branches = [];

    for (const t of targets) {
      const s = t.spec;
      const color = s.color || opts.color;
      const arrowMode = s.arrow !== undefined ? s.arrow : opts.arrow;
      const port = typeof s.port === 'number' ? s.port : 0.5;

      let pBus, pNode;
      if (horizontal) {
        const tapX = t.rect.left + t.rect.width * port;
        const aboveBus = t.rect.cy <= trunkCoord;
        pNode = { x: tapX, y: aboveBus ? t.rect.bottom : t.rect.top };
        pBus = { x: tapX, y: trunkCoord };
      } else {
        const tapY = t.rect.top + t.rect.height * port;
        const leftOfBus = t.rect.cx <= trunkCoord;
        pNode = { x: leftOfBus ? t.rect.right : t.rect.left, y: tapY };
        pBus = { x: trunkCoord, y: tapY };
      }

      const d = `M ${fmt(pBus.x)} ${fmt(pBus.y)} L ${fmt(pNode.x)} ${fmt(pNode.y)}`;
      const bAttrs = {
        d,
        fill: 'none',
        stroke: color,
        'stroke-width': s.strokeWidth || opts.branchWidth,
        'stroke-linecap': 'round',
        class: 'vc-bus-branch',
      };
      if (s.dashed === true) bAttrs['stroke-dasharray'] = '4 3';
      else if (typeof s.dashed === 'string' && s.dashed) bAttrs['stroke-dasharray'] = s.dashed;

      const busArrowStyle = opts.arrowStyle || (isTikzThemeActive() ? 'stealth' : 'classic');
      if (arrowMode === 'to-node' || arrowMode === 'both') {
        const id = ensureArrowMarker(defs, color, opts.arrowSize, 'end', busArrowStyle);
        bAttrs['marker-end'] = `url(#${id})`;
      }
      if (arrowMode === 'to-bus' || arrowMode === 'both') {
        const id = ensureArrowMarker(defs, color, opts.arrowSize, 'start', busArrowStyle);
        bAttrs['marker-start'] = `url(#${id})`;
      }

      const bPath = el('path', bAttrs);
      group.appendChild(bPath);
      group.appendChild(el('circle', {
        cx: fmt(pBus.x),
        cy: fmt(pBus.y),
        r: Math.max(2.5, opts.trunkWidth * 1.1),
        fill: color,
        class: 'vc-bus-tap',
      }));

      let bLabel = null;
      if (s.label) {
        bLabel = placePillLabel(group, bPath, s.label, Object.assign({}, opts, s, { color, avoidObstacles: true }), obstacles, placedPills);
      }
      branches.push({ path: bPath, label: bLabel });
    }

    let busLabelEl = null;
    if (opts.busLabel) {
      busLabelEl = placePillLabel(
        group,
        trunkEl,
        opts.busLabel,
        Object.assign({}, opts, { labelPos: opts.busLabelPos, avoidObstacles: false }),
        obstacles,
        placedPills
      );
    }

    return { svg, group, trunk: trunkEl, branches, busLabel: busLabelEl };
  }

  function clear(canvasRef, svgRef) {
    const canvas = resolveCanvas(canvasRef);
    const svgs = svgRef
      ? [resolveElement(svgRef, canvas)].filter(Boolean)
      : Array.from(canvas.querySelectorAll('svg.vc-connector-layer'));
    for (const svg of svgs) {
      svg.querySelectorAll('.vc-links-group, .vc-funnel-group, .vc-bus-group').forEach((n) => n.remove());
    }
  }

  const VisualConnectors = {
    version: '3.0.0',
    drawLinks,
    drawFunnel,
    drawBus,
    clear,
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = VisualConnectors;
  }
  global.VisualConnectors = VisualConnectors;
})(typeof window !== 'undefined' ? window : globalThis);
