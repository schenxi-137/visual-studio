#!/usr/bin/env python3
"""
Visual Studio v3.3 - Publication & Editorial Matplotlib Theme Library.
Eliminates default Matplotlib visual fatigue with curated palettes, Windows/macOS/Linux
CJK typography auto-setup, journal size presets, B&W print-safe styling, pure Origin/IEEE
paper_strict mode (with inward minor ticks & panel labels), despined axes, statistical
significance brackets, greedy direct line labeling, compliance bands, zoom insets,
callouts, and metadata-sanitized PNG/SVG/PDF export.
"""

from __future__ import annotations

import os
import re
import tempfile
from pathlib import Path
from typing import Any

import matplotlib as mpl
import matplotlib.colors as mcolors
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np

THEMES: dict[str, dict[str, Any]] = {
    "academic": {
        "bg": "#FFFFFF",
        "axes_bg": "#FFFFFF",
        "text": "#0F172A",
        "muted": "#475569",
        "grid": "#CBD5E1",
        "spine": "#64748B",
        "colors": ["#0F4C81", "#0F766E", "#D97706", "#DC2626", "#7C3AED", "#0284C7", "#64748B"],
        "accent": "#0F4C81",
        "highlight": "#DC2626",
    },
    "editorial": {
        "bg": "#F8F9FA",
        "axes_bg": "#F8F9FA",
        "text": "#111827",
        "muted": "#6B7280",
        "grid": "#D1D5DB",
        "spine": "#9CA3AF",
        "colors": ["#1D4ED8", "#E11D48", "#059669", "#D97706", "#6366F1", "#0891B2", "#4B5563"],
        "accent": "#1D4ED8",
        "highlight": "#E11D48",
    },
    "nature": {
        "bg": "#FFFFFF",
        "axes_bg": "#FFFFFF",
        "text": "#1A1A1A",
        "muted": "#525252",
        "grid": "#E5E5E5",
        "spine": "#525252",
        # Colorblind-safe Okabe-Ito + Nature inspired
        "colors": ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#4D4D4D"],
        "accent": "#0072B2",
        "highlight": "#D55E00",
    },
    "nordic": {
        "bg": "#F9FAFB",
        "axes_bg": "#F9FAFB",
        "text": "#1E293B",
        "muted": "#64748B",
        "grid": "#E2E8F0",
        "spine": "#94A3B8",
        "colors": ["#335C67", "#E09F3E", "#9E2A2B", "#548C7D", "#5C6B73", "#8D99AE", "#2B2D42"],
        "accent": "#335C67",
        "highlight": "#E09F3E",
    },
    "terracotta": {
        "bg": "#FAF7F2",
        "axes_bg": "#FAF7F2",
        "text": "#1F2421",
        "muted": "#6B655D",
        "grid": "#E7DFD3",
        "spine": "#A89F91",
        "colors": ["#C2410C", "#2F6F5E", "#B45309", "#3B5998", "#8C3B4A", "#6D7A52", "#78716C"],
        "accent": "#C2410C",
        "highlight": "#2F6F5E",
    },
    "dark": {
        "bg": "#0B1120",
        "axes_bg": "#0F172A",
        "text": "#F1F5F9",
        "muted": "#94A3B8",
        "grid": "#334155",
        "spine": "#475569",
        "colors": ["#38BDF8", "#34D399", "#FBBF24", "#F472B6", "#A78BFA", "#FB923C", "#94A3B8"],
        "accent": "#38BDF8",
        "highlight": "#FBBF24",
    },
    "tikz": {
        "bg": "#FFFFFF",
        "axes_bg": "#FFFFFF",
        "text": "#111111",
        "muted": "#374151",
        "grid": "#D1D5DB",
        "spine": "#111111",
        "colors": ["#111111", "#1E3A5F", "#8B1E1E", "#2F5D50", "#525252", "#4B5563", "#737373"],
        "accent": "#111111",
        "highlight": "#1E3A5F",
    },
}

# Target publication / document canvas sizes in inches (width, height)
SIZE_PRESETS: dict[str, tuple[float, float]] = {
    "ieee_single": (3.5, 2.55),   # IEEE 2-column single column (~89 mm)
    "ieee_double": (7.16, 3.45),  # IEEE 2-column full width (~182 mm)
    "word_full": (6.4, 3.95),     # A4 Word/thesis body width (~162 mm)
    "word_half": (3.2, 2.5),      # A4 Word/thesis half width (~81 mm)
    "ppt_wide": (10.2, 5.4),      # 16:9 presentation slide hero chart
    "square": (5.4, 5.4),         # Square (confusion matrix, radar, scatter)
    "dual_wide": (11.2, 4.5),     # Side-by-side dual-panel comparison
}

