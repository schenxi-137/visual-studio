/**
 * Visual Studio v3.3 - GB/T 4457 & ISO 128 CAD Engineering Drafting SVG Library.
 * Zero external dependencies. Provides standard engineering hatch <pattern> fills,
 * mechanical dimension lines with extension gaps/overshoot & tolerances, centerlines,
 * A-A section cutting planes, bent ISO leaders, scale bars, and north arrows.
 *
 * Exposes window.VisualCAD = {
 *   version, ensureDefs, drawDimension, drawCenterline,
 *   drawSectionLine, drawLeader, drawScaleBar, drawNorthArrow
 * }.
 */
(function (global) {
  'use strict';

  const SVG_NS = 'http://www.w3.org/2000/svg';
  const FONT_MONO = '"Times New Roman", "SimSun", "Songti SC", "Microsoft YaHei", serif';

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

  function resolveSvg(svgRef) {
    if (!svgRef) return null;
    if (svgRef instanceof Element) return svgRef;
    return document.querySelector(svgRef);
  }

  /**
   * Inject standard CAD hatch patterns and 3:1 filled mechanical arrows into <defs>.
   */
  function ensureDefs(svgRef, opts) {
    const svg = resolveSvg(svgRef);
    if (!svg) return null;
    const o = Object.assign({ ink: '#111827', dimColor: '#1E3A5F', hatchColor: '#374151' }, opts || {});

    let defs = svg.querySelector(':scope > defs');
    if (!defs) {
      defs = svgEl('defs');
      svg.insertBefore(defs, svg.firstChild);
    }

    function addIfMissing(id, factory) {
      if (!defs.querySelector(`[id="${id}"]`)) {
        defs.appendChild(factory(id));
      }
    }

    // Narrow 3:1 ISO/GB mechanical dimension arrowheads
    addIfMissing('cad-arrow-end', (id) => {
      const m = svgEl('marker', {
        id, viewBox: '0 0 12 6', refX: '11.2', refY: '3',
        markerWidth: '9', markerHeight: '5', orient: 'auto', markerUnits: 'userSpaceOnUse',
      });
      m.appendChild(svgEl('path', { d: 'M 0.5 0.6 L 11.5 3 L 0.5 5.4 L 2.2 3 z', fill: o.dimColor }));
      return m;
    });

    addIfMissing('cad-arrow-start', (id) => {
      const m = svgEl('marker', {
        id, viewBox: '0 0 12 6', refX: '0.8', refY: '3',
        markerWidth: '9', markerHeight: '5', orient: 'auto', markerUnits: 'userSpaceOnUse',
      });
      m.appendChild(svgEl('path', { d: 'M 11.5 0.6 L 0.5 3 L 11.5 5.4 L 9.8 3 z', fill: o.dimColor }));
      return m;
    });

    addIfMissing('cad-section-arrow', (id) => {
      const m = svgEl('marker', {
        id, viewBox: '0 0 12 8', refX: '11', refY: '4',
        markerWidth: '9', markerHeight: '6', orient: 'auto', markerUnits: 'userSpaceOnUse',
      });
      m.appendChild(svgEl('path', { d: 'M 0.5 1 L 11.2 4 L 0.5 7 z', fill: o.ink }));
      return m;
    });

    addIfMissing('cad-dot', (id) => {
      const m = svgEl('marker', {
        id, viewBox: '0 0 6 6', refX: '3', refY: '3',
        markerWidth: '4.5', markerHeight: '4.5', markerUnits: 'userSpaceOnUse',
      });
      m.appendChild(svgEl('circle', { cx: '3', cy: '3', r: '2.1', fill: o.ink }));
      return m;
    });

    // Pattern 1: 45° Metal Section Hatch (primary housing)
    addIfMissing('cad-hatch-metal-45', (id) => {
      const p = svgEl('pattern', {
        id, width: '7', height: '7', patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)',
      });
      p.appendChild(svgEl('rect', { width: '7', height: '7', fill: '#F8FAFC' }));
      p.appendChild(svgEl('line', { x1: '0', y1: '0', x2: '0', y2: '7', stroke: o.hatchColor, 'stroke-width': '0.8' }));
      return p;
    });

    // Pattern 2: -45° Mating Metal Part Hatch (adjacent assembly component)
    addIfMissing('cad-hatch-metal-135', (id) => {
      const p = svgEl('pattern', {
        id, width: '6', height: '6', patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(-45)',
      });
      p.appendChild(svgEl('rect', { width: '6', height: '6', fill: '#F1F5F9' }));
      p.appendChild(svgEl('line', { x1: '0', y1: '0', x2: '0', y2: '6', stroke: o.hatchColor, 'stroke-width': '0.75' }));
      return p;
    });

    // Pattern 3: Cross-Hatch (Thermal Insulation / VIP / Composite)
    addIfMissing('cad-hatch-cross', (id) => {
      const p = svgEl('pattern', {
        id, width: '8', height: '8', patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)',
      });
      p.appendChild(svgEl('rect', { width: '8', height: '8', fill: '#FFFFFF' }));
      p.appendChild(svgEl('line', { x1: '0', y1: '0', x2: '0', y2: '8', stroke: '#64748B', 'stroke-width': '0.7' }));
      p.appendChild(svgEl('line', { x1: '0', y1: '0', x2: '8', y2: '0', stroke: '#64748B', 'stroke-width': '0.7' }));
      return p;
    });

    // Pattern 4: Double-line Polymer / Elastomer / Gasket
    addIfMissing('cad-hatch-polymer', (id) => {
      const p = svgEl('pattern', {
        id, width: '10', height: '10', patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)',
      });
      p.appendChild(svgEl('rect', { width: '10', height: '10', fill: '#F8FAFC' }));
      p.appendChild(svgEl('line', { x1: '1.5', y1: '0', x2: '1.5', y2: '10', stroke: '#475569', 'stroke-width': '0.7' }));
      p.appendChild(svgEl('line', { x1: '4.2', y1: '0', x2: '4.2', y2: '10', stroke: '#475569', 'stroke-width': '0.7' }));
      return p;
    });

    // Pattern 5: Concrete / Architectural Masonry
    addIfMissing('cad-hatch-concrete', (id) => {
      const p = svgEl('pattern', { id, width: '16', height: '16', patternUnits: 'userSpaceOnUse' });
      p.appendChild(svgEl('rect', { width: '16', height: '16', fill: '#F8FAFC' }));
      p.appendChild(svgEl('polygon', { points: '3,4 6,2 5,6', fill: 'none', stroke: '#64748B', 'stroke-width': '0.65' }));
      p.appendChild(svgEl('polygon', { points: '11,11 14,10 12,14', fill: 'none', stroke: '#64748B', 'stroke-width': '0.65' }));
      p.appendChild(svgEl('circle', { cx: '11', cy: '4', r: '0.6', fill: '#64748B' }));
      p.appendChild(svgEl('circle', { cx: '4', cy: '12', r: '0.6', fill: '#64748B' }));
      p.appendChild(svgEl('circle', { cx: '8', cy: '8', r: '0.55', fill: '#64748B' }));
      return p;
    });

    // Pattern 6: PCB FR-4 / Copper Substrate
    addIfMissing('cad-hatch-pcb', (id) => {
      const p = svgEl('pattern', { id, width: '6', height: '6', patternUnits: 'userSpaceOnUse' });
      p.appendChild(svgEl('rect', { width: '6', height: '6', fill: '#EFF6FF' }));
      p.appendChild(svgEl('path', { d: 'M 0 6 L 6 0', stroke: '#1E3A5F', 'stroke-width': '0.65', 'stroke-opacity': '0.55' }));
      return p;
    });

    return defs;
  }

  /**
   * Draw an ISO/GB mechanical dimension line with extension lines, gap, overshoot,
   * narrow filled arrows, and centered label/tolerance.
   * Positive offset shifts along left-hand normal of (x1,y1)->(x2,y2).
   */
  function drawDimension(svgRef, x1, y1, x2, y2, label, opts) {
    const svg = resolveSvg(svgRef);
    if (!svg) return null;
    ensureDefs(svg);
    const o = Object.assign(
      {
        offset: 26,
        side: 'auto', // 'above' | 'below' | 'left' | 'right' | 'auto'
        gap: 3,
        overshoot: 6,
        color: '#1E3A5F',
        strokeWidth: 0.9,
        fontSize: 10.5,
        textBg: '#FFFFFF',
        rotateVertical: false,
      },
      opts || {}
    );

    const dx = x2 - x1;
    const dy = y2 - y1;
    const len = Math.hypot(dx, dy) || 1;
    // Unit normal vector (perpendicular)
    let nx = -dy / len;
    let ny = dx / len;
    let sign = o.offset >= 0 ? 1 : -1;
    const absOff = Math.abs(o.offset);

    // Semantic side override avoids SVG Y-down sign confusion
    if (o.side === 'above') { nx = 0; ny = -1; sign = 1; }
    else if (o.side === 'below') { nx = 0; ny = 1; sign = 1; }
    else if (o.side === 'left') { nx = -1; ny = 0; sign = 1; }
    else if (o.side === 'right') { nx = 1; ny = 0; sign = 1; }

    const g = svgEl('g', { class: 'cad-dimension' });

    // Extension lines (from gap to offset + overshoot)
    const extStart = sign * o.gap;
    const extEnd = sign * (absOff + o.overshoot);
    const dimOff = sign * absOff;

    const ex1a = { x: x1 + nx * extStart, y: y1 + ny * extStart };
    const ex1b = { x: x1 + nx * extEnd, y: y1 + ny * extEnd };
    const ex2a = { x: x2 + nx * extStart, y: y2 + ny * extStart };
    const ex2b = { x: x2 + nx * extEnd, y: y2 + ny * extEnd };

    const d1 = { x: x1 + nx * dimOff, y: y1 + ny * dimOff };
    const d2 = { x: x2 + nx * dimOff, y: y2 + ny * dimOff };

    const extAttrs = { stroke: o.color, 'stroke-width': Math.max(0.65, o.strokeWidth * 0.8), 'stroke-opacity': '0.85' };
    g.appendChild(svgEl('line', Object.assign({ x1: fmt(ex1a.x), y1: fmt(ex1a.y), x2: fmt(ex1b.x), y2: fmt(ex1b.y) }, extAttrs)));
    g.appendChild(svgEl('line', Object.assign({ x1: fmt(ex2a.x), y1: fmt(ex2a.y), x2: fmt(ex2b.x), y2: fmt(ex2b.y) }, extAttrs)));

    // Dimension line with double narrow arrows
    g.appendChild(
      svgEl('line', {
        x1: fmt(d1.x),
        y1: fmt(d1.y),
        x2: fmt(d2.x),
        y2: fmt(d2.y),
        stroke: o.color,
        'stroke-width': o.strokeWidth,
        'marker-start': 'url(#cad-arrow-start)',
        'marker-end': 'url(#cad-arrow-end)',
      })
    );

    // Centered label with crisp white background mask
    const mx = (d1.x + d2.x) / 2;
    const my = (d1.y + d2.y) / 2;
    const estW = Math.max(24, String(label).length * o.fontSize * 0.56 + 8);
    const estH = o.fontSize + 4;

    const labelG = svgEl('g', { class: 'cad-dim-label' });
    if (o.rotateVertical && Math.abs(dy) > Math.abs(dx)) {
      labelG.setAttribute('transform', `rotate(-90 ${fmt(mx)} ${fmt(my)})`);
    }
    labelG.appendChild(
      svgEl('rect', {
        x: fmt(mx - estW / 2),
        y: fmt(my - estH / 2),
        width: fmt(estW),
        height: fmt(estH),
        fill: o.textBg,
        stroke: 'none',
      })
    );
    const txt = svgEl('text', {
      x: fmt(mx),
      y: fmt(my),
      'text-anchor': 'middle',
      'dominant-baseline': 'central',
      fill: o.color,
      'font-family': FONT_MONO,
      'font-size': o.fontSize,
      'font-weight': '600',
    });
    txt.textContent = String(label);
    labelG.appendChild(txt);
    g.appendChild(labelG);

    svg.appendChild(g);
    return g;
  }

  /**
   * Draw a standard GB/T mechanical centerline (long-dash dot long-dash: 16 3 2.5 3).
   */
  function drawCenterline(svgRef, x1, y1, x2, y2, opts) {
    const svg = resolveSvg(svgRef);
    if (!svg) return null;
    const o = Object.assign({ color: '#991B1B', strokeWidth: 0.75, overshoot: 8 }, opts || {});
    const dx = x2 - x1;
    const dy = y2 - y1;
    const len = Math.hypot(dx, dy) || 1;
    const ux = dx / len;
    const uy = dy / len;

    const lineEl = svgEl('line', {
      class: 'cad-centerline',
      x1: fmt(x1 - ux * o.overshoot),
      y1: fmt(y1 - uy * o.overshoot),
      x2: fmt(x2 + ux * o.overshoot),
      y2: fmt(y2 + uy * o.overshoot),
      stroke: o.color,
      'stroke-width': o.strokeWidth,
      'stroke-dasharray': '16 3 2.5 3',
      'stroke-opacity': '0.82',
    });
    svg.appendChild(lineEl);
    return lineEl;
  }

  /**
   * Draw a standard A-A section cutting-plane line with thick end markers & viewing arrows.
   */
  function drawSectionLine(svgRef, x1, y1, x2, y2, tag, opts) {
    const svg = resolveSvg(svgRef);
    if (!svg) return null;
    ensureDefs(svg);
    const o = Object.assign({ color: '#111827', arrowDir: 1, arrowLen: 18, fontSize: 12 }, opts || {});
    const dx = x2 - x1;
    const dy = y2 - y1;
    const len = Math.hypot(dx, dy) || 1;
    const ux = dx / len;
    const uy = dy / len;
    const nx = (-dy / len) * o.arrowDir;
    const ny = (dx / len) * o.arrowDir;

    const g = svgEl('g', { class: 'cad-section-line' });
    // Center thin dash-dot cutting plane
    g.appendChild(
      svgEl('line', {
        x1: fmt(x1), y1: fmt(y1), x2: fmt(x2), y2: fmt(y2),
        stroke: o.color, 'stroke-width': '0.9', 'stroke-dasharray': '12 3 2 3',
      })
    );
    // Thickened end strokes
    const endSeg = 14;
    g.appendChild(svgEl('line', { x1: fmt(x1), y1: fmt(y1), x2: fmt(x1 + ux * endSeg), y2: fmt(y1 + uy * endSeg), stroke: o.color, 'stroke-width': '2.4' }));
    g.appendChild(svgEl('line', { x1: fmt(x2 - ux * endSeg), y1: fmt(y2 - uy * endSeg), x2: fmt(x2), y2: fmt(y2), stroke: o.color, 'stroke-width': '2.4' }));

    // Viewing direction arrows + section letter tags
    for (const pt of [{ x: x1, y: y1 }, { x: x2, y: y2 }]) {
      const tipX = pt.x + nx * o.arrowLen;
      const tipY = pt.y + ny * o.arrowLen;
      g.appendChild(
        svgEl('line', {
          x1: fmt(pt.x), y1: fmt(pt.y), x2: fmt(tipX), y2: fmt(tipY),
          stroke: o.color, 'stroke-width': '1.2', 'marker-end': 'url(#cad-section-arrow)',
        })
      );
      const lbl = svgEl('text', {
        x: fmt(tipX + nx * 10),
        y: fmt(tipY + ny * 10),
        'text-anchor': 'middle',
        'dominant-baseline': 'central',
        fill: o.color,
        'font-family': FONT_MONO,
        'font-size': o.fontSize,
        'font-weight': '700',
      });
      lbl.textContent = String(tag || 'A');
      g.appendChild(lbl);
    }

    svg.appendChild(g);
    return g;
  }

  /**
   * Draw an ISO 128 bent engineering leader callout (anchor dot -> elbow -> horizontal shelf + text).
   */
  function drawLeader(svgRef, ax, ay, bx, by, label, sublabel, opts) {
    const svg = resolveSvg(svgRef);
    if (!svg) return null;
    ensureDefs(svg);
    const o = Object.assign({ color: '#111827', shelf: 76, align: 'auto', fontSize: 10.5 }, opts || {});
    const goRight = o.align === 'right' || (o.align === 'auto' && bx >= ax);
    const sx = goRight ? bx + o.shelf : bx - o.shelf;

    const g = svgEl('g', { class: 'cad-leader' });
    g.appendChild(
      svgEl('polyline', {
        points: `${fmt(ax)},${fmt(ay)} ${fmt(bx)},${fmt(by)} ${fmt(sx)},${fmt(by)}`,
        fill: 'none',
        stroke: o.color,
        'stroke-width': '0.9',
        'marker-start': 'url(#cad-dot)',
      })
    );

    const tx = goRight ? bx + 4 : bx - 4;
    const anchor = goRight ? 'start' : 'end';
    const t1 = svgEl('text', {
      x: fmt(tx),
      y: fmt(by - 4),
      'text-anchor': anchor,
      fill: o.color,
      'font-family': FONT_MONO,
      'font-size': o.fontSize,
      'font-weight': '700',
    });
    t1.textContent = String(label);
    g.appendChild(t1);

    if (sublabel) {
      const t2 = svgEl('text', {
        x: fmt(tx),
        y: fmt(by + 11),
        'text-anchor': anchor,
        fill: '#4B5563',
        'font-family': FONT_MONO,
        'font-size': Math.max(10, o.fontSize - 0.5),
      });
      t2.textContent = String(sublabel);
      g.appendChild(t2);
    }

    svg.appendChild(g);
    return g;
  }

  /**
   * Draw an alternating black/white CAD scale bar.
   */
  function drawScaleBar(svgRef, x, y, widthPx, totalLabel, divisions, opts) {
    const svg = resolveSvg(svgRef);
    if (!svg) return null;
    const o = Object.assign({ height: 6, color: '#111827', midLabel: '', fontSize: 10 }, opts || {});
    const divs = Math.max(2, divisions || 4);
    const segW = widthPx / divs;
    const g = svgEl('g', { class: 'cad-scale-bar' });

    for (let i = 0; i < divs; i++) {
      g.appendChild(
        svgEl('rect', {
          x: fmt(x + i * segW),
          y: fmt(y),
          width: fmt(segW),
          height: fmt(o.height),
          fill: i % 2 === 0 ? o.color : '#FFFFFF',
          stroke: o.color,
          'stroke-width': '0.8',
        })
      );
    }

    const labels = [
      { lx: x, text: '0', anchor: 'start' },
      ...(o.midLabel ? [{ lx: x + widthPx / 2, text: o.midLabel, anchor: 'middle' }] : []),
      { lx: x + widthPx, text: String(totalLabel), anchor: 'end' },
    ];
    for (const lb of labels) {
      const t = svgEl('text', {
        x: fmt(lb.lx),
        y: fmt(y - 4),
        'text-anchor': lb.anchor,
        fill: o.color,
        'font-family': FONT_MONO,
        'font-size': o.fontSize,
      });
      t.textContent = lb.text;
      g.appendChild(t);
    }

    svg.appendChild(g);
    return g;
  }

  /**
   * Draw a crisp monochrome architectural/engineering North Arrow.
   */
  function drawNorthArrow(svgRef, cx, cy, size, opts) {
    const svg = resolveSvg(svgRef);
    if (!svg) return null;
    const o = Object.assign({ color: '#111827' }, opts || {});
    const s = size || 22;
    const g = svgEl('g', { class: 'cad-north-arrow' });
    g.appendChild(svgEl('circle', { cx: fmt(cx), cy: fmt(cy), r: fmt(s * 0.56), fill: '#FFFFFF', stroke: o.color, 'stroke-width': '0.9' }));
    // Left half filled, right half hollow
    g.appendChild(svgEl('polygon', {
      points: `${fmt(cx)},${fmt(cy - s * 0.52)} ${fmt(cx - s * 0.24)},${fmt(cy + s * 0.36)} ${fmt(cx)},${fmt(cy + s * 0.14)}`,
      fill: o.color, stroke: o.color, 'stroke-width': '0.8',
    }));
    g.appendChild(svgEl('polygon', {
      points: `${fmt(cx)},${fmt(cy - s * 0.52)} ${fmt(cx + s * 0.24)},${fmt(cy + s * 0.36)} ${fmt(cx)},${fmt(cy + s * 0.14)}`,
      fill: '#FFFFFF', stroke: o.color, 'stroke-width': '0.8',
    }));
    const nTxt = svgEl('text', {
      x: fmt(cx),
      y: fmt(cy - s * 0.68),
      'text-anchor': 'middle',
      fill: o.color,
      'font-family': FONT_MONO,
      'font-size': '10.5',
      'font-weight': '700',
    });
    nTxt.textContent = 'N';
    g.appendChild(nTxt);
    svg.appendChild(g);
    return g;
  }

  /**
   * Draw standard ISO / GB/T Orthographic Projection Symbol (first-angle or third-angle).
   */
  function drawProjectionSymbol(svgRef, cx, cy, size, opts) {
    const svg = resolveSvg(svgRef);
    if (!svg) return null;
    const o = Object.assign({ color: '#111827', angle: 'first' }, opts || {});
    const s = size || 26;
    const rBig = s * 0.36;
    const rSmall = s * 0.18;
    const g = svgEl('g', { class: 'cad-projection-symbol' });

    // Truncated cone on left (first-angle) or right (third-angle)
    const coneX = o.angle === 'first' ? cx - s * 0.65 : cx + s * 0.25;
    const circX = o.angle === 'first' ? cx + s * 0.42 : cx - s * 0.42;
    const coneW = s * 0.56;

    // Horizontal & vertical centerlines
    g.appendChild(svgEl('line', {
      x1: fmt(Math.min(coneX, circX - rBig) - 6), y1: fmt(cy),
      x2: fmt(Math.max(coneX + coneW, circX + rBig) + 6), y2: fmt(cy),
      stroke: '#64748B', 'stroke-width': '0.65', 'stroke-dasharray': '7 2 1.5 2',
    }));
    g.appendChild(svgEl('line', {
      x1: fmt(circX), y1: fmt(cy - rBig - 5),
      x2: fmt(circX), y2: fmt(cy + rBig + 5),
      stroke: '#64748B', 'stroke-width': '0.65', 'stroke-dasharray': '7 2 1.5 2',
    }));

    // Cone trapezoid
    const pts = o.angle === 'first'
      ? `${fmt(coneX)},${fmt(cy - rBig)} ${fmt(coneX + coneW)},${fmt(cy - rSmall)} ${fmt(coneX + coneW)},${fmt(cy + rSmall)} ${fmt(coneX)},${fmt(cy + rBig)}`
      : `${fmt(coneX)},${fmt(cy - rSmall)} ${fmt(coneX + coneW)},${fmt(cy - rBig)} ${fmt(coneX + coneW)},${fmt(cy + rBig)} ${fmt(coneX)},${fmt(cy + rSmall)}`;
    g.appendChild(svgEl('polygon', { points: pts, fill: '#FFFFFF', stroke: o.color, 'stroke-width': '1.0' }));

    // Concentric end-view circles
    g.appendChild(svgEl('circle', { cx: fmt(circX), cy: fmt(cy), r: fmt(rBig), fill: '#FFFFFF', stroke: o.color, 'stroke-width': '1.0' }));
    g.appendChild(svgEl('circle', { cx: fmt(circX), cy: fmt(cy), r: fmt(rSmall), fill: 'none', stroke: o.color, 'stroke-width': '0.9' }));

    const lbl = svgEl('text', {
      x: fmt(cx),
      y: fmt(cy + rBig + 14),
      'text-anchor': 'middle',
      fill: '#4B5563',
      'font-family': FONT_MONO,
      'font-size': '10',
    });
    lbl.textContent = o.angle === 'first' ? 'GB/T 第一角投影' : 'ISO Third-Angle';
    g.appendChild(lbl);

    svg.appendChild(g);
    return g;
  }

  const VisualCAD = {
    version: '3.3.0',
    ensureDefs,
    drawDimension,
    drawCenterline,
    drawSectionLine,
    drawLeader,
    drawScaleBar,
    drawNorthArrow,
    drawProjectionSymbol,
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = VisualCAD;
  }
  global.VisualCAD = VisualCAD;
})(typeof window !== 'undefined' ? window : globalThis);
