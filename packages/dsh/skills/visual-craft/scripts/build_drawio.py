#!/usr/bin/env python3
"""
Visual Studio v3.0 — JSON-to-Draw.io (mxGraph XML) Generator.

Converts a clean JSON architecture specification into a restrained-palette,
Microsoft YaHei `.drawio` editable diagram file with automatic layout fallback,
dashed lanes, rounded cards, and orthogonal rounded connectors.

Usage:
    python build_drawio.py --input spec.json --output arch.drawio
    python build_drawio.py --demo --output demo.drawio
    python build_drawio.py --demo --theme soft-bento --output demo_bento.drawio
"""

from __future__ import annotations

import argparse
import html
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


THEMES: Dict[str, Dict[str, str]] = {
    "academic-blueprint": {
        "bg": "#FFFFFF",
        "surface": "#F8FAFC",
        "surface_muted": "#F1F5F9",
        "card": "#FFFFFF",
        "card_border": "#CBD5E1",
        "text": "#0F172A",
        "muted": "#64748B",
        "primary": "#0F4C81",
        "primary_soft": "#EFF6FF",
        "primary_border": "#93C5FD",
        "accent": "#DC2626",
        "accent_soft": "#FEF2F2",
        "accent_border": "#FCA5A5",
        "line": "#64748B",
    },
    "editorial-swiss": {
        "bg": "#F7F8FA",
        "surface": "#FFFFFF",
        "surface_muted": "#F1F5F9",
        "card": "#FFFFFF",
        "card_border": "#D8DEE9",
        "text": "#111827",
        "muted": "#6B7280",
        "primary": "#1D4ED8",
        "primary_soft": "#EFF6FF",
        "primary_border": "#BFDBFE",
        "accent": "#E11D48",
        "accent_soft": "#FFF1F2",
        "accent_border": "#FDA4AF",
        "line": "#6B7280",
    },
    "soft-bento": {
        "bg": "#F5F7FB",
        "surface": "#FFFFFF",
        "surface_muted": "#EEF2F6",
        "card": "#FFFFFF",
        "card_border": "#CBD5E1",
        "text": "#0F172A",
        "muted": "#64748B",
        "primary": "#3730A3",
        "primary_soft": "#EEF2FF",
        "primary_border": "#C7D2FE",
        "accent": "#D97706",
        "accent_soft": "#FFFBEB",
        "accent_border": "#FCD34D",
        "line": "#64748B",
    },
    "warm-paper": {
        "bg": "#FAF7F2",
        "surface": "#FFFDF9",
        "surface_muted": "#F3EDE2",
        "card": "#FFFFFF",
        "card_border": "#DFD6C7",
        "text": "#1F2421",
        "muted": "#78716C",
        "primary": "#2F6F5E",
        "primary_soft": "#EFF7F4",
        "primary_border": "#A7D7C5",
        "accent": "#C2410C",
        "accent_soft": "#FFF7ED",
        "accent_border": "#FDBA74",
        "line": "#78716C",
    },
    "tech-slate-dark": {
        "bg": "#0B1120",
        "surface": "#111827",
        "surface_muted": "#1E293B",
        "card": "#141E30",
        "card_border": "#334155",
        "text": "#F1F5F9",
        "muted": "#94A3B8",
        "primary": "#38BDF8",
        "primary_soft": "#0F2942",
        "primary_border": "#38BDF8",
        "accent": "#FBBF24",
        "accent_soft": "#2B2110",
        "accent_border": "#FBBF24",
        "line": "#94A3B8",
    },
    "latex-tikz-minimal": {
        "bg": "#FFFFFF",
        "surface": "#FFFFFF",
        "surface_muted": "#F8FAFC",
        "card": "#FFFFFF",
        "card_border": "#1F2937",
        "text": "#111111",
        "muted": "#4B5563",
        "primary": "#111827",
        "primary_soft": "#F1F5F9",
        "primary_border": "#111827",
        "accent": "#1E3A5F",
        "accent_soft": "#F8FAFC",
        "accent_border": "#1E3A5F",
        "line": "#111111",
        "sharp": "1",
        "font": "Times New Roman",
    },
    "hand-drawn-sketch": {
        "bg": "#FFFDF7",
        "surface": "#F7F3E8",
        "surface_muted": "#F3EDE2",
        "card": "#FFFFFF",
        "card_border": "#292524",
        "text": "#1C1917",
        "muted": "#57534E",
        "primary": "#1E40AF",
        "primary_soft": "#EFF6FF",
        "primary_border": "#1E40AF",
        "accent": "#C2410C",
        "accent_soft": "#FFF7ED",
        "accent_border": "#C2410C",
        "line": "#292524",
        "sketch": "1",
        "font": "Comic Sans MS",
    },
}