# Black-and-white / grayscale print-safe visual encoding channels
BW_COLORS: list[str] = [
    "#111111",
    "#4D4D4D",
    "#7F7F7F",
    "#B3B3B3",
    "#2B2B2B",
    "#969696",
    "#D9D9D9",
]

HATCHES: list[str] = [
    "",
    "///",
    "...",
    "xxx",
    "\\\\\\",
    "+++",
    "---",
]

LINESTYLES: list[Any] = [
    "-",
    "--",
    "-.",
    ":",
    (0, (5, 1.5, 1.5, 1.5)),
    (0, (3, 1, 1, 1, 1, 1)),
    (0, (6, 2)),
]

MARKERS: list[str] = [
    "o",
    "s",
    "^",
    "D",
    "v",
    "P",
    "X",
]

_ACTIVE_THEME: dict[str, Any] = dict(THEMES["academic"])
_ACTIVE_STYLE_NAME: str = "academic"
_BW_SAFE: bool = False
_PAPER_STRICT: bool = False
_MINOR_TICKS: bool = False


def _detect_serif_cjk_fonts() -> list[str]:
    installed = {f.name for f in fm.fontManager.ttflist}
    preferred = [
        "STSong",
        "STZhongsong",
        "Songti SC",
        "Noto Serif CJK SC",
        "Source Han Serif CN",
        "SimSun",
        "FangSong",
        "Times New Roman",
        "Microsoft YaHei",
        "DejaVu Serif",
    ]
    available = [name for name in preferred if name in installed]
    return available or ["DejaVu Serif"]


def _detect_cjk_fonts() -> list[str]:
    installed = {f.name for f in fm.fontManager.ttflist}
    preferred = [
        "Microsoft YaHei",
        "PingFang SC",
        "Source Han Sans CN",
        "Noto Sans CJK SC",
        "DengXian",
        "SimHei",
        "SimSun",
        "Segoe UI",
        "Arial",
        "DejaVu Sans",
    ]
    available = [name for name in preferred if name in installed]
    return available or ["DejaVu Sans"]


def get_figsize(preset: str, aspect: float | None = None) -> tuple[float, float]:
    """Return (width, height) in inches for a named publication size preset.

    Parameters
    ----------
    preset : str
        One of ``SIZE_PRESETS`` keys: ``ieee_single``, ``ieee_double``,
        ``word_full``, ``word_half``, ``ppt_wide``, ``square``, ``dual_wide``.
    aspect : float, optional
        Override height using ``width / aspect`` while keeping preset width.
    """
    if preset not in SIZE_PRESETS:
        raise ValueError(
            f"Unknown size preset '{preset}'. Choose from: {list(SIZE_PRESETS.keys())}"
        )
    w, h = SIZE_PRESETS[preset]
    if aspect is not None:
        if aspect <= 0:
            raise ValueError("aspect must be positive.")
        h = round(w / float(aspect), 3)
    return (w, h)


def get_active_theme() -> dict[str, Any]:
    """Return a shallow copy of the currently active theme dictionary."""
    return dict(_ACTIVE_THEME)


def is_bw_safe() -> bool:
    """Return True if grayscale / B&W print-safe mode is currently active."""
    return _BW_SAFE


def is_paper_strict() -> bool:
    """Return True if Origin/MATLAB/IEEE paper-strict mode is currently active."""
    return _PAPER_STRICT


def get_series_style(
    index: int,
    bw_safe: bool | None = None,
    cycle_linestyles: bool = False,
) -> dict[str, Any]:
    """Return cohesive style kwargs (color, linestyle, marker, hatch, edgecolor) for series ``index``."""
    use_bw = _BW_SAFE if bw_safe is None else bool(bw_safe)
    colors = BW_COLORS if use_bw else _ACTIVE_THEME["colors"]
    idx = int(index)
    return {
        "color": colors[idx % len(colors)],
        "linestyle": LINESTYLES[idx % len(LINESTYLES)] if (use_bw or cycle_linestyles) else "-",
        "marker": MARKERS[idx % len(MARKERS)],
        "hatch": HATCHES[idx % len(HATCHES)] if use_bw else "",
        "edgecolor": "#111111" if use_bw else "none",
        "linewidth_patch": 0.85 if use_bw else 0.0,
    }


