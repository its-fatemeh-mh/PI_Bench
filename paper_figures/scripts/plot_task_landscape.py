"""
Figure (paper Fig. 3, task_landscape): landscape of personal-health LLM benchmark task structures (showing which categories were observed in each benchmark).

Reads the task counts per benchmark (data/task_count.csv) and renders one
two-panel figure:

  Panel A  Horizontal bars on a log10 x-axis: share of analyzed task examples
           per task structure. Computed ONLY from benchmarks whose complete
           task-level distributions were published (PHIA, HealthBench,
           LifeAgentBench, CGM Speak, PerQA, LLM-CGM). DM-Bench and PHA are
           excluded. 
  Panel B  Presence/absence dot matrix over ALL eight benchmarks, sharing Panel
           A's rows. Cells marked "unknown" in the sheet (PHA) count as
           observed: the task structure was present, only its count was never
           reported.

Nothing is hard-coded: every count, sum and percentage is derived from the CSV.

Bar labels carry the percentage and the underlying example count; --pct-only
drops the counts for a leaner variant.

Usage:
    conda activate pi-visual
    python scripts/plot_task_landscape.py              # -> task_landscape.*
    python scripts/plot_task_landscape.py --pct-only   # -> task_landscape_pct.*
    python scripts/plot_task_landscape.py --scale all  # -> task_landscape_{log,sqrt,linear}.*
Outputs:
    figures/<stem>.pdf   (vector, for \\includegraphics)
    figures/<stem>.png   (400 dpi preview)
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.transforms
import numpy as np

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "task_count.csv"
OUT_DIR = ROOT / "figures"
DEFAULT_STEM = "task_landscape"

# The six task structures, in the sheet's conceptual order.
TASK_COLUMNS = [
    "Behavior Metric Variation",
    "Correlation",
    "Comparison",
    "Preparation and Setup",
    "Personal Data Grounded Advice",
    "Data Quality",
]

# Row labels shown in the figure, where they differ from the sheet's column name.
# Row labels as they should read in the figure; keys are the sheet's column
# headers, so a re-export of task_count.csv keeps working unchanged.
DISPLAY_NAMES = {
    "Behavior Metric Variation": "Behavior Variations",
    "Personal Data Grounded Advice": "Advice Grounded in Personal Data",
}

# Column order for the coverage matrix (Panel B).
# Alphabetical (case-insensitive), matching the column order of the mapping
# matrices in plot_mapping.py so a reader can scan across all four figures.
BENCHMARK_ORDER = [
    "CGM Speak",
    "DM-Bench",
    "HealthBench",
    "LifeAgentBench",
    "LLM-CGM",
    "PerQA",
    "PHA",
    "PHIA",
]

# Benchmarks whose complete task-level distributions were not published; they
# appear in Panel B only.
EXCLUDED_FROM_DISTRIBUTION = {"DM-Bench", "PHA"}

# Cell states drawn in Panel B.
OBSERVED, ABSENT = "observed", "absent"
# Sentinel for non-numeric sheet cells ("unknown"): the structure is present,
# only its example count was never reported, so it is drawn as observed.
UNKNOWN = "unknown"

# --- Palette: one restrained accent, dark-gray ink, recessive everything else.
ACCENT = "#3B6CA8"
INK = "#1A1A1A"
INK_SOFT = "#4A4A4A"
OPEN_EDGE = "#9AA0A6"
GRID = "#E4E6E8"
SURFACE = "white"

# --- Type sizes (pt), tuned to stay legible at 1.5-column reproduction.
FS_LABEL = 7.4
FS_TICK = 7.0
FS_VALUE = 7.0
FS_NOTE = 6.2

# --- Panel A x-axis. "log" compresses hardest; "sqrt" keeps small shares visible
# while still taming the 87% bar; "linear" is the honest-but-dominated view.
# Per scale: (axis floor, headroom for value labels, tick positions).
SCALES = {
    "log": (0.01, 400.0, [0.01, 0.1, 1, 10, 100]),
    "sqrt": (0.0, 160.0, [0, 1, 5, 10, 25, 50, 100]),
    "linear": (0.0, 150.0, [0, 25, 50, 75, 100]),
}
DEFAULT_SCALE = "linear"
# Gap between a bar end and its label, in axis-transformed units.
LABEL_GAP = {"sqrt": 0.35, "linear": 2.0}


# --------------------------------------------------------------------------- #
# Data
# --------------------------------------------------------------------------- #


def parse_cell(raw):
    """Return an int, or the string 'unknown' for non-numeric/blank cells."""
    text = (raw or "").strip()
    if not text:
        return UNKNOWN
    try:
        return int(float(text.replace(",", "")))
    except ValueError:
        return UNKNOWN


def read_task_count(path):
    """Read task_count.csv -> {benchmark: {task: int | 'unknown'}}, in file order."""
    table = {}
    with open(path, newline="", encoding="utf-8-sig") as handle:
        # Skip blank lines (exports sometimes start with one) before the header.
        lines = (line for line in handle if line.strip())
        for row in csv.DictReader(lines):
            name = (row.get("Benchmark") or "").strip()
            if not name or name.lower() == "total":  # never treat Total as a benchmark
                continue
            table[name] = {task: parse_cell(row.get(task)) for task in TASK_COLUMNS}
    return table


def distribution(table):
    """Summed example counts per task structure over the analyzed benchmarks."""
    analyzed = [b for b in table if b not in EXCLUDED_FROM_DISTRIBUTION]
    counts = {
        task: sum(
            table[b][task] for b in analyzed if isinstance(table[b][task], int)
        )
        for task in TASK_COLUMNS
    }
    return counts, analyzed


def coverage(table):
    """Per-cell state: >0 -> observed, 0 -> absent, 'unknown' -> observed.

    An "unknown" cell means the benchmark exercises the task structure but never
    published how many examples it contains; it is presence, not absence.
    """
    states = {}
    for bench, tasks in table.items():
        for task, value in tasks.items():
            present = value == UNKNOWN or value > 0
            states[(bench, task)] = OBSERVED if present else ABSENT
    return states


# --------------------------------------------------------------------------- #
# Figure
# --------------------------------------------------------------------------- #


def style():
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": INK_SOFT,
            "ytick.color": INK,
            "axes.edgecolor": "#9AA0A6",
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "pdf.fonttype": 42,  # embed TrueType, not Type 3 (ACM requirement)
            "ps.fonttype": 42,
            "axes.linewidth": 0.6,
            "xtick.major.width": 0.6,
            "ytick.major.width": 0.6,
            "xtick.major.size": 2.5,
        }
    )


def fmt_pct(pct):
    """One decimal, but never render a present-but-tiny share as a flat 0.0%."""
    return "<0.1" if 0 < pct < 0.05 else f"{pct:.1f}"


def label_x(pct, scale, inside=False):
    """Data-space x for a bar's value label, just outside (or inside) the bar end."""
    if scale == "log":
        return pct / 1.15 if inside else pct * 1.28
    sign = -1 if inside else 1
    if scale == "sqrt":
        return max(np.sqrt(pct) + sign * LABEL_GAP[scale], 0) ** 2
    return pct + sign * LABEL_GAP[scale]