FONT_FAMILY = "Microsoft YaHei"


def _escape_html_label(text: str) -> str:
    """Escape raw text for use inside an mxCell HTML label."""
    return html.escape(str(text), quote=True).replace("\n", "<br>")


def _format_node_value(node: Dict[str, Any], palette: Dict[str, str]) -> str:
    """Build crisp multi-line HTML value string for a Draw.io node card."""
    title = _escape_html_label(node.get("label", node.get("id", "")))
    subtitle = node.get("subtitle", "")
    badge = node.get("badge", "")
    role = node.get("role", "default")

    title_color = palette["primary"] if role == "primary" else (
        palette["accent"] if role == "accent" else palette["text"]
    )
    parts = [f"<b style='color:{title_color};font-size:12.5px'>{title}</b>"]
    if badge:
        badge_esc = _escape_html_label(badge)
        parts.append(f" <span style='color:{title_color};font-size:10px'>[{badge_esc}]</span>")
    if subtitle:
        sub_esc = _escape_html_label(subtitle)
        parts.append(f"<br><font color='{palette['muted']}' style='font-size:10.5px'>{sub_esc}</font>")
    return "".join(parts)


def _node_style(role: str, palette: Dict[str, str]) -> str:
    """Return Draw.io mxCell style string following the restrained 75/18/7 palette."""
    if role == "primary":
        fill = palette["primary_soft"]
        stroke = palette["primary"]
        stroke_w = "1.8"
    elif role == "accent":
        fill = palette["accent_soft"]
        stroke = palette["accent"]
        stroke_w = "1.8"
    elif role == "muted":
        fill = palette["surface_muted"]
        stroke = palette["card_border"]
        stroke_w = "1.2"
    else:
        fill = palette["card"]
        stroke = palette["card_border"]
        stroke_w = "1.3"

    is_sharp = palette.get("sharp") == "1"
    is_sketch = palette.get("sketch") == "1"
    font = palette.get("font", FONT_FAMILY)
    round_str = "rounded=0;shadow=0;" if is_sharp else "rounded=1;arcSize=12;"
    sketch_str = "sketch=1;curveFitting=1;jiggle=2;fillStyle=hachure;hachureGap=6;" if is_sketch else ""
    if is_sharp and role in ("primary", "accent"):
        stroke_w = "1.5"
    elif is_sharp:
        stroke_w = "1.0"

    return (
        f"{round_str}{sketch_str}whiteSpace=wrap;html=1;"
        f"fillColor={fill};strokeColor={stroke};strokeWidth={stroke_w};"
        f"fontFamily={font};fontSize=12;fontColor={palette['text']};"
        f"spacingLeft=8;spacingRight=8;spacingTop=6;spacingBottom=6;"
    )


def _lane_style(role: str, palette: Dict[str, str]) -> str:
    """Return Draw.io dashed container lane style."""
    if role == "primary":
        fill = palette["primary_soft"]
        stroke = palette["primary_border"]
        font_color = palette["primary"]
    elif role == "accent":
        fill = palette["accent_soft"]
        stroke = palette["accent_border"]
        font_color = palette["accent"]
    else:
        fill = palette["surface"]
        stroke = palette["card_border"]
        font_color = palette["text"]

    is_sharp = palette.get("sharp") == "1"
    is_sketch = palette.get("sketch") == "1"
    font = palette.get("font", FONT_FAMILY)
    round_str = "rounded=0;shadow=0;" if is_sharp else "rounded=1;arcSize=6;"
    sketch_str = "sketch=1;curveFitting=1;jiggle=2;" if is_sketch else ""

    return (
        f"{round_str}{sketch_str}whiteSpace=wrap;html=1;container=1;collapsible=0;"
        f"verticalAlign=top;align=left;spacingLeft=12;spacingTop=8;"
        f"fillColor={fill};strokeColor={stroke};strokeWidth={'1.0' if is_sharp else '1.2'};"
        f"dashed=1;dashPattern=6 4;"
        f"fontFamily={font};fontSize=13;fontStyle=1;fontColor={font_color};"
    )