def apply_theme(
    style: str = "academic",
    font_scale: float = 1.0,
    bw_safe: bool = False,
    paper_strict: bool = False,
    minor_ticks: bool | None = None,
) -> dict[str, Any]:
    """Apply a curated publication/editorial Matplotlib theme with CJK font support.

    Parameters
    ----------
    style : str
        Theme name from ``THEMES`` (``academic``, ``editorial``, ``nature``,
        ``nordic``, ``terracotta``, ``dark``, ``tikz``).
    font_scale : float
        Multiplier applied to base font sizes.
    bw_safe : bool
        When True, forces high-contrast print-safe grayscale luminance steps,
        pure white canvas, dark bar outlines, and multi-linestyle prop cycles
        so black-and-white printed reports remain 100% legible.
    paper_strict : bool
        When True, activates pure Origin/MATLAB/IEEE paper-strict formatting:
        suppresses in-figure poster titles/subtitles (for Word/LaTeX captions),
        enables 4-sided boxed frame with inward major & minor ticks, crisp
        sharp-cornered black-bordered legend, and minimal callouts.
    minor_ticks : bool, optional
        Explicitly enable/disable minor ticks (defaults to True when
        ``paper_strict=True``, else False).
    """
    global _ACTIVE_THEME, _ACTIVE_STYLE_NAME, _BW_SAFE, _PAPER_STRICT, _MINOR_TICKS
    if style not in THEMES:
        raise ValueError(f"Unknown theme '{style}'. Choose from: {list(THEMES.keys())}")

    _ACTIVE_STYLE_NAME = style
    _BW_SAFE = bool(bw_safe)
    _PAPER_STRICT = bool(paper_strict)
    _MINOR_TICKS = bool(_PAPER_STRICT if minor_ticks is None else minor_ticks)

    if _BW_SAFE:
        theme = {
            "bg": "#FFFFFF",
            "axes_bg": "#FFFFFF",
            "text": "#000000",
            "muted": "#3F3F3F",
            "grid": "#BDBDBD",
            "spine": "#222222",
            "colors": list(BW_COLORS),
            "accent": "#111111",
            "highlight": "#333333",
        }
        prop_cycle = mpl.cycler(color=BW_COLORS) + mpl.cycler(linestyle=LINESTYLES)
        patch_edge = "#111111"
        patch_lw = 0.8
    else:
        theme = dict(THEMES[style])
        theme["colors"] = list(theme["colors"])
        prop_cycle = mpl.cycler(color=theme["colors"])
        patch_edge = "none"
        patch_lw = 0.0

    is_tikz = (style == "tikz")
    is_boxed = is_tikz or _PAPER_STRICT
    if is_tikz and not _BW_SAFE:
        prop_cycle = mpl.cycler(color=theme["colors"]) + mpl.cycler(linestyle=LINESTYLES)
        patch_edge = "#111111"
        patch_lw = 0.75
    elif _PAPER_STRICT and not _BW_SAFE:
        theme["bg"] = "#FFFFFF"
        theme["axes_bg"] = "#FFFFFF"
        theme["spine"] = "#111111"

    _ACTIVE_THEME = theme

    fonts = _detect_serif_cjk_fonts() if is_tikz else _detect_cjk_fonts()
    mpl.rcParams.update({
        "font.family": "serif" if is_tikz else "sans-serif",
        "font.serif": fonts if is_tikz else mpl.rcParams.get("font.serif", ["DejaVu Serif"]),
        "font.sans-serif": fonts if not is_tikz else _detect_cjk_fonts(),
        "mathtext.fontset": "stix" if is_boxed else "dejavusans",
        "axes.unicode_minus": False,
        "figure.facecolor": theme["bg"],
        "axes.facecolor": theme["axes_bg"],
        "savefig.facecolor": theme["bg"],
        "savefig.edgecolor": theme["bg"],
        "text.color": theme["text"],
        "axes.labelcolor": theme["text"],
        "xtick.color": theme["text"] if is_boxed else theme["muted"],
        "ytick.color": theme["text"] if is_boxed else theme["muted"],
        "xtick.direction": "in" if is_boxed else "out",
        "ytick.direction": "in" if is_boxed else "out",
        "xtick.top": is_boxed,
        "ytick.right": is_boxed,
        "xtick.minor.visible": _MINOR_TICKS,
        "ytick.minor.visible": _MINOR_TICKS,
        "xtick.minor.top": is_boxed and _MINOR_TICKS,
        "ytick.minor.right": is_boxed and _MINOR_TICKS,
        "axes.edgecolor": theme["spine"],
        "axes.linewidth": 0.85 if is_boxed else 0.9,
        "axes.spines.top": is_boxed,
        "axes.spines.right": is_boxed,
        "axes.grid": not _PAPER_STRICT or is_tikz,
        "axes.grid.axis": "both" if is_boxed else "y",
        "axes.axisbelow": True,
        "grid.color": theme["grid"],
        "grid.linestyle": ":" if is_boxed else "--",
        "grid.linewidth": 0.55 if is_boxed else 0.7,
        "grid.alpha": 0.40 if is_boxed else 0.65,
        "axes.prop_cycle": prop_cycle,
        "font.size": 10.5 * font_scale,
        "axes.titlesize": 12.2 * font_scale if is_boxed else 13.0 * font_scale,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5 * font_scale,
        "axes.labelweight": "normal" if is_boxed else "medium",
        "xtick.labelsize": 9.5 * font_scale,
        "ytick.labelsize": 9.5 * font_scale,
        "legend.fontsize": 8.8 * font_scale if is_boxed else 9.0 * font_scale,
        "legend.frameon": is_boxed,
        "legend.edgecolor": "#111111" if is_boxed else "inherit",
        "legend.facecolor": "#FFFFFF" if is_boxed else "inherit",
        "legend.framealpha": 1.0 if is_boxed else 0.8,
        "legend.fancybox": False if is_boxed else True,
        "legend.borderpad": 0.35 if is_boxed else 0.4,
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "lines.linewidth": 1.55 if is_boxed else 2.1,
        "lines.markersize": 5.2 if is_boxed else 6.0,
        "patch.edgecolor": patch_edge,
        "patch.linewidth": patch_lw,
        "hatch.color": "#222222",
        "hatch.linewidth": 0.7,
    })
    return dict(theme)


