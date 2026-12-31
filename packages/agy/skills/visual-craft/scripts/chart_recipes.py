#!/usr/bin/env python3
"""
Visual Studio v3.0 - Publication Chart Recipes Library.
Zero-boilerplate, parameterized data visualization recipes built on ``plot_theme.py``
so thesis, course-design, IEEE/Nature, and editorial figures look publication-ready
out of the box (including full B&W print-safe mode).

All 8 recipes return ``(fig, axes)`` so callers can further customize or pass
directly to ``plot_theme.save_fig(fig, ...)``.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

import matplotlib as mpl
import matplotlib.colors as mcolors
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

from plot_theme import (
    BW_COLORS,
    HATCHES,
    LINESTYLES,
    MARKERS,
    _make_single_hue_cmap,
    add_callout,
    add_sig_bracket,
    add_source,
    add_threshold_band,
    add_zoom_inset,
    annotate_bars,
    apply_theme,
    get_active_theme,
    get_figsize,
    get_series_style,
    is_bw_safe,
    is_paper_strict,
    label_lines_directly,
    new_figure,
    style_axes,
)


def _resolve_fig_ax(ax, figsize, preset: str, polar: bool = False):
    """Create or reuse a figure/axes pair using preset sizing when ``ax`` is None."""
    if ax is not None:
        return ax.figure, ax
    size = get_figsize(preset) if figsize is None else (
        get_figsize(figsize) if isinstance(figsize, str) else figsize
    )
    if polar:
        fig, created_ax = plt.subplots(figsize=size, subplot_kw={"projection": "polar"})
        return fig, created_ax
    return new_figure(figsize=size)


def _muted_bar_color(theme: dict[str, Any], bw: bool) -> str:
    if bw:
        return "#B8B8B8"
    bg_rgb = mcolors.to_rgb(theme["bg"])
    luminance = 0.299 * bg_rgb[0] + 0.587 * bg_rgb[1] + 0.114 * bg_rgb[2]
    return "#334155" if luminance < 0.35 else "#CBD5E1"


def _maybe_apply_theme(style: str | None, bw_safe: bool | None):
    if style is not None:
        apply_theme(style=style, bw_safe=bool(bw_safe) if bw_safe is not None else is_bw_safe())
    elif bw_safe is not None and bool(bw_safe) != is_bw_safe():
        # Re-apply current palette semantics in requested bw_safe mode
        from plot_theme import _ACTIVE_STYLE_NAME
        apply_theme(style=_ACTIVE_STYLE_NAME, bw_safe=bool(bw_safe))


# =============================================================================
# 1. Ablation Bar Chart
# =============================================================================
def ablation_bar(
    labels: Sequence[str],
    values: Sequence[float],
    errors: Sequence[float] | None = None,
    highlight_idx: int | None = -1,
    show_delta: bool = True,
    baseline_idx: int = 0,
    horizontal: bool = False,
    ylabel: str | None = "Score",
    xlabel: str | None = None,
    title: str | None = None,
    subtitle: str | None = None,
    source: str | None = None,
    fmt: str = "{:.2f}",
    delta_fmt: str = "{:+.2f}",
    sig_pairs: Sequence[tuple[int, int, str]] | None = None,
    style: str | None = None,
    bw_safe: bool | None = None,
    preset: str = "word_full",
    figsize: tuple[float, float] | str | None = None,
    ax=None,
):
    """Ablation / model comparison bar chart with focal highlight & delta badges."""
    _maybe_apply_theme(style, bw_safe)
    t = get_active_theme()
    bw = is_bw_safe()

    vals = np.asarray(values, dtype=float)
    n = len(vals)
    errs = np.asarray(errors, dtype=float) if errors is not None else None
    pos = np.arange(n)

    hi = None
    if highlight_idx is not None:
        hi = highlight_idx if highlight_idx >= 0 else n + highlight_idx
        if not (0 <= hi < n):
            hi = None
    base_i = baseline_idx if baseline_idx >= 0 else n + baseline_idx
    base_val = float(vals[base_i]) if 0 <= base_i < n else float(vals[0])

    muted_col = _muted_bar_color(t, bw)
    hi_col = "#1F1F1F" if bw else t["accent"]

    bar_colors = [hi_col if i == hi else muted_col for i in range(n)]
    bar_edges = [("#111111" if bw else (t["accent"] if i == hi else "none")) for i in range(n)]
    bar_lws = [0.95 if bw else (0.8 if i == hi else 0.0) for i in range(n)]

    fig, ax = _resolve_fig_ax(ax, figsize, preset)

    err_kw = dict(ecolor=t["text"] if bw else t["muted"], elinewidth=1.1, capsize=3.5, capthick=1.0)
    if horizontal:
        bars = ax.barh(
            pos, vals, xerr=errs, height=0.58, color=bar_colors,
            edgecolor=bar_edges, linewidth=bar_lws, error_kw=err_kw, zorder=3,
        )
        if bw and hi is not None:
            bars[hi].set_hatch("///")
        ax.set_yticks(pos)
        ax.set_yticklabels(labels)
        ax.invert_yaxis()
        style_axes(ax, title=title, subtitle=subtitle, xlabel=xlabel or ylabel, ylabel=None, grid_axis="x")
        max_reach = float(np.max(vals + (errs if errs is not None else 0.0)))
        min_reach = float(np.min(vals - (errs if errs is not None else 0.0)))
        span = max(max_reach - min(0.0, min_reach), 1e-6)
        x_low = 0.0 if min_reach >= 0 else min_reach - 0.08 * span
        ax.set_xlim(x_low, max_reach + (0.30 if show_delta else 0.16) * span)

        for i, (b, v) in enumerate(zip(bars, vals)):
            e = float(errs[i]) if errs is not None else 0.0
            is_hi = i == hi
            delta_str = ""
            if show_delta and i != base_i:
                delta_str = f"  ({delta_fmt.format(v - base_val)})"
            ax.annotate(
                f"{fmt.format(v)}{delta_str}",
                xy=(v + e, b.get_y() + b.get_height() / 2.0),
                xytext=(5, 0),
                textcoords="offset points",
                ha="left",
                va="center",
                fontsize=8.8,
                fontweight="bold" if is_hi else "normal",
                color=t["text"] if is_hi else t["muted"],
            )
    else:
        bars = ax.bar(
            pos, vals, yerr=errs, width=0.56, color=bar_colors,
            edgecolor=bar_edges, linewidth=bar_lws, error_kw=err_kw, zorder=3,
        )
        if bw and hi is not None:
            bars[hi].set_hatch("///")
        ax.set_xticks(pos)
        ax.set_xticklabels(labels)
        style_axes(ax, title=title, subtitle=subtitle, xlabel=xlabel, ylabel=ylabel, grid_axis="y")

        max_reach = float(np.max(vals + (errs if errs is not None else 0.0)))
        min_reach = float(np.min(vals - (errs if errs is not None else 0.0)))
        span = max(max_reach - min(0.0, min_reach), 1e-6)
        extra_top = 0.28 if show_delta else 0.15
        if sig_pairs:
            extra_top += 0.14 * len(sig_pairs)
        y_low = 0.0 if min_reach >= 0 else min_reach - 0.08 * span
        ax.set_ylim(y_low, max_reach + extra_top * span)

        for i, (b, v) in enumerate(zip(bars, vals)):
            e = float(errs[i]) if errs is not None else 0.0
            is_hi = i == hi
            lbl_txt = fmt.format(v)
            if show_delta and i != base_i:
                lbl_txt = f"{lbl_txt}\n({delta_fmt.format(v - base_val)})"
            ax.annotate(
                lbl_txt,
                xy=(b.get_x() + b.get_width() / 2.0, v + e),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8.6,
                fontweight="bold" if is_hi else "normal",
                color=t["text"] if is_hi else t["muted"],
            )

        if sig_pairs:
            base_y = max_reach + (0.22 if show_delta else 0.10) * span
            step_y = 0.12 * span
            for k, (i1, i2, s_lbl) in enumerate(sig_pairs):
                add_sig_bracket(ax, float(i1), float(i2), base_y + k * step_y, label=s_lbl, h=0.025 * span)

    if source:
        add_source(fig, source)
    return fig, ax


# =============================================================================
# 2. Convergence Band (Multi-Seed Training / Optimization Curves)
# =============================================================================
def _moving_average(y: np.ndarray, window: int) -> np.ndarray:
    if window <= 1 or window > len(y):
        return y
    kernel = np.ones(window, dtype=float) / window
    pad_l = window // 2
    pad_r = window - 1 - pad_l
    padded = np.pad(y, (pad_l, pad_r), mode="edge")
    return np.convolve(padded, kernel, mode="valid")


def convergence_band(
    x: Sequence[float],
    series_dict: Mapping[str, Any],
    xlabel: str = "Epoch",
    ylabel: str = "Metric",
    title: str | None = None,
    subtitle: str | None = None,
    source: str | None = None,
    threshold: float | tuple[float, float] | None = None,
    threshold_label: str | None = None,
    callout: dict[str, Any] | None = None,
    direct_labels: bool = True,
    band_alpha: float = 0.16,
    smooth_window: int | None = None,
    zoom_inset: dict[str, Any] | None = None,
    style: str | None = None,
    bw_safe: bool | None = None,
    preset: str = "word_full",
    figsize: tuple[float, float] | str | None = None,
    ax=None,
):
    """Multi-series convergence curves with shaded std/CI bands and direct end-of-line labels.

    Each value in ``series_dict`` may be:
      - 1D array ``y`` (curve only),
      - tuple ``(mean, std)`` (symmetric ``mean +/- std`` band),
      - tuple ``(mean, low, high)`` (explicit lower/upper band), or
      - 2D array ``(n_runs, len(x))`` (auto-computes mean and std across axis 0).
    """
    _maybe_apply_theme(style, bw_safe)
    t = get_active_theme()
    bw = is_bw_safe()

    x_arr = np.asarray(x, dtype=float)
    fig, ax = _resolve_fig_ax(ax, figsize, preset)

    mark_step = max(1, len(x_arr) // 8)
    for idx, (name, raw) in enumerate(series_dict.items()):
        low = high = None
        if isinstance(raw, tuple) and len(raw) == 2:
            mean = np.asarray(raw[0], dtype=float)
            std = np.asarray(raw[1], dtype=float)
            low, high = mean - std, mean + std
        elif isinstance(raw, tuple) and len(raw) == 3:
            mean = np.asarray(raw[0], dtype=float)
            low = np.asarray(raw[1], dtype=float)
            high = np.asarray(raw[2], dtype=float)
        else:
            arr = np.asarray(raw, dtype=float)
            if arr.ndim == 2:
                mean = np.mean(arr, axis=0)
                std = np.std(arr, axis=0)
                low, high = mean - std, mean + std
            else:
                mean = arr

        if smooth_window and smooth_window > 1:
            mean = _moving_average(mean, smooth_window)
            if low is not None and high is not None:
                low = _moving_average(low, smooth_window)
                high = _moving_average(high, smooth_window)

        st = get_series_style(idx, bw_safe=bw)
        line_kw: dict[str, Any] = {
            "label": name,
            "color": st["color"],
            "linestyle": st["linestyle"],
            "linewidth": 2.1,
            "zorder": 4,
        }
        if bw:
            line_kw["marker"] = st["marker"]
            line_kw["markevery"] = mark_step
            line_kw["markersize"] = 4.8

        ax.plot(x_arr, mean, **line_kw)
        if low is not None and high is not None:
            ax.fill_between(
                x_arr, low, high,
                color=st["color"],
                alpha=0.10 if bw else band_alpha,
                linewidth=0,
                zorder=2,
            )

    if threshold is not None:
        if isinstance(threshold, (tuple, list)) and len(threshold) == 2:
            add_threshold_band(
                ax, float(threshold[0]), float(threshold[1]),
                label=threshold_label, axis="y",
            )
        else:
            tv = float(threshold)
            tc = t["muted"] if bw else t["highlight"]
            ax.axhline(tv, color=tc, linestyle="--", linewidth=1.1, alpha=0.8, zorder=3)
            if threshold_label:
                ax.text(
                    0.015, tv, f" {threshold_label}",
                    transform=ax.get_yaxis_transform(),
                    ha="left", va="bottom",
                    fontsize=8.3, fontweight="semibold", color=tc,
                )

    style_axes(ax, title=title, subtitle=subtitle, xlabel=xlabel, ylabel=ylabel, grid_axis="y")
    ax.set_xlim(float(x_arr[0]), float(x_arr[-1]))

    if direct_labels:
        label_lines_directly(ax)
    else:
        ax.legend(loc="best", frameon=bool(mpl.rcParams.get("legend.frameon", False)))

    if callout:
        add_callout(
            ax,
            text=callout["text"],
            xy=callout["xy"],
            xytext=callout["xytext"],
            color=callout.get("color"),
            rad=callout.get("rad", 0.2),
        )

    if zoom_inset:
        add_zoom_inset(
            ax,
            xlim=zoom_inset["xlim"],
            ylim=zoom_inset["ylim"],
            bounds=zoom_inset.get("bounds", (0.52, 0.16, 0.42, 0.38)),
            connect=zoom_inset.get("connect", True),
        )

    if source:
        add_source(fig, source)
    return fig, ax


# =============================================================================
# 3. Grouped Bar Chart
# =============================================================================
def grouped_bar(
    categories: Sequence[str],
    groups_dict: Mapping[str, Sequence[float]],
    errors_dict: Mapping[str, Sequence[float]] | None = None,
    horizontal: bool = False,
    ylabel: str | None = None,
    xlabel: str | None = None,
    title: str | None = None,
    subtitle: str | None = None,
    source: str | None = None,
    fmt: str = "{:.1f}",
    show_values: bool = True,
    value_fontsize: float = 8.0,
    sig_pairs: Sequence[tuple[int, int, int, str]] | None = None,
    style: str | None = None,
    bw_safe: bool | None = None,
    preset: str = "word_full",
    figsize: tuple[float, float] | str | None = None,
    ax=None,
):
    """Multi-group comparison bar chart (vertical or horizontal) with B&W hatch safety.

    ``sig_pairs`` (vertical mode): optional list of ``(cat_idx, group_idx_1, group_idx_2, label)``.
    """
    _maybe_apply_theme(style, bw_safe)
    t = get_active_theme()
    bw = is_bw_safe()

    n_cats = len(categories)
    group_names = list(groups_dict.keys())
    n_groups = len(group_names)
    if n_groups == 0 or n_cats == 0:
        raise ValueError("categories and groups_dict must be non-empty.")

    fig, ax = _resolve_fig_ax(ax, figsize, preset)

    total_band = 0.78
    bar_w = total_band / n_groups
    base_pos = np.arange(n_cats, dtype=float)
    offsets = (np.arange(n_groups) - (n_groups - 1) / 2.0) * bar_w

    err_kw = dict(ecolor=t["text"] if bw else t["muted"], elinewidth=0.95, capsize=2.8, capthick=0.9)
    all_max = -np.inf
    all_min = 0.0
    cat_tops = np.full(n_cats, -np.inf)

    for g_idx, g_name in enumerate(group_names):
        vals = np.asarray(groups_dict[g_name], dtype=float)
        errs = (
            np.asarray(errors_dict[g_name], dtype=float)
            if (errors_dict is not None and g_name in errors_dict)
            else None
        )
        st = get_series_style(g_idx, bw_safe=bw)
        centers = base_pos + offsets[g_idx]

        top_v = vals + (errs if errs is not None else 0.0)
        bot_v = vals - (errs if errs is not None else 0.0)
        all_max = max(all_max, float(np.max(top_v)))
        all_min = min(all_min, float(np.min(bot_v)))
        cat_tops = np.maximum(cat_tops, top_v)

        if horizontal:
            bars = ax.barh(
                centers, vals, xerr=errs, height=bar_w * 0.9,
                label=g_name, color=st["color"],
                edgecolor=st["edgecolor"], linewidth=st["linewidth_patch"],
                hatch=st["hatch"], error_kw=err_kw, zorder=3,
            )
            if show_values:
                for i, (b, v) in enumerate(zip(bars, vals)):
                    e = float(errs[i]) if errs is not None else 0.0
                    ax.annotate(
                        fmt.format(v),
                        xy=(v + e, b.get_y() + b.get_height() / 2.0),
                        xytext=(3.5, 0),
                        textcoords="offset points",
                        ha="left", va="center",
                        fontsize=value_fontsize, color=t["muted"],
                    )
        else:
            bars = ax.bar(
                centers, vals, yerr=errs, width=bar_w * 0.9,
                label=g_name, color=st["color"],
                edgecolor=st["edgecolor"], linewidth=st["linewidth_patch"],
                hatch=st["hatch"], error_kw=err_kw, zorder=3,
            )
            if show_values:
                for i, (b, v) in enumerate(zip(bars, vals)):
                    e = float(errs[i]) if errs is not None else 0.0
                    ax.annotate(
                        fmt.format(v),
                        xy=(b.get_x() + b.get_width() / 2.0, v + e),
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha="center", va="bottom",
                        fontsize=value_fontsize, color=t["muted"],
                    )

    span = max(all_max - all_min, 1e-6)
    has_legend_top = n_groups > 1
    t_pad = (38 if subtitle else 26) if has_legend_top else None
    sub_y = 1.095 if (has_legend_top and subtitle) else None

    if horizontal:
        ax.set_yticks(base_pos)
        ax.set_yticklabels(categories)
        ax.invert_yaxis()
        x_low = 0.0 if all_min >= 0 else all_min - 0.08 * span
        ax.set_xlim(x_low, all_max + 0.18 * span)
        style_axes(
            ax, title=title, subtitle=subtitle, xlabel=xlabel or ylabel, ylabel=None,
            grid_axis="x", title_pad=t_pad, subtitle_y=sub_y,
        )
    else:
        ax.set_xticks(base_pos)
        ax.set_xticklabels(categories)
        extra_top = 0.16 + (0.12 * len(sig_pairs) if sig_pairs else 0.0)
        y_low = 0.0 if all_min >= 0 else all_min - 0.08 * span
        ax.set_ylim(y_low, all_max + extra_top * span)
        style_axes(
            ax, title=title, subtitle=subtitle, xlabel=xlabel, ylabel=ylabel,
            grid_axis="y", title_pad=t_pad, subtitle_y=sub_y,
        )

        if sig_pairs:
            per_cat_count: dict[int, int] = {}
            for cat_i, g1, g2, s_lbl in sig_pairs:
                tier = per_cat_count.get(cat_i, 0)
                per_cat_count[cat_i] = tier + 1
                x1 = base_pos[cat_i] + offsets[g1]
                x2 = base_pos[cat_i] + offsets[g2]
                y_pos = float(cat_tops[cat_i]) + (0.09 + 0.105 * tier) * span
                add_sig_bracket(ax, x1, x2, y_pos, label=s_lbl, h=0.024 * span)

    # Editorial horizontal legend cleanly above plot area (zero overlap with bars/brackets)
    if has_legend_top:
        ax.legend(
            loc="lower left",
            bbox_to_anchor=(-0.01, 1.008),
            ncol=min(n_groups, 4),
            frameon=bool(mpl.rcParams.get("legend.frameon", False)),
            handlelength=1.4,
            columnspacing=1.15,
            borderaxespad=0.0,
        )

    if source:
        add_source(fig, source)
    return fig, ax


# =============================================================================
# 4. Confusion / Correlation Heatmap
# =============================================================================
def confusion_heatmap(
    matrix: Sequence[Sequence[float]],
    row_labels: Sequence[str],
    col_labels: Sequence[str] | None = None,
    normalize: bool = True,
    cmap=None,
    xlabel: str = "Predicted",
    ylabel: str = "Actual",
    title: str | None = None,
    subtitle: str | None = None,
    source: str | None = None,
    fmt: str | None = None,
    show_counts: bool = False,
    cbar: bool = True,
    style: str | None = None,
    bw_safe: bool | None = None,
    preset: str = "square",
    figsize: tuple[float, float] | str | None = None,
    ax=None,
):
    """Publication confusion matrix or metric heatmap with auto-contrast cell labels."""
    _maybe_apply_theme(style, bw_safe)
    t = get_active_theme()
    bw = is_bw_safe()

    raw = np.asarray(matrix, dtype=float)
    if col_labels is None:
        col_labels = row_labels

    if normalize:
        row_sums = raw.sum(axis=1, keepdims=True)
        data = np.divide(raw, row_sums, out=np.zeros_like(raw), where=row_sums != 0) * 100.0
        vmin, vmax = 0.0, 100.0
        cell_fmt = fmt or "{:.1f}%"
    else:
        data = raw
        vmin = float(np.nanmin(data))
        vmax = float(np.nanmax(data))
        cell_fmt = fmt or ("{:.0f}" if np.allclose(data, np.round(data)) else "{:.2f}")

    if cmap is None:
        resolved_cmap = plt.get_cmap("Greys") if bw else _make_single_hue_cmap(t["accent"])
    else:
        resolved_cmap = plt.get_cmap(cmap) if isinstance(cmap, str) else cmap

    fig, ax = _resolve_fig_ax(ax, figsize, preset)
    im = ax.imshow(data, cmap=resolved_cmap, vmin=vmin, vmax=vmax, aspect="equal", interpolation="nearest")

    n_rows, n_cols = data.shape
    ax.set_xticks(np.arange(n_cols))
    ax.set_yticks(np.arange(n_rows))
    ax.set_xticklabels(col_labels)
    ax.set_yticklabels(row_labels)

    max_col_len = max((len(str(s)) for s in col_labels), default=0)
    if max_col_len > 6 or n_cols > 5:
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right", rotation_mode="anchor")

    # Crisp white cell separators
    ax.set_xticks(np.arange(-0.5, n_cols, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n_rows, 1), minor=True)
    ax.grid(which="minor", color=t["bg"], linestyle="-", linewidth=1.6)
    ax.grid(which="major", visible=False)
    ax.tick_params(which="minor", bottom=False, left=False)

    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color(t["grid"])
        spine.set_linewidth(0.8)

    # Contrast-aware cell text (relative luminance check)
    norm = mcolors.Normalize(vmin=vmin, vmax=vmax if vmax > vmin else vmin + 1.0)
    font_sz = 9.0 if max(n_rows, n_cols) <= 6 else 7.8
    for r in range(n_rows):
        for c in range(n_cols):
            val = float(data[r, c])
            rgba = resolved_cmap(norm(val))
            lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
            txt_color = "#FFFFFF" if lum < 0.52 else "#0F172A"
            text_str = cell_fmt.format(val)
            if normalize and show_counts:
                text_str = f"{text_str}\n({int(round(raw[r, c]))})"
            ax.text(
                c, r, text_str,
                ha="center", va="center",
                fontsize=font_sz,
                fontweight="semibold" if r == c else "normal",
                color=txt_color,
            )

    style_axes(ax, title=title, subtitle=subtitle, xlabel=xlabel, ylabel=ylabel, grid_axis=None)
    # Restore subtle frame for heatmap
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color(t["grid"])
        spine.set_linewidth(0.8)

    if cbar:
        cb = fig.colorbar(im, ax=ax, fraction=0.044, pad=0.035)
        cb.outline.set_edgecolor(t["grid"])
        cb.outline.set_linewidth(0.7)
        cb.ax.tick_params(labelsize=8.5, colors=t["muted"])
        if normalize:
            cb.set_label("Proportion (%)", fontsize=9.0, color=t["muted"])

    if source:
        add_source(fig, source)
    return fig, ax


# =============================================================================
# 5. Radar Profile (Multi-Dimensional Capability Chart)
# =============================================================================
def radar_profile(
    metrics: Sequence[str],
    models_dict: Mapping[str, Sequence[float]],
    value_range: tuple[float, float] = (0.0, 100.0),
    title: str | None = None,
    subtitle: str | None = None,
    source: str | None = None,
    fill_alpha: float = 0.13,
    show_grid_labels: bool = True,
    highlight_key: str | None = None,
    style: str | None = None,
    bw_safe: bool | None = None,
    preset: str = "square",
    figsize: tuple[float, float] | str | None = None,
    ax=None,
):
    """Multi-dimensional capability radar profile on polar axes."""
    _maybe_apply_theme(style, bw_safe)
    t = get_active_theme()
    bw = is_bw_safe()

    n_vars = len(metrics)
    if n_vars < 3:
        raise ValueError("radar_profile requires at least 3 metrics.")

    fig, ax = _resolve_fig_ax(ax, figsize, preset, polar=True)
    ax.set_facecolor(t["axes_bg"])

    angles = np.linspace(0, 2 * np.pi, n_vars, endpoint=False).tolist()
    angles_closed = angles + [angles[0]]

    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)

    vmin, vmax = float(value_range[0]), float(value_range[1])
    ax.set_ylim(vmin, vmax)

    rings = np.linspace(vmin, vmax, 5)[1:]
    ax.set_yticks(rings)
    if show_grid_labels:
        ring_labels = [f"{r:.0f}" if np.isclose(r, round(r)) else f"{r:.1f}" for r in rings]
        ax.set_yticklabels(ring_labels, fontsize=7.8, color=t["muted"])
    else:
        ax.set_yticklabels([])
    ax.set_rlabel_position(180 / n_vars)

    ax.set_xticks(angles)
    ax.set_xticklabels(metrics, fontsize=9.6, fontweight="medium", color=t["text"])
    ax.tick_params(axis="x", pad=12)

    ax.grid(True, linestyle="--", linewidth=0.7, color=t["grid"], alpha=0.8)
    ax.spines["polar"].set_color(t["grid"])
    ax.spines["polar"].set_linewidth(0.9)

    model_names = list(models_dict.keys())
    for idx, name in enumerate(model_names):
        vals = list(np.asarray(models_dict[name], dtype=float))
        vals_closed = vals + [vals[0]]
        st = get_series_style(idx, bw_safe=bw)
        is_hi = highlight_key is not None and name == highlight_key

        lw = 2.5 if is_hi else 1.85
        alpha_f = (fill_alpha * 1.35) if is_hi else (0.06 if bw else fill_alpha)
        ax.plot(
            angles_closed,
            vals_closed,
            label=name,
            color=st["color"],
            linestyle=st["linestyle"],
            linewidth=lw,
            marker=st["marker"],
            markersize=5.2 if is_hi else 4.2,
            zorder=5 if is_hi else 3,
        )
        ax.fill(
            angles_closed,
            vals_closed,
            color=st["color"],
            alpha=alpha_f,
            zorder=2,
        )

    if title and not is_paper_strict():
        if subtitle:
            ax.text(
                0.5, 1.22, title,
                transform=ax.transAxes,
                ha="center", va="bottom",
                fontsize=12.8, fontweight="bold", color=t["text"],
            )
            ax.text(
                0.5, 1.145, subtitle,
                transform=ax.transAxes,
                ha="center", va="bottom",
                fontsize=9.1, color=t["muted"],
            )
        else:
            ax.text(
                0.5, 1.15, title,
                transform=ax.transAxes,
                ha="center", va="bottom",
                fontsize=12.8, fontweight="bold", color=t["text"],
            )

    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.145),
        ncol=min(len(model_names), 4),
        frameon=False,
        handlelength=1.8,
        columnspacing=1.2,
    )

    if source:
        add_source(fig, source)
    return fig, ax


# =============================================================================
# 6. Pareto Frontier Scatter Plot
# =============================================================================
def _compute_pareto_indices(
    x: np.ndarray,
    y: np.ndarray,
    higher_x_better: bool,
    higher_y_better: bool,
) -> list[int]:
    """Return indices of non-dominated Pareto-optimal points sorted along x."""
    sx = x if higher_x_better else -x
    sy = y if higher_y_better else -y
    n = len(x)
    keep = []
    for i in range(n):
        dominated = False
        for j in range(n):
            if i == j:
                continue
            if sx[j] >= sx[i] and sy[j] >= sy[i] and (sx[j] > sx[i] or sy[j] > sy[i]):
                dominated = True
                break
        if not dominated:
            keep.append(i)
    keep.sort(key=lambda idx: x[idx])
    return keep


def pareto_scatter(
    x: Sequence[float],
    y: Sequence[float],
    labels: Sequence[str],
    highlight_indices: Sequence[int] | None = None,
    higher_x_better: bool = False,
    higher_y_better: bool = True,
    xlabel: str = "Latency / Cost",
    ylabel: str = "Performance",
    title: str | None = None,
    subtitle: str | None = None,
    source: str | None = None,
    sizes: Sequence[float] | None = None,
    show_frontier: bool = True,
    annotate_all: bool = True,
    style: str | None = None,
    bw_safe: bool | None = None,
    preset: str = "word_full",
    figsize: tuple[float, float] | str | None = None,
    ax=None,
):
    """Efficiency-vs-quality trade-off scatter with auto-computed Pareto frontier."""
    _maybe_apply_theme(style, bw_safe)
    t = get_active_theme()
    bw = is_bw_safe()

    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    n = len(x_arr)
    s_arr = np.asarray(sizes, dtype=float) if sizes is not None else np.full(n, 62.0)

    pareto_idx = _compute_pareto_indices(x_arr, y_arr, higher_x_better, higher_y_better)
    pareto_set = set(pareto_idx)

    if highlight_indices is None:
        hi_set = set(pareto_idx)
    else:
        hi_set = {(i if i >= 0 else n + i) for i in highlight_indices}

    fig, ax = _resolve_fig_ax(ax, figsize, preset)

    # Pareto frontier line
    if show_frontier and len(pareto_idx) >= 2:
        f_col = "#222222" if bw else t["accent"]
        ax.plot(
            x_arr[pareto_idx],
            y_arr[pareto_idx],
            color=f_col,
            linestyle="--",
            linewidth=1.4,
            alpha=0.75,
            zorder=2,
            label="Pareto Frontier",
        )

    # Plot non-highlighted vs highlighted points
    muted_pt = "#8A8A8A" if bw else "#94A3B8"
    hi_pt = "#111111" if bw else t["highlight"]
    par_pt = "#333333" if bw else t["accent"]

    for i in range(n):
        is_hi = i in hi_set
        is_par = i in pareto_set
        if is_hi:
            col = hi_pt if (highlight_indices is not None) else par_pt
            marker = "D" if (highlight_indices is not None) else "o"
            sz = float(s_arr[i]) * 1.35
            ec = "#111111" if bw else t["bg"]
            lw = 1.1
            z = 5
        elif is_par:
            col = par_pt
            marker = "s" if bw else "o"
            sz = float(s_arr[i]) * 1.1
            ec = "#111111" if bw else t["bg"]
            lw = 0.9
            z = 4
        else:
            col = muted_pt
            marker = MARKERS[(i % (len(MARKERS) - 2)) + 2] if bw else "o"
            sz = float(s_arr[i]) * 0.9
            ec = "#222222" if bw else t["bg"]
            lw = 0.8
            z = 3

        ax.scatter(
            x_arr[i], y_arr[i],
            s=sz, color=col, marker=marker,
            edgecolors=ec, linewidths=lw, zorder=z,
        )

    # Add generous margins so labels never clip
    x_span = max(float(np.max(x_arr) - np.min(x_arr)), 1e-6)
    y_span = max(float(np.max(y_arr) - np.min(y_arr)), 1e-6)
    ax.set_xlim(float(np.min(x_arr)) - 0.12 * x_span, float(np.max(x_arr)) + 0.18 * x_span)
    ax.set_ylim(float(np.min(y_arr)) - 0.12 * y_span, float(np.max(y_arr)) + 0.16 * y_span)

    # Deterministic greedy label placement avoiding both other labels AND other dots
    candidates = [
        (7, 7, "left", "bottom"),
        (-7, 7, "right", "bottom"),
        (7, -9, "left", "top"),
        (-7, -9, "right", "top"),
        (0, 11, "center", "bottom"),
        (0, -12, "center", "top"),
    ]
    all_pts_norm = [
        ((x_arr[k] - np.min(x_arr)) / x_span, (y_arr[k] - np.min(y_arr)) / y_span)
        for k in range(n)
    ]
    placed_norm: list[tuple[float, float]] = []
    # Prioritize highlighted / pareto points first
    order = sorted(range(n), key=lambda idx: (0 if idx in hi_set else 1, -y_arr[idx]))
    for i in order:
        if not annotate_all and i not in hi_set and i not in pareto_set:
            continue
        nx, ny = all_pts_norm[i]
        best_cand = candidates[0]
        best_score = -1e9
        for dx, dy, ha, va in candidates:
            # Estimate approximate label center in normalized plot space
            shift_x = 0.055 if ha == "left" else (-0.055 if ha == "right" else 0.0)
            shift_y = 0.032 if va == "bottom" else (-0.032 if va == "top" else 0.0)
            cx = nx + dx * 0.004 + shift_x
            cy = ny + dy * 0.005 + shift_y
            min_lbl_d = min(
                (np.hypot(cx - px, (cy - py) * 1.45) for px, py in placed_norm),
                default=1.0,
            )
            min_pt_d = min(
                (
                    np.hypot(cx - ptx, (cy - pty) * 1.45)
                    for k, (ptx, pty) in enumerate(all_pts_norm)
                    if k != i
                ),
                default=1.0,
            )
            edge_pen = 0.0
            if cx > 1.05 or cx < -0.06 or cy > 1.04 or cy < -0.05:
                edge_pen = -0.25
            score = min(min_lbl_d, min_pt_d * 1.25) + 0.25 * min_lbl_d + edge_pen
            if score > best_score:
                best_score = score
                best_cand = (dx, dy, ha, va)

        dx, dy, ha, va = best_cand
        shift_x = 0.055 if ha == "left" else (-0.055 if ha == "right" else 0.0)
        shift_y = 0.032 if va == "bottom" else (-0.032 if va == "top" else 0.0)
        placed_norm.append((nx + dx * 0.004 + shift_x, ny + dy * 0.005 + shift_y))
        is_hi = i in hi_set
        ax.annotate(
            str(labels[i]),
            xy=(x_arr[i], y_arr[i]),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha, va=va,
            fontsize=8.6,
            fontweight="bold" if is_hi else "normal",
            color=t["text"] if is_hi else t["muted"],
            bbox=dict(boxstyle="round,pad=0.12", facecolor=t["bg"], edgecolor="none", alpha=0.72) if is_hi else None,
            zorder=6,
        )

    # Subtle optimality direction badge
    x_dir = "→ Higher" if higher_x_better else "← Lower"
    y_dir = "↑ Higher" if higher_y_better else "↓ Lower"
    corner_x = 0.98 if higher_x_better else 0.02
    corner_y = 0.97 if higher_y_better else 0.04
    ax.text(
        corner_x, corner_y,
        f"Optimal ({x_dir}, {y_dir})",
        transform=ax.transAxes,
        ha="right" if higher_x_better else "left",
        va="top" if higher_y_better else "bottom",
        fontsize=8.0,
        color=t["muted"],
        bbox=dict(boxstyle="round,pad=0.24", facecolor=t["bg"], edgecolor=t["grid"], linewidth=0.7, alpha=0.88),
        zorder=5,
    )

    style_axes(ax, title=title, subtitle=subtitle, xlabel=xlabel, ylabel=ylabel, grid_axis="both")
    if source:
        add_source(fig, source)
    return fig, ax


# =============================================================================
# 7. Distribution Compare (Violin + Box + Jittered Points + Mean Diamond)
# =============================================================================
def distribution_compare(
    groups_dict: Mapping[str, Sequence[float]],
    kind: str = "violin_box",
    ylabel: str = "Value",
    xlabel: str | None = None,
    title: str | None = None,
    subtitle: str | None = None,
    source: str | None = None,
    show_mean: bool = True,
    show_points: bool = True,
    sig_pairs: Sequence[tuple[int, int, str]] | None = None,
    seed: int = 42,
    style: str | None = None,
    bw_safe: bool | None = None,
    preset: str = "word_full",
    figsize: tuple[float, float] | str | None = None,
    ax=None,
):
    """Publication statistical distribution comparison (violin_box / box / violin)."""
    if kind not in ("violin_box", "box", "violin"):
        raise ValueError("kind must be one of 'violin_box', 'box', or 'violin'.")

    _maybe_apply_theme(style, bw_safe)
    t = get_active_theme()
    bw = is_bw_safe()

    names = list(groups_dict.keys())
    arrays = [np.asarray(groups_dict[k], dtype=float) for k in names]
    arrays = [a[np.isfinite(a)] for a in arrays]
    n = len(names)
    positions = np.arange(n, dtype=float)

    fig, ax = _resolve_fig_ax(ax, figsize, preset)
    rng = np.random.default_rng(seed)

    # Violin layer
    if kind in ("violin_box", "violin"):
        vp = ax.violinplot(
            arrays,
            positions=positions,
            widths=0.58,
            showmeans=False,
            showmedians=False,
            showextrema=False,
        )
        for idx, body in enumerate(vp["bodies"]):
            st = get_series_style(idx, bw_safe=bw)
            body.set_facecolor(st["color"])
            body.set_edgecolor("#111111" if bw else st["color"])
            body.set_linewidth(0.9 if bw else 0.8)
            body.set_alpha(0.22 if bw else 0.24)
            body.set_zorder(2)

    # Box / IQR layer
    if kind in ("violin_box", "box"):
        box_w = 0.16 if kind == "violin_box" else 0.42
        bp = ax.boxplot(
            arrays,
            positions=positions,
            widths=box_w,
            patch_artist=True,
            showfliers=False,
            zorder=4,
            boxprops=dict(linewidth=1.0),
            whiskerprops=dict(color=t["muted"], linewidth=1.0),
            capprops=dict(color=t["muted"], linewidth=1.0),
            medianprops=dict(color=t["text"], linewidth=1.7),
        )
        for idx, patch in enumerate(bp["boxes"]):
            st = get_series_style(idx, bw_safe=bw)
            if kind == "violin_box":
                patch.set_facecolor(t["bg"])
                patch.set_edgecolor(st["color"] if not bw else "#111111")
            else:
                patch.set_facecolor(st["color"])
                patch.set_alpha(0.32 if not bw else 0.42)
                patch.set_edgecolor("#111111" if bw else st["color"])
                if bw and st["hatch"]:
                    patch.set_hatch(st["hatch"])

    # Jittered raw observations
    if show_points:
        jitter_w = 0.085 if kind == "violin_box" else 0.11
        for idx, arr in enumerate(arrays):
            st = get_series_style(idx, bw_safe=bw)
            xj = positions[idx] + rng.uniform(-jitter_w, jitter_w, size=len(arr))
            ax.scatter(
                xj, arr,
                s=16,
                color=st["color"],
                alpha=0.55 if not bw else 0.6,
                edgecolors=t["bg"],
                linewidths=0.35,
                zorder=3,
            )

    # Mean diamond marker
    if show_mean:
        for idx, arr in enumerate(arrays):
            m = float(np.mean(arr))
            ax.scatter(
                positions[idx], m,
                marker="D",
                s=44,
                color=t["bg"],
                edgecolors=t["text"],
                linewidths=1.35,
                zorder=6,
                label="Mean" if idx == 0 else None,
            )

    ax.set_xticks(positions)
    ax.set_xticklabels(names)
    style_axes(ax, title=title, subtitle=subtitle, xlabel=xlabel, ylabel=ylabel, grid_axis="y")

    all_vals = np.concatenate(arrays)
    ymax = float(np.max(all_vals))
    ymin = float(np.min(all_vals))
    span = max(ymax - ymin, 1e-6)
    ax.set_ylim(ymin - 0.08 * span, ymax + (0.14 + (0.12 * len(sig_pairs) if sig_pairs else 0.0)) * span)

    if sig_pairs:
        base_y = ymax + 0.06 * span
        step_y = 0.095 * span
        for k, (i1, i2, s_lbl) in enumerate(sig_pairs):
            add_sig_bracket(ax, float(i1), float(i2), base_y + k * step_y, label=s_lbl, h=0.026 * span)

    if show_mean:
        ax.legend(loc="upper right", frameon=bool(mpl.rcParams.get("legend.frameon", False)), fontsize=8.4)

    if source:
        add_source(fig, source)
    return fig, ax


# =============================================================================
# 8. Telemetry Dual (Sensor / IoT Time-Series with Safe Band & Anomaly Spans)
# =============================================================================
def telemetry_dual(
    t: Sequence[float],
    primary: Sequence[float] | Mapping[str, Sequence[float]],
    secondary: Sequence[float] | Mapping[str, Sequence[float]] | None = None,
    safe_band: tuple[float, float] | None = None,
    anomaly_spans: Sequence[tuple] | None = None,
    xlabel: str = "Time",
    primary_label: str = "Primary",
    secondary_label: str = "Secondary",
    safe_band_label: str = "Safe Band",
    title: str | None = None,
    subtitle: str | None = None,
    source: str | None = None,
    secondary_mode: str = "twin",
    style: str | None = None,
    bw_safe: bool | None = None,
    preset: str = "word_full",
    figsize: tuple[float, float] | str | None = None,
    ax=None,
):
    """Sensor / IoT telemetry time-series with compliance safe band & anomaly shading.

    Parameters
    ----------
    primary : 1D sequence or dict[str, sequence]
        Primary channel(s) plotted on the primary axis.
    secondary : 1D sequence or dict[str, sequence], optional
        Optional secondary channel(s) plotted on either a twin right y-axis
        (``secondary_mode="twin"``) or a stacked lower subplot (``secondary_mode="stacked"``).
    safe_band : (low, high), optional
        Compliance / safe operating band shaded on the primary axis.
    anomaly_spans : list of (t_start, t_end) or (t_start, t_end, label), optional
        Vertical anomaly windows highlighted across the timeline.
    """
    _maybe_apply_theme(style, bw_safe)
    theme = get_active_theme()
    bw = is_bw_safe()

    t_arr = np.asarray(t, dtype=float)
    prim_map = dict(primary) if isinstance(primary, Mapping) else {primary_label: primary}
    sec_map = (
        (dict(secondary) if isinstance(secondary, Mapping) else {secondary_label: secondary})
        if secondary is not None
        else None
    )

    if sec_map is not None and secondary_mode == "stacked" and ax is None:
        size = get_figsize(preset) if figsize is None else (
            get_figsize(figsize) if isinstance(figsize, str) else figsize
        )
        fig, (ax1, ax2) = plt.subplots(
            2, 1, figsize=(size[0], size[1] * 1.25),
            sharex=True, gridspec_kw={"height_ratios": [1.25, 1.0], "hspace": 0.14},
        )
    else:
        fig, ax1 = _resolve_fig_ax(ax, figsize, preset)
        ax2 = ax1.twinx() if sec_map is not None else None

    is_twin = ax2 is not None and secondary_mode != "stacked"
    pill_ax = ax2 if is_twin else ax1

    # Safe compliance band on primary axis (pills placed on top axes in twin mode)
    if safe_band is not None:
        sb_low, sb_high = float(safe_band[0]), float(safe_band[1])
        add_threshold_band(
            ax1, sb_low, sb_high,
            label=None if is_twin else safe_band_label,
            axis="y",
        )
        if is_twin and safe_band_label:
            sb_color = "#888888" if bw else "#0F766E"
            pill_ax.text(
                0.985,
                (sb_low + sb_high) / 2.0,
                safe_band_label,
                transform=ax1.get_yaxis_transform(),
                ha="right",
                va="center",
                fontsize=8.4,
                fontweight="semibold",
                color=theme["text"] if bw else sb_color,
                bbox=dict(
                    boxstyle="round,pad=0.22",
                    facecolor=theme["bg"],
                    edgecolor=sb_color,
                    linewidth=0.7,
                    alpha=0.94,
                ),
                zorder=10,
            )

    # Anomaly shading spans
    anom_color = "#555555" if bw else "#DC2626"
    if anomaly_spans:
        target_axes = [ax1, ax2] if (ax2 is not None and secondary_mode == "stacked") else [ax1]
        for idx, sp in enumerate(anomaly_spans):
            ts, te = float(sp[0]), float(sp[1])
            lbl = str(sp[2]) if len(sp) >= 3 else (f"Anomaly {idx + 1}" if idx == 0 else None)
            for target_ax in target_axes:
                target_ax.axvspan(
                    ts, te,
                    facecolor=anom_color,
                    edgecolor=anom_color if bw else "none",
                    hatch="\\\\\\" if bw else None,
                    alpha=0.14 if not bw else 0.16,
                    zorder=1,
                )
            if lbl:
                pill_ax.text(
                    (ts + te) / 2.0, 0.96, lbl,
                    transform=ax1.get_xaxis_transform(),
                    ha="center", va="top",
                    fontsize=8.0, fontweight="semibold",
                    color=theme["text"] if bw else anom_color,
                    bbox=dict(
                        boxstyle="round,pad=0.2",
                        facecolor=theme["bg"],
                        edgecolor=anom_color,
                        linewidth=0.75,
                        alpha=0.94,
                    ),
                    zorder=10,
                )

    # Plot primary channel(s)
    handles = []
    mark_step = max(1, len(t_arr) // 10)
    for i, (ch_name, ch_vals) in enumerate(prim_map.items()):
        st = get_series_style(i, bw_safe=bw)
        kw: dict[str, Any] = dict(
            label=ch_name, color=st["color"], linestyle=st["linestyle"], linewidth=2.0, zorder=4
        )
        if bw:
            kw.update(marker=st["marker"], markevery=mark_step, markersize=4.2)
        (ln,) = ax1.plot(t_arr, np.asarray(ch_vals, dtype=float), **kw)
        handles.append(ln)

    prim_color = get_series_style(0, bw_safe=bw)["color"]
    has_top_legend = (ax2 is not None and secondary_mode != "stacked") or (ax2 is None and len(handles) > 1)
    t_pad = (38 if subtitle else 26) if has_top_legend else None
    sub_y = 1.095 if (has_top_legend and subtitle) else None

    style_axes(
        ax1,
        title=title,
        subtitle=subtitle,
        xlabel=None if (ax2 is not None and secondary_mode == "stacked") else xlabel,
        ylabel=primary_label,
        grid_axis="y",
        title_pad=t_pad,
        subtitle_y=sub_y,
    )
    ax1.set_xlim(float(t_arr[0]), float(t_arr[-1]))
    # Reserve clean top headroom so anomaly badges never overlap data spikes
    y1_lo, y1_hi = ax1.get_ylim()
    if anomaly_spans:
        ax1.set_ylim(y1_lo, y1_hi + 0.18 * max(y1_hi - y1_lo, 1e-6))

    if ax2 is not None and sec_map is not None:
        sec_offset = len(prim_map)
        sec_handles = []
        for j, (ch_name, ch_vals) in enumerate(sec_map.items()):
            st = get_series_style(sec_offset + j, bw_safe=bw, cycle_linestyles=True)
            kw = dict(
                label=ch_name,
                color=st["color"],
                linestyle="--" if (not bw and j == 0 and secondary_mode == "twin") else st["linestyle"],
                linewidth=1.8,
                zorder=4,
            )
            if bw:
                kw.update(marker=st["marker"], markevery=mark_step, markersize=4.2)
            (ln,) = ax2.plot(t_arr, np.asarray(ch_vals, dtype=float), **kw)
            sec_handles.append(ln)

        sec_color = get_series_style(sec_offset, bw_safe=bw)["color"]
        if secondary_mode == "stacked":
            style_axes(ax2, xlabel=xlabel, ylabel=secondary_label, grid_axis="y")
            leg_frame = bool(mpl.rcParams.get("legend.frameon", False))
            ax1.legend(loc="upper left", frameon=leg_frame, ncol=min(len(handles), 3))
            ax2.legend(loc="upper left", frameon=leg_frame, ncol=min(len(sec_handles), 3))
        else:
            y2_lo, y2_hi = ax2.get_ylim()
            if anomaly_spans:
                ax2.set_ylim(y2_lo, y2_hi + 0.18 * max(y2_hi - y2_lo, 1e-6))
            ax2.spines["top"].set_visible(False)
            ax2.spines["left"].set_visible(False)
            ax2.spines["right"].set_visible(True)
            ax2.spines["right"].set_color(sec_color if not bw else theme["spine"])
            ax2.set_ylabel(secondary_label, labelpad=8, color=sec_color if not bw else theme["text"])
            ax2.tick_params(axis="y", colors=sec_color if not bw else theme["muted"], length=3.5, width=0.8)
            ax2.grid(False)
            ax1.yaxis.label.set_color(prim_color if not bw else theme["text"])
            all_h = handles + sec_handles
            ax1.legend(
                all_h, [h.get_label() for h in all_h],
                loc="lower left",
                bbox_to_anchor=(-0.01, 1.008),
                frameon=bool(mpl.rcParams.get("legend.frameon", False)),
                ncol=min(len(all_h), 4),
                borderaxespad=0.0,
            )
    else:
        if len(handles) > 1:
            ax1.legend(
                loc="lower left",
                bbox_to_anchor=(-0.01, 1.008),
                frameon=bool(mpl.rcParams.get("legend.frameon", False)),
                ncol=min(len(handles), 4),
                borderaxespad=0.0,
            )

    if source:
        add_source(fig, source)

    return (fig, (ax1, ax2)) if ax2 is not None else (fig, ax1)