def _edge_style(edge: Dict[str, Any], palette: Dict[str, str]) -> str:
    """Return orthogonal connector style (rounded or crisp TikZ sharp)."""
    role = edge.get("role", "default")
    color = (
        palette["primary"] if role == "primary"
        else palette["accent"] if role == "accent"
        else palette["line"]
    )
    is_sharp = palette.get("sharp") == "1"
    is_sketch = palette.get("sketch") == "1"
    font = palette.get("font", FONT_FAMILY)
    default_w = 1.1 if is_sharp else (1.8 if role in ("primary", "accent") else 1.4)
    stroke_w = edge.get("width", default_w)
    dashed = "dashed=1;dashPattern=6 4;" if edge.get("dashed") else ""
    arr_kind = "classicThin" if is_sharp else "classic"
    start_arrow = f"startArrow={arr_kind};startFill=1;" if edge.get("bidirectional") else "startArrow=none;"
    sketch_str = "sketch=1;curveFitting=1;jiggle=2;" if is_sketch else ""

    return (
        f"edgeStyle=orthogonalEdgeStyle;rounded={'0' if is_sharp else '1'};orthogonalLoop=1;jettySize=auto;html=1;{sketch_str}"
        f"strokeColor={color};strokeWidth={stroke_w};{dashed}"
        f"{start_arrow}endArrow={arr_kind};endFill=1;"
        f"fontFamily={font};fontSize=10.5;fontColor={color};"
        f"labelBackgroundColor={palette['bg']};"
    )


def _compute_auto_layout(
    lanes: List[Dict[str, Any]],
    nodes: List[Dict[str, Any]],
    direction: str = "horizontal",
    has_title: bool = True,
) -> Tuple[Dict[str, Dict[str, float]], Dict[str, Dict[str, float]], float, float]:
    """
    Resolve coordinates for lanes and nodes.
    Preserves any user-provided x/y/w/h while automatically laying out omitted positions.
    """
    margin_x = 40.0
    top_y = 86.0 if has_title else 36.0
    lane_gap = 36.0
    node_pad_x = 20.0
    node_top = 46.0
    node_gap = 18.0
    default_node_w = 210.0
    default_node_h = 66.0

    # Group nodes by lane id
    lane_ids = {ln["id"] for ln in lanes}
    nodes_by_lane: Dict[str, List[Dict[str, Any]]] = {ln["id"]: [] for ln in lanes}
    orphan_nodes: List[Dict[str, Any]] = []
    for nd in nodes:
        lid = nd.get("lane")
        if lid and lid in lane_ids:
            nodes_by_lane[lid].append(nd)
        else:
            orphan_nodes.append(nd)

    lane_geo: Dict[str, Dict[str, float]] = {}
    node_geo: Dict[str, Dict[str, float]] = {}

    cursor_x = margin_x
    cursor_y = top_y

    for ln in lanes:
        lid = ln["id"]
        members = nodes_by_lane[lid]
        is_horiz_stack = (direction == "vertical")

        # First compute relative node geometry inside the lane
        rel_x = node_pad_x
        rel_y = node_top
        max_rel_right = node_pad_x + default_node_w
        max_rel_bottom = node_top + default_node_h

        for nd in members:
            nw = float(nd.get("w", default_node_w))
            nh = float(nd.get("h", default_node_h))
            nx = float(nd["x"]) if "x" in nd and nd["x"] is not None else rel_x
            ny = float(nd["y"]) if "y" in nd and nd["y"] is not None else rel_y
            node_geo[nd["id"]] = {"x": nx, "y": ny, "w": nw, "h": nh}

            max_rel_right = max(max_rel_right, nx + nw)
            max_rel_bottom = max(max_rel_bottom, ny + nh)
            if is_horiz_stack:
                rel_x = nx + nw + node_gap
            else:
                rel_y = ny + nh + node_gap

        auto_w = max_rel_right + node_pad_x
        auto_h = max_rel_bottom + 22.0
        lw = float(ln.get("w", auto_w))
        lh = float(ln.get("h", auto_h))
        lx = float(ln["x"]) if "x" in ln and ln["x"] is not None else cursor_x
        ly = float(ln["y"]) if "y" in ln and ln["y"] is not None else cursor_y
        lane_geo[lid] = {"x": lx, "y": ly, "w": lw, "h": lh}

        if direction == "vertical":
            cursor_y = ly + lh + lane_gap
        else:
            cursor_x = lx + lw + lane_gap

    # Equalize lane heights in horizontal layout if heights were auto-computed
    if lanes and direction == "horizontal":
        auto_height_lanes = [ln["id"] for ln in lanes if "h" not in ln or ln["h"] is None]
        if auto_height_lanes:
            max_h = max(lane_geo[lid]["h"] for lid in lane_geo)
            for lid in auto_height_lanes:
                lane_geo[lid]["h"] = max_h

    # Layout orphan nodes (if any) in a row below lanes or starting from top_y
    orphan_start_y = (
        max((g["y"] + g["h"] for g in lane_geo.values()), default=top_y - lane_gap) + lane_gap
        if lane_geo
        else top_y
    )
    ox = margin_x
    oy = orphan_start_y
    for idx, nd in enumerate(orphan_nodes):
        nw = float(nd.get("w", default_node_w))
        nh = float(nd.get("h", default_node_h))
        nx = float(nd["x"]) if "x" in nd and nd["x"] is not None else ox
        ny = float(nd["y"]) if "y" in nd and nd["y"] is not None else oy
        node_geo[nd["id"]] = {"x": nx, "y": ny, "w": nw, "h": nh}
        ox = nx + nw + 32.0
        if (idx + 1) % 4 == 0:
            ox = margin_x
            oy += nh + 28.0

    # Compute total canvas bounds
    max_x = 0.0
    max_y = 0.0
    for g in lane_geo.values():
        max_x = max(max_x, g["x"] + g["w"])
        max_y = max(max_y, g["y"] + g["h"])
    for nd in orphan_nodes:
        g = node_geo[nd["id"]]
        max_x = max(max_x, g["x"] + g["w"])
        max_y = max(max_y, g["y"] + g["h"])

    page_w = max(840.0, max_x + margin_x)
    page_h = max(520.0, max_y + 44.0)
    return lane_geo, node_geo, page_w, page_h