def new_figure(
    figsize: tuple[float, float] | str = (8.6, 5.0),
    nrows: int = 1,
    ncols: int = 1,
    preset: str | None = None,
    **kwargs,
):
    """Create a figure with comfortable default proportions or a named size preset."""
    if preset is not None:
        resolved_size = get_figsize(preset)
    elif isinstance(figsize, str):
        resolved_size = get_figsize(figsize)
    else:
        resolved_size = figsize

    kwargs.setdefault("constrained_layout", False)
    fig, axes = plt.subplots(nrows=nrows, ncols=ncols, figsize=resolved_size, **kwargs)
    return fig, axes


def style_axes(
    ax,
    title: str | None = None,
    subtitle: str | None = None,
    xlabel: str | None = None,
    ylabel: str | None = None,
    grid_axis: str | None = "y",
    title_pad: float | None = None,
    subtitle_y: float | None = None,
    force_title: bool = False,
):
    """Apply clean editorial or paper-strict Origin/IEEE axes styling."""
    t = _ACTIVE_THEME
    is_tikz = (_ACTIVE_STYLE_NAME == "tikz")
    is_boxed = is_tikz or _PAPER_STRICT
    ax.spines["top"].set_visible(is_boxed)
    ax.spines["right"].set_visible(is_boxed)
    for sp in ("left", "bottom", "top", "right"):
        ax.spines[sp].set_color(t["spine"])
        if is_boxed:
            ax.spines[sp].set_linewidth(0.85)
    ax.tick_params(
        axis="both",
        which="major",
        direction="in" if is_boxed else "out",
        top=is_boxed,
        right=is_boxed,
        length=4.5 if is_boxed else 3.5,
        width=0.8,
        colors=t["text"] if is_boxed else t["muted"],
    )
    if _MINOR_TICKS:
        try:
            ax.minorticks_on()
            ax.tick_params(
                axis="both",
                which="minor",
                direction="in" if is_boxed else "out",
                top=is_boxed,
                right=is_boxed,
                length=2.4,
                width=0.6,
                colors=t["text"] if is_boxed else t["muted"],
            )
        except Exception:
            pass

    if grid_axis:
        eff_axis = "both" if (is_boxed and grid_axis == "y") else grid_axis
        ax.grid(
            True,
            axis=eff_axis,
            linestyle=":" if is_boxed else "--",
            linewidth=0.55 if is_boxed else 0.7,
            color=t["grid"],
            alpha=0.40 if is_boxed else 0.65,
        )
        if eff_axis == "y":
            ax.grid(False, axis="x")
        elif eff_axis == "x":
            ax.grid(False, axis="y")
    else:
        ax.grid(False)

    if xlabel:
        ax.set_xlabel(xlabel, labelpad=7 if is_boxed else 8, color=t["text"])
    if ylabel:
        ax.set_ylabel(ylabel, labelpad=7 if is_boxed else 8, color=t["text"])

    # In paper_strict mode, suppress poster titles/subtitles (captions live in Word/LaTeX)
    if _PAPER_STRICT and not force_title:
        return

    title_size = mpl.rcParams.get("axes.titlesize", 13.0)
    sub_size = max(8.2, float(title_size) * 0.74)

    if title and subtitle:
        pad = 22 if title_pad is None else title_pad
        sub_y = 1.03 if subtitle_y is None else subtitle_y
        ax.set_title(title, loc="left", pad=pad, fontsize=title_size, fontweight="bold", color=t["text"])
        ax.text(
            0.0, sub_y, subtitle,
            transform=ax.transAxes,
            fontsize=sub_size,
            color=t["muted"],
            ha="left", va="bottom",
        )
    elif title:
        pad = 12 if title_pad is None else title_pad
        ax.set_title(title, loc="left", pad=pad, fontsize=title_size, fontweight="bold", color=t["text"])