def place_value_labels(fig, ax, labels, scale):
    """Flip any end-of-bar label that overruns the axes to sit inside its bar."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    right_edge = ax.get_window_extent().x1
    for text, pct in labels:
        if text.get_window_extent(renderer).x1 > right_edge:
            text.set_x(label_x(pct, scale, inside=True))
            text.set_ha("right")
            text.set_color(SURFACE)


def build(counts, states, analyzed, out_dir, stem, pct_only=False,
          scale=DEFAULT_SCALE):
    pct_floor, pct_ceil, pct_ticks = SCALES[scale]
    # Rows sorted largest -> smallest.
    rows = sorted(TASK_COLUMNS, key=lambda t: counts[t], reverse=True)
    grand_total = sum(counts.values())
    pcts = {t: 100.0 * counts[t] / grand_total for t in rows}
    y = list(range(len(rows)))

    fig = plt.figure(figsize=(6.9, 2.95))
    grid = fig.add_gridspec(
        nrows=1,
        ncols=2,
        width_ratios=[1.32, 1.0],
        wspace=0.4,  # gutter between panels holds the shared row labels
        left=0.01,
        right=0.985,
        top=0.715,
        bottom=0.205,
    )
    ax_a = fig.add_subplot(grid[0, 0])
    ax_b = fig.add_subplot(grid[0, 1], sharey=ax_a)

    # ---------------------------------------------------------------- Panel A
    if scale == "sqrt":
        ax_a.set_xscale("function", functions=(np.sqrt, np.square))
    else:
        ax_a.set_xscale(scale)
    ax_a.barh(
        y,
        [pcts[t] - pct_floor for t in rows],
        left=pct_floor,  # bars grow from the axis floor (not log(0) = -inf)
        height=0.5,
        color=ACCENT,
        edgecolor="none",
        zorder=3,
    )
    value_labels = []
    for yi, task in zip(y, rows):
        text = ax_a.text(
            label_x(pcts[task], scale),
            yi,
            f"{fmt_pct(pcts[task])}%" if pct_only
            else f"{fmt_pct(pcts[task])}% (N={counts[task]:,})",
            va="center",
            ha="left",
            fontsize=FS_VALUE,
            color=INK,
            zorder=4,
        )
        value_labels.append((text, pcts[task]))

    ax_a.set_xlim(pct_floor, pct_ceil)  # headroom past 100% for the value labels
    ax_a.xaxis.set_major_locator(mticker.FixedLocator(pct_ticks))
    ax_a.xaxis.set_major_formatter(
        mticker.FixedFormatter([f"{t:g}" for t in pct_ticks])
    )
    ax_a.xaxis.set_minor_locator(mticker.NullLocator())
    ax_a.tick_params(axis="x", labelsize=FS_TICK)
    ax_a.set_xlabel(
        "% of task examples in each category"
        + {"log": " in log scale", "sqrt": " (square-root scale)", "linear": ""}[scale],
        fontsize=FS_LABEL,
        labelpad=3,
    )
    ax_a.set_yticks(y)
    # Row labels sit between the panels, on Panel B's axis. The y-axis is shared,
    # so hide Panel A's copy with tick_params rather than by clearing the labels.
    ax_a.tick_params(axis="y", labelleft=False)
    ax_a.set_ylim(len(rows) - 0.5, -0.5)  # first row on top
    ax_a.xaxis.grid(True, which="major", color=GRID, linewidth=0.6, zorder=0)
    ax_a.set_axisbelow(True)
    ax_a.yaxis.grid(False)
    for side in ("top", "right"):
        ax_a.spines[side].set_visible(False)
    ax_a.spines["left"].set_visible(False)
    ax_a.tick_params(axis="y", length=0)
    # The x-axis rule stops at 100%; the rest is label gutter.
    ax_a.spines["bottom"].set_bounds(pct_floor, 100)

    # ---------------------------------------------------------------- Panel B
    x = list(range(len(BENCHMARK_ORDER)))
    marker_size = 42
    for xi, bench in enumerate(BENCHMARK_ORDER):
        for yi, task in enumerate(rows):
            if states[(bench, task)] == OBSERVED:
                ax_b.scatter(xi, yi, s=marker_size, facecolors=ACCENT,
                             edgecolors="none", zorder=3)
            else:
                ax_b.scatter(xi, yi, s=marker_size, facecolors=SURFACE,
                             edgecolors=OPEN_EDGE, linewidths=0.8, zorder=3)

    ax_b.set_xlim(-0.6, len(BENCHMARK_ORDER) - 0.4)
    ax_b.set_xticks(x)
    ax_b.set_xticklabels(
        BENCHMARK_ORDER,
        fontsize=FS_TICK,
        rotation=45,
        ha="left",
        rotation_mode="anchor",
    )
    ax_b.xaxis.set_ticks_position("top")
    ax_b.tick_params(axis="x", length=0, pad=2)
    ax_b.set_yticks(y)
    ax_b.tick_params(axis="y", length=0, labelleft=False)
    # Row labels centred in the gutter: from Panel A's 100% mark to Panel B's
    # left edge, so every label shares one vertical axis.
    fig.canvas.draw()
    a_end = ax_a.transData.transform((100, 0))[0]
    gutter_mid = fig.transFigure.inverted().transform(
        ((a_end + ax_b.get_window_extent().x0) / 2, 0))[0]
    for yi, task in zip(y, rows):
        ax_b.text(gutter_mid, yi, DISPLAY_NAMES.get(task, task), ha="center",
                  va="center_baseline", fontsize=FS_TICK, color=INK,
                  transform=matplotlib.transforms.blended_transform_factory(
                      fig.transFigure, ax_b.transData))
    for side in ("top", "right", "bottom", "left"):
        ax_b.spines[side].set_visible(False)
    # Faint row guides so the eye can track a task structure across columns.
    for yi in y:
        ax_b.plot(
            [x[0] - 0.35, x[-1] + 0.35], [yi, yi],
            color=GRID, linewidth=0.6, zorder=1, solid_capstyle="butt",
        )

    # ---------------------------------------------------------------- Legend
    # Drawn by hand (not ax.legend) so each key is the exact glyph used above.
    key_y = -0.085
    for kx, state, label in [(0.055, OBSERVED, "Observed"),
                             (0.455, ABSENT, "Not observed")]:
        if state == OBSERVED:
            ax_b.scatter(kx, key_y, s=marker_size, facecolors=ACCENT,
                         edgecolors="none",
                         transform=ax_b.transAxes, clip_on=False, zorder=5)
        else:
            ax_b.scatter(kx, key_y, s=marker_size, facecolors=SURFACE,
                         edgecolors=OPEN_EDGE, linewidths=0.8,
                         transform=ax_b.transAxes, clip_on=False, zorder=5)
        ax_b.text(kx + 0.045, key_y, label, ha="left", va="center",
                  fontsize=FS_NOTE, color=INK_SOFT,
                  transform=ax_b.transAxes, clip_on=False, zorder=5)

    place_value_labels(fig, ax_a, value_labels, scale)

    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{stem}.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(out_dir / f"{stem}.png", dpi=400, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    return rows, pcts, grand_total


def main():
    parser = argparse.ArgumentParser(description="Benchmark task-structure landscape.")
    parser.add_argument("--pct-only", action="store_true",
                        help="label bars with the percentage alone, no (N=...)")
    parser.add_argument("--scale", choices=sorted(SCALES) + ["all"], default=DEFAULT_SCALE,
                        help="Panel A x-axis scale; 'all' writes one figure per "
                             "scale as <stem>_<scale> (default: %(default)s)")
    parser.add_argument("--data", type=Path, default=CSV_PATH,
                        help="task count CSV (default: data/task_count.csv)")
    parser.add_argument("--stem", default=None,
                        help="output basename (default: task_landscape[_pct])")
    args = parser.parse_args()
    stem = args.stem or (DEFAULT_STEM + "_pct" if args.pct_only else DEFAULT_STEM)

    table = read_task_count(args.data)
    counts, analyzed = distribution(table)
    states = coverage(table)

    style()
    scales = list(SCALES) if args.scale == "all" else [args.scale]
    for scale in scales:
        out_stem = f"{stem}_{scale}" if args.scale == "all" else stem
        rows, pcts, grand_total = build(counts, states, analyzed, OUT_DIR, out_stem,
                                        pct_only=args.pct_only, scale=scale)

    print(f"Panel A source benchmarks ({len(analyzed)}): {', '.join(analyzed)}")
    print(f"Excluded from Panel A: {', '.join(sorted(EXCLUDED_FROM_DISTRIBUTION))}\n")
    print(f"{'Task structure':<32}{'N':>9}{'%':>9}")
    print("-" * 50)
    for task in rows:
        print(f"{task:<32}{counts[task]:>9,}{pcts[task]:>8.2f}%")
    print("-" * 50)
    print(f"{'Total':<32}{grand_total:>9,}{100.0:>8.2f}%\n")

    print("Panel B coverage matrix (o = observed, . = not observed):")
    header = "".join(f"{b[:11]:>13}" for b in BENCHMARK_ORDER)
    print(f"{'':<32}{header}")
    glyph = {OBSERVED: "o", ABSENT: "."}
    for task in rows:
        cells = "".join(f"{glyph[states[(b, task)]]:>13}" for b in BENCHMARK_ORDER)
        print(f"{task:<32}{cells}")

    for scale in scales:
        out_stem = f"{stem}_{scale}" if args.scale == "all" else stem
        print(f"\nWrote {OUT_DIR / (out_stem + '.pdf')}")
        print(f"Wrote {OUT_DIR / (out_stem + '.png')}")


if __name__ == "__main__":
    main()