def build_drawio_xml(spec: Dict[str, Any], theme_override: Optional[str] = None) -> str:
    """Convert a JSON specification dictionary into a valid `.drawio` mxGraph XML string."""
    theme_name = theme_override or spec.get("theme", "academic-blueprint")
    if theme_name not in THEMES:
        raise ValueError(f"Unknown theme '{theme_name}'. Choose from: {', '.join(THEMES)}")
    palette = THEMES[theme_name]

    title = spec.get("title", "系统架构图")
    subtitle = spec.get("subtitle", "")
    direction = spec.get("direction", "horizontal")
    lanes = spec.get("lanes", [])
    nodes = spec.get("nodes", [])
    edges = spec.get("edges", [])

    lane_geo, node_geo, auto_w, auto_h = _compute_auto_layout(
        lanes=lanes,
        nodes=nodes,
        direction=direction,
        has_title=bool(title),
    )
    page_w = int(round(max(float(spec.get("page_width", 0) or 0), auto_w)))
    page_h = int(round(max(float(spec.get("page_height", 0) or 0), auto_h)))

    mxfile = ET.Element("mxfile", {
        "host": "app.diagrams.net",
        "agent": "Visual Studio v3",
        "version": "24.7.0",
    })
    diagram = ET.SubElement(mxfile, "diagram", {
        "id": spec.get("diagram_id", "diagram-1"),
        "name": str(title)[:40],
    })
    model = ET.SubElement(diagram, "mxGraphModel", {
        "dx": str(page_w),
        "dy": str(page_h),
        "grid": "1",
        "gridSize": "10",
        "guides": "1",
        "tooltips": "1",
        "connect": "1",
        "arrows": "1",
        "fold": "1",
        "page": "1",
        "pageScale": "1",
        "pageWidth": str(page_w),
        "pageHeight": str(page_h),
        "background": palette["bg"],
    })
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", {"id": "0"})
    ET.SubElement(root, "mxCell", {"id": "1", "parent": "0"})

    # Diagram header block
    if title:
        header_html = f"<b style='font-size:18px;color:{palette['text']}'>{_escape_html_label(title)}</b>"
        if subtitle:
            header_html += (
                f"<br><font color='{palette['muted']}' style='font-size:11.5px'>"
                f"{_escape_html_label(subtitle)}</font>"
            )
        title_cell = ET.SubElement(root, "mxCell", {
            "id": "diagram_title",
            "value": header_html,
            "style": (
                f"text;html=1;align=left;verticalAlign=top;resizable=1;points=[];"
                f"autosize=0;strokeColor=none;fillColor=none;fontFamily={FONT_FAMILY};"
            ),
            "vertex": "1",
            "parent": "1",
        })
        ET.SubElement(title_cell, "mxGeometry", {
            "x": "40",
            "y": "22",
            "width": str(page_w - 80),
            "height": "48",
            "as": "geometry",
        })

    # Container lanes
    lane_ids = set()
    for ln in lanes:
        lid = str(ln["id"])
        lane_ids.add(lid)
        g = lane_geo[lid]
        lane_cell = ET.SubElement(root, "mxCell", {
            "id": lid,
            "value": _escape_html_label(ln.get("title", lid)),
            "style": _lane_style(ln.get("role", "neutral"), palette),
            "vertex": "1",
            "parent": "1",
        })
        ET.SubElement(lane_cell, "mxGeometry", {
            "x": str(int(round(g["x"]))),
            "y": str(int(round(g["y"]))),
            "width": str(int(round(g["w"]))),
            "height": str(int(round(g["h"]))),
            "as": "geometry",
        })

    # Node cards
    node_ids = set()
    for nd in nodes:
        nid = str(nd["id"])
        node_ids.add(nid)
        g = node_geo[nid]
        parent_id = str(nd["lane"]) if nd.get("lane") in lane_ids else "1"
        node_cell = ET.SubElement(root, "mxCell", {
            "id": nid,
            "value": _format_node_value(nd, palette),
            "style": _node_style(nd.get("role", "default"), palette),
            "vertex": "1",
            "parent": parent_id,
        })
        ET.SubElement(node_cell, "mxGeometry", {
            "x": str(int(round(g["x"]))),
            "y": str(int(round(g["y"]))),
            "width": str(int(round(g["w"]))),
            "height": str(int(round(g["h"]))),
            "as": "geometry",
        })

    # Connectors / edges
    for idx, edge in enumerate(edges, start=1):
        src = str(edge.get("from", ""))
        dst = str(edge.get("to", ""))
        if src not in node_ids and src not in lane_ids:
            continue
        if dst not in node_ids and dst not in lane_ids:
            continue
        eid = str(edge.get("id", f"edge_{idx}"))
        label_val = _escape_html_label(edge["label"]) if edge.get("label") else ""
        edge_cell = ET.SubElement(root, "mxCell", {
            "id": eid,
            "value": label_val,
            "style": _edge_style(edge, palette),
            "edge": "1",
            "parent": "1",
            "source": src,
            "target": dst,
        })
        ET.SubElement(edge_cell, "mxGeometry", {"relative": "1", "as": "geometry"})

    ET.indent(mxfile, space="  ")
    return ET.tostring(mxfile, encoding="unicode", xml_declaration=True)