def add_panel_label(
    ax,
    label: str = "(a)",
    loc: str = "top-left",
    inside: bool = False,
    fontsize: float = 10.5,
):
    """Place a crisp journal-standard subfigure label such as '(a)' or '(b)'."""
    t = _ACTIVE_THEME
    if inside:
        coords = {
            "top-left": (0.03, 0.96, "left", "top"),
            "top-right": (0.97, 0.96, "right", "top"),
            "bottom-left": (0.03, 0.05, "left", "bottom"),
            "bottom-right": (0.97, 0.05, "right", "bottom"),
        }.get(loc, (0.03, 0.96, "left", "top"))
    else:
        coords = {
            "top-left": (-0.02, 1.03, "left", "bottom"),
            "top-right": (1.00, 1.03, "right", "bottom"),
        }.get(loc, (-0.02, 1.03, "left", "bottom"))
    x, y, ha, va = coords
    return ax.text(
        x, y, label,
        transform=ax.transAxes,
        ha=ha, va=va,
        fontsize=fontsize,
        fontweight="bold",
        color=t["text"],
        zorder=9,
    )


def annotate_bars(
    ax,
    fmt: str = "{:.1f}",
    yerr=None,
    offset: float = 5,
    fontsize: float = 9.2,
    bold_max: bool = True,
    horizontal: bool = False,
):
    """Add crisp direct data labels above vertical bars or beside horizontal bars."""
    t = _ACTIVE_THEME
    if horizontal:
        bars = [p for p in ax.patches if hasattr(p, "get_width") and p.get_width() != 0]
        if not bars:
            return
        max_w = max(b.get_width() for b in bars)
        for idx, b in enumerate(bars):
            w = b.get_width()
            err = float(yerr[idx]) if (yerr is not None and idx < len(yerr)) else 0.0
            is_max = bold_max and np.isclose(w, max_w)
            sign = 1.0 if w >= 0 else -1.0
            ax.annotate(
                fmt.format(w),
                xy=(w + sign * err, b.get_y() + b.get_height() / 2),
                xytext=(offset if w >= 0 else -offset, 0),
                textcoords="offset points",
                ha="left" if w >= 0 else "right",
                va="center",
                fontsize=fontsize,
                fontweight="bold" if is_max else "normal",
                color=t["text"] if is_max else t["muted"],
            )
        return

    bars = [p for p in ax.patches if hasattr(p, "get_height") and p.get_height() != 0]
    if not bars:
        return
    max_h = max(b.get_height() for b in bars)
    for idx, b in enumerate(bars):
        h = b.get_height()
        err = float(yerr[idx]) if (yerr is not None and idx < len(yerr)) else 0.0
        is_max = bold_max and np.isclose(h, max_h)
        sign = 1.0 if h >= 0 else -1.0
        ax.annotate(
            fmt.format(h),
            xy=(b.get_x() + b.get_width() / 2, h + sign * err),
            xytext=(0, offset if h >= 0 else -offset),
            textcoords="offset points",
            ha="center",
            va="bottom" if h >= 0 else "top",
            fontsize=fontsize,
            fontweight="bold" if is_max else "normal",
            color=t["text"] if is_max else t["muted"],
        )


def add_sig_bracket(
    ax,
    x1: float,
    x2: float,
    y: float,
    label: str = "p < 0.01 **",
    h: float | None = None,
    text_offset: float | None = None,
    color: str | None = None,
    lw: float = 1.1,
    fontsize: float = 8.8,
):
    """Draw a clean statistical significance bracket between ``x1`` and ``x2`` at height ``y``.

    Automatically expands the upper y-axis limit if needed so the bracket and label
    never collide with the top frame or chart title.
    """
    t = _ACTIVE_THEME
    c = color or t["text"]
    y0, y1 = ax.get_ylim()
    yrange = abs(y1 - y0) if not np.isclose(y1, y0) else 1.0

    bh = float(h) if h is not None else 0.032 * yrange
    toff = float(text_offset) if text_offset is not None else 0.35 * bh

    (line,) = ax.plot(
        [x1, x1, x2, x2],
        [y, y + bh, y + bh, y],
        color=c,
        linestyle="-",
        linewidth=lw,
        solid_capstyle="butt",
        clip_on=False,
        zorder=6,
    )
    txt = ax.text(
        (x1 + x2) / 2.0,
        y + bh + toff,
        label,
        ha="center",
        va="bottom",
        fontsize=fontsize,
        fontweight="semibold",
        color=c,
        zorder=6,
    )

    # Ensure generous headroom above the bracket label
    needed_top = y + bh + toff + 0.08 * yrange
    if needed_top > y1:
        ax.set_ylim(y0, needed_top)

    return line, txt