def write_drawio(spec: Dict[str, Any], output_path: str | Path, theme_override: Optional[str] = None) -> Path:
    """Write a generated `.drawio` XML file to disk as UTF-8."""
    out = Path(output_path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    xml_text = build_drawio_xml(spec, theme_override=theme_override)
    out.write_text(xml_text, encoding="utf-8")
    return out


def get_demo_spec() -> Dict[str, Any]:
    """Return a clean, realistic demo specification exercising lanes, roles, and edges."""
    return {
        "title": "医药冷链端边云智能温控系统架构",
        "subtitle": "克制单主色工程蓝图 · 支持在 Diagrams.net / Draw.io 中直接二次编辑",
        "theme": "academic-blueprint",
        "direction": "horizontal",
        "lanes": [
            {"id": "lane_sense", "title": "01 · 感知采集层", "role": "neutral"},
            {"id": "lane_edge", "title": "02 · 边缘自治网关", "role": "primary"},
            {"id": "lane_cloud", "title": "03 · 云端调控中心", "role": "neutral"},
            {"id": "lane_app", "title": "04 · 监管与追溯应用", "role": "neutral"},
        ],
        "nodes": [
            {
                "id": "n_temp",
                "lane": "lane_sense",
                "label": "多点温湿度传感阵",
                "subtitle": "PT100 / ±0.1°C · 1 Hz 采样",
                "role": "default",
            },
            {
                "id": "n_door",
                "lane": "lane_sense",
                "label": "门磁与震动监测模块",
                "subtitle": "开关门事件中断触发",
                "role": "default",
            },
            {
                "id": "n_gps",
                "lane": "lane_sense",
                "label": "北斗/GPS 定位终端",
                "subtitle": "在途轨迹与电子围栏",
                "role": "muted",
            },
            {
                "id": "n_kalman",
                "lane": "lane_edge",
                "label": "多源卡尔曼滤波融合",
                "subtitle": "抗噪声估计 · 漂移补偿",
                "badge": "核心",
                "role": "primary",
            },
            {
                "id": "n_cache",
                "lane": "lane_edge",
                "label": "SQLite 断网缓存队列",
                "subtitle": "72h 本地持久化 + 断点续传",
                "role": "default",
            },
            {
                "id": "n_alarm",
                "lane": "lane_edge",
                "label": "本地越界告警与继电器",
                "subtitle": "2–8°C 阈值声光/压缩机联锁",
                "badge": "安全闭环",
                "role": "accent",
            },
            {
                "id": "n_mqtt",
                "lane": "lane_cloud",
                "label": "MQTT over TLS 1.3 接入",
                "subtitle": "国密双向认证 · 百万级连接",
                "role": "default",
            },
            {
                "id": "n_mpc",
                "lane": "lane_cloud",
                "label": "MPC 预测温控决策引擎",
                "subtitle": "结合天气/路况提前预冷",
                "badge": "优化",
                "role": "primary",
            },
            {
                "id": "n_tsdb",
                "lane": "lane_cloud",
                "label": "时序数据库与审计链",
                "subtitle": "TDengine · 不可篡改存证",
                "role": "default",
            },
            {
                "id": "n_dash",
                "lane": "lane_app",
                "label": "实时监控与调度大屏",
                "subtitle": "在途热力图 / 异常工单派发",
                "role": "default",
            },
            {
                "id": "n_gsp",
                "lane": "lane_app",
                "label": "GSP 合规追溯报告导出",
                "subtitle": "一键生成 PDF 签名台账",
                "role": "default",
            },
        ],
        "edges": [
            {"from": "n_temp", "to": "n_kalman", "label": "RS485 / 1Hz", "role": "primary"},
            {"from": "n_door", "to": "n_alarm", "label": "干接点中断", "role": "accent"},
            {"from": "n_gps", "to": "n_cache", "label": "NMEA 帧", "role": "default", "dashed": True},
            {"from": "n_kalman", "to": "n_cache", "label": "融合帧", "role": "primary"},
            {"from": "n_kalman", "to": "n_alarm", "label": "越界判定", "role": "accent"},
            {"from": "n_cache", "to": "n_mqtt", "label": "TLS 上报", "role": "primary", "bidirectional": True},
            {"from": "n_mqtt", "to": "n_mpc", "label": "状态流", "role": "primary"},
            {"from": "n_mqtt", "to": "n_tsdb", "label": "异步落盘", "role": "default"},
            {"from": "n_mpc", "to": "n_dash", "label": "预警/策略", "role": "primary"},
            {"from": "n_tsdb", "to": "n_gsp", "label": "批次查询", "role": "default"},
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build restrained-palette Microsoft YaHei .drawio (mxGraph XML) files from JSON."
    )
    parser.add_argument("--input", "-i", help="Path to input JSON diagram specification")
    parser.add_argument("--output", "-o", help="Path to output .drawio file")
    parser.add_argument(
        "--theme",
        choices=list(THEMES.keys()),
        default=None,
        help="Optional theme override (default: from spec or academic-blueprint)",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Generate a built-in demo .drawio file without an input JSON",
    )
    parser.add_argument(
        "--dump-demo-spec",
        action="store_true",
        help="Print the built-in demo JSON schema to stdout and exit",
    )
    args = parser.parse_args()

    if args.dump_demo_spec:
        print(json.dumps(get_demo_spec(), ensure_ascii=False, indent=2))
        return

    if not args.demo and not args.input:
        parser.error("Provide --input <spec.json> or --demo.")

    if not args.output:
        parser.error("Provide --output <file.drawio>.")

    if args.demo:
        spec = get_demo_spec()
    else:
        in_path = Path(args.input).resolve()
        if not in_path.exists():
            print(f"ERROR: input JSON not found: {in_path}", file=sys.stderr)
            sys.exit(1)
        spec = json.loads(in_path.read_text(encoding="utf-8"))

    out_path = write_drawio(spec, args.output, theme_override=args.theme)
    print(json.dumps({
        "status": "ok",
        "output": str(out_path),
        "theme": args.theme or spec.get("theme", "academic-blueprint"),
        "lanes": len(spec.get("lanes", [])),
        "nodes": len(spec.get("nodes", [])),
        "edges": len(spec.get("edges", [])),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