def label_lines_directly(
    ax,
    x_offset: float = 0.015,
    min_sep_frac: float = 0.06,
    fontsize: float = 9.0,
    fontweight: str = "semibold",
    hide_legend: bool = True,
):
    """Place direct end-of-line curve labels with greedy vertical de-overlap.

    Replaces cluttered floating legend boxes by attaching each series label to the
    right endpoint of its curve and resolving collisions in axes-fraction space.
    """
    t = _ACTIVE_THEME
    items = []
    for line in ax.get_lines():
        lbl = line.get_label()
        if not lbl or lbl.startswith("_"):
            continue
        xdata = np.asarray(line.get_xdata(), dtype=float)
        ydata = np.asarray(line.get_ydata(), dtype=float)
        mask = np.isfinite(xdata) & np.isfinite(ydata)
        if not np.any(mask):
            continue
        xf, yf = xdata[mask], ydata[mask]
        order = np.argsort(xf)
        x_end = float(xf[order[-1]])
        y_end = float(yf[order[-1]])
        items.append({
            "line": line,
            "label": lbl,
            "x_end": x_end,
            "y_end": y_end,
            "color": line.get_color(),
        })

    if not items:
        return []

    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    x_span = (x1 - x0) if not np.isclose(x1, x0) else 1.0
    is_log_y = ax.get_yscale() == "log"

    def _to_frac(yv: float) -> float:
        if is_log_y:
            ly0 = np.log10(max(y0, 1e-12))
            ly1 = np.log10(max(y1, 1e-12))
            return (np.log10(max(yv, 1e-12)) - ly0) / max(ly1 - ly0, 1e-12)
        return (yv - y0) / (y1 - y0) if not np.isclose(y1, y0) else 0.5

    def _from_frac(f: float) -> float:
        if is_log_y:
            ly0 = np.log10(max(y0, 1e-12))
            ly1 = np.log10(max(y1, 1e-12))
            return float(10 ** (ly0 + f * (ly1 - ly0)))
        return float(y0 + f * (y1 - y0))

    for it in items:
        it["y_frac"] = _to_frac(it["y_end"])

    # Sort bottom-to-top and run greedy de-overlap with bounded clamp
    items.sort(key=lambda d: d["y_frac"])
    n = len(items)
    eff_sep = min(float(min_sep_frac), 0.92 / max(n - 1, 1)) if n > 1 else 0.0
    pos = np.array([it["y_frac"] for it in items], dtype=float)
    pos = np.clip(pos, 0.03, 0.97)

    # Iterative forward-backward relaxation keeps labels close to true endpoints
    for _ in range(12):
        # Forward pass (push up)
        for i in range(1, n):
            if pos[i] - pos[i - 1] < eff_sep:
                pos[i] = pos[i - 1] + eff_sep
        # Clamp top and push down
        if pos[-1] > 0.97:
            pos[-1] = 0.97
            for i in range(n - 2, -1, -1):
                if pos[i + 1] - pos[i] < eff_sep:
                    pos[i] = pos[i + 1] - eff_sep
        # Clamp bottom and push up
        if pos[0] < 0.03:
            pos[0] = 0.03
            for i in range(1, n):
                if pos[i] - pos[i - 1] < eff_sep:
                    pos[i] = pos[i - 1] + eff_sep

    artists = []
    for it, target_frac in zip(items, pos):
        y_placed = _from_frac(float(target_frac))
        x_text = it["x_end"] + x_offset * x_span
        shifted = abs(float(target_frac) - it["y_frac"]) > 0.015
        if shifted:
            ax.plot(
                [it["x_end"] + 0.003 * x_span, x_text - 0.003 * x_span],
                [it["y_end"], y_placed],
                color=t["muted"],
                linestyle="-",
                linewidth=0.7,
                alpha=0.55,
                clip_on=False,
                zorder=4,
            )
        txt = ax.text(
            x_text,
            y_placed,
            it["label"],
            color=it["color"],
            fontsize=fontsize,
            fontweight=fontweight,
            ha="left",
            va="center",
            clip_on=False,
            zorder=5,
        )
        artists.append(txt)

    if hide_legend and ax.get_legend() is not None:
        ax.get_legend().remove()

    return artists


def add_threshold_band(
    ax,
    low: float,
    high: float,
    label: str | None = None,
    axis: str = "y",
    color: str | None = None,
    alpha: float = 0.14,
    label_loc: str = "right",
    show_bounds: bool = True,
    fontsize: float = 8.4,
):
    """Shade a compliance / normal operating band along the ``y`` or ``x`` axis."""
    t = _ACTIVE_THEME
    if color is None:
        color = "#888888" if _BW_SAFE else "#0F766E"

    hatch = "///" if _BW_SAFE else None
    span_kwargs = dict(
        facecolor=color,
        edgecolor=color if _BW_SAFE else "none",
        alpha=alpha if not _BW_SAFE else max(alpha, 0.16),
        hatch=hatch,
        zorder=1,
    )

    if axis == "y":
        span = ax.axhspan(low, high, **span_kwargs)
        if show_bounds:
            ax.axhline(low, color=color, linestyle=":", linewidth=0.9, alpha=0.65, zorder=2)
            ax.axhline(high, color=color, linestyle=":", linewidth=0.9, alpha=0.65, zorder=2)
    elif axis == "x":
        span = ax.axvspan(low, high, **span_kwargs)
        if show_bounds:
            ax.axvline(low, color=color, linestyle=":", linewidth=0.9, alpha=0.65, zorder=2)
            ax.axvline(high, color=color, linestyle=":", linewidth=0.9, alpha=0.65, zorder=2)
    else:
        raise ValueError("axis must be 'y' or 'x'.")

    txt = None
    if label:
        txt_color = t["text"] if _BW_SAFE else color
        if axis == "y":
            mid = (low + high) / 2.0
            x_frac = 0.985 if label_loc == "right" else 0.015
            ha = "right" if label_loc == "right" else "left"
            txt = ax.text(
                x_frac,
                mid,
                label,
                transform=ax.get_yaxis_transform(),
                ha=ha,
                va="center",
                fontsize=fontsize,
                fontweight="semibold",
                color=txt_color,
                bbox=dict(
                    boxstyle="round,pad=0.22",
                    facecolor=t["bg"],
                    edgecolor=color,
                    linewidth=0.7,
                    alpha=0.88,
                ),
                zorder=5,
            )
        else:
            mid = (low + high) / 2.0
            y_frac = 0.96 if label_loc != "bottom" else 0.04
            va = "top" if label_loc != "bottom" else "bottom"
            txt = ax.text(
                mid,
                y_frac,
                label,
                transform=ax.get_xaxis_transform(),
                ha="center",
                va=va,
                fontsize=fontsize,
                fontweight="semibold",
                color=txt_color,
                bbox=dict(
                    boxstyle="round,pad=0.22",
                    facecolor=t["bg"],
                    edgecolor=color,
                    linewidth=0.7,
                    alpha=0.88,
                ),
                zorder=5,
            )

    return span, txt


def add_zoom_inset(
    ax,
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    bounds: list[float] | tuple[float, float, float, float] = (0.56, 0.50, 0.40, 0.40),
    mirror_lines: bool = True,
    connect: bool = True,
    border_color: str | None = None,
    grid: bool = True,
):
    """Create a clean magnified inset axes with optional auto-mirrored curves & connectors."""
    t = _ACTIVE_THEME
    ec = border_color or t["spine"]
    axins = ax.inset_axes(list(bounds))
    axins.set_facecolor(t["axes_bg"])

    if mirror_lines:
        for line in ax.get_lines():
            xdata = line.get_xdata()
            ydata = line.get_ydata()
            if len(xdata) == 0:
                continue
            axins.plot(
                xdata,
                ydata,
                color=line.get_color(),
                linestyle=line.get_linestyle(),
                linewidth=max(1.2, float(line.get_linewidth()) * 0.85),
                marker=line.get_marker(),
                markersize=max(3.5, float(line.get_markersize()) * 0.7),
                markevery=line.get_markevery(),
                alpha=line.get_alpha(),
                zorder=line.get_zorder(),
            )
        # Mirror shaded bands (PolyCollection from fill_between)
        for col in ax.collections:
            paths = col.get_paths()
            if not paths:
                continue
            fc = col.get_facecolor()
            alpha_val = col.get_alpha()
            for p in paths:
                verts = p.vertices
                if len(verts) >= 3:
                    poly = mpl.patches.Polygon(
                        verts,
                        closed=True,
                        facecolor=fc[0] if len(fc) > 0 else "none",
                        edgecolor="none",
                        alpha=alpha_val if alpha_val is not None else None,
                        zorder=col.get_zorder(),
                    )
                    axins.add_patch(poly)

    axins.set_xlim(xlim)
    axins.set_ylim(ylim)
    axins.tick_params(axis="both", labelsize=7.5, length=2.5, width=0.7, colors=t["muted"])
    for spine in axins.spines.values():
        spine.set_visible(True)
        spine.set_color(ec)
        spine.set_linewidth(0.85)

    if grid:
        axins.grid(True, linestyle="--", linewidth=0.55, color=t["grid"], alpha=0.6)
    else:
        axins.grid(False)

    if connect:
        ax.indicate_inset_zoom(axins, edgecolor=ec, linewidth=0.85, alpha=0.8)

    return axins


def add_callout(ax, text: str, xy, xytext, color: str | None = None, rad: float = 0.2):
    """Draw a clean editorial callout (or minimal Origin-style annotation in paper_strict mode)."""
    t = _ACTIVE_THEME
    c = color or (t["text"] if (_BW_SAFE or _PAPER_STRICT) else t["highlight"])
    bbox_cfg = (
        dict(boxstyle="square,pad=0.22", facecolor="#FFFFFF", edgecolor="#111111", linewidth=0.65, alpha=0.95)
        if _PAPER_STRICT
        else dict(boxstyle="round,pad=0.35", facecolor=t["bg"], edgecolor=c, linewidth=1.1, alpha=0.95)
    )
    ax.annotate(
        text,
        xy=xy,
        xytext=xytext,
        fontsize=8.6 if _PAPER_STRICT else 9.0,
        fontweight="normal" if _PAPER_STRICT else "bold",
        color=c,
        ha="left",
        va="center",
        bbox=bbox_cfg,
        arrowprops=dict(
            arrowstyle="-|>" if _PAPER_STRICT else "->",
            color=c,
            lw=0.95 if _PAPER_STRICT else 1.25,
            connectionstyle=f"arc3,rad={0.0 if _PAPER_STRICT else rad}",
        ),
        zorder=7,
    )


def add_source(fig, text: str, y: float = -0.045):
    """Place a subtle editorial footnote / data source cleanly below the x-axis."""
    t = _ACTIVE_THEME
    fig.text(0.015, y, text, fontsize=8.3, color=t["muted"], ha="left", va="top")


def _sanitize_pdf_file(pdf_path: Path, title: str = "", author: str = "") -> None:
    """Strip Matplotlib/script producer traces from PDF Info dict and XMP metadata."""
    try:
        import pymupdf as _pdf_mod
    except ImportError:
        try:
            import fitz as _pdf_mod  # type: ignore[no-redef]
        except ImportError:
            return

    tmp_fd, tmp_name = tempfile.mkstemp(suffix=".pdf", dir=str(pdf_path.parent))
    os.close(tmp_fd)
    tmp_path = Path(tmp_name)
    try:
        doc = _pdf_mod.open(str(pdf_path))
        try:
            doc.set_metadata({
                "title": title or "",
                "author": author or "",
                "subject": "",
                "keywords": "",
                "creator": "Microsoft Office Word",
                "producer": "Microsoft Office Word",
            })
            try:
                doc.del_xml_metadata()
            except Exception:
                pass
            doc.save(str(tmp_path), garbage=3, deflate=True)
        finally:
            doc.close()
        os.replace(str(tmp_path), str(pdf_path))
    finally:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass


def _sanitize_svg_file(svg_path: Path) -> None:
    """Remove Matplotlib generator comments and dc:creator script tags from SVG."""
    try:
        raw = svg_path.read_text(encoding="utf-8")
        cleaned = re.sub(r"<!--\s*Created with matplotlib.*?-->\s*", "", raw, flags=re.DOTALL | re.IGNORECASE)
        cleaned = re.sub(r"<metadata>.*?</metadata>\s*", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
        if cleaned != raw:
            svg_path.write_text(cleaned, encoding="utf-8")
    except OSError:
        pass


def save_fig(
    fig,
    path,
    also_svg: bool = True,
    also_pdf: bool = False,
    dpi: int = 300,
    pad_inches: float = 0.22,
    sanitize_metadata: bool = True,
    title: str = "",
    author: str = "",
) -> list[str]:
    """Save figure as crisp 300 DPI PNG and optional lossless SVG/PDF with clean metadata."""
    out = Path(path).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    saved: list[str] = [str(out)]

    png_meta = {"Software": None} if sanitize_metadata else None
    fig.savefig(out, dpi=dpi, bbox_inches="tight", pad_inches=pad_inches, metadata=png_meta)

    if also_svg:
        svg_path = out.with_suffix(".svg")
        svg_meta = {"Creator": None, "Date": None} if sanitize_metadata else None
        fig.savefig(svg_path, bbox_inches="tight", pad_inches=pad_inches, metadata=svg_meta)
        if sanitize_metadata:
            _sanitize_svg_file(svg_path)
        saved.append(str(svg_path))

    if also_pdf:
        pdf_path = out.with_suffix(".pdf")
        pdf_meta = (
            {
                "Creator": "Microsoft Office Word",
                "Title": title,
                "Author": author,
                "CreationDate": None,
            }
            if sanitize_metadata
            else None
        )
        fig.savefig(pdf_path, bbox_inches="tight", pad_inches=pad_inches, metadata=pdf_meta)
        if sanitize_metadata:
            _sanitize_pdf_file(pdf_path, title=title, author=author)
        saved.append(str(pdf_path))

    return saved


def _make_single_hue_cmap(hex_color: str, name: str = "vs_single_hue") -> mcolors.Colormap:
    """Build a crisp, publication-grade light-to-accent sequential colormap."""
    rgb = mcolors.to_rgb(hex_color)
    # Mix white -> soft tint -> mid tone -> accent -> deepened accent
    stops = [
        (1.0, 1.0, 1.0),
        tuple(0.82 + 0.18 * c for c in rgb),
        tuple(0.45 + 0.55 * c for c in rgb),
        rgb,
        tuple(0.68 * c for c in rgb),
    ]
    return mcolors.LinearSegmentedColormap.from_list(name, stops, N=256)
