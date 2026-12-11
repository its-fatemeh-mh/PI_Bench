"""
Figure: mapping-dimension coverage across personal-health LLM benchmarks
(paper Fig. 4B scope_mapping, Fig. 5B correlation_mapping, Fig. 6B comparison_mapping).

A standalone dot matrix styled to match Panel B of task_landscape.py exactly:
same accent, same marker size, same type sizes, and - critically - the same
axes geometry, so the two figures sit at identical scale in the paper. The
column pitch and axes width are pinned to Panel B's measured values below.

Three cell states:
    filled circle  the benchmark supports this mapping dimension
    open circle    it does not
    dash           not applicable to this benchmark

Nothing is hard-coded: states are read from data/scope_mapping.csv (default)
or whichever CSV is passed with --data.

Usage:
    conda activate pi-visual
    python scripts/plot_mapping.py     # scope_mapping.csv       (Fig. 4)
    python scripts/plot_mapping.py --data data/correlation_mapping.csv   # (Fig. 5)
    python scripts/plot_mapping.py --data data/comparison_mapping.csv    # (Fig. 6)
Outputs (named after the CSV, unless --stem is given):
    figures/<stem>.pdf   (vector, for \\includegraphics)
    figures/<stem>.png   (400 dpi preview)
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "figures"
DEFAULT_STEM = "scope_mapping"

# Cell states.
SUPPORTED, UNSUPPORTED, NA = "supported", "unsupported", "n/a"

# --- Palette and type: identical to task_landscape.py Panel B.
ACCENT = "#3B6CA8"
INK = "#1A1A1A"
INK_SOFT = "#4A4A4A"
OPEN_EDGE = "#9AA0A6"
GRID = "#E4E6E8"
SURFACE = "white"

FS_TICK = 7.0
FS_NOTE = 6.2
MARKER_SIZE = 42

# --- Geometry measured off task_landscape.py Panel B, so both matrices share a
# --- column pitch and an axes width and can be placed at the same scale.
PANEL_W_IN = 2.094463          # axes width, 8 columns over an 8.0-unit x-range
ROW_PITCH_IN = 0.250750        # axes height per row
# Margins around the axes (inches): row labels, rotated column labels, legend.
M_LEFT, M_RIGHT, M_TOP, M_BOTTOM = 1.15, 0.16, 0.50, 0.42


# --------------------------------------------------------------------------- #
# Data
# --------------------------------------------------------------------------- #


def parse_cell(raw):
    """yes/no/N-A in any casing -> a cell state."""
    text = (raw or "").strip().upper().replace("/", "").replace(".", "")
    if text == "YES":
        return SUPPORTED
    if text == "NO":
        return UNSUPPORTED
    return NA  # "N/A", "NA", blank


def read_mapping(path):
    """Return (row labels, benchmark names, {(benchmark, row): state})."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        benchmarks = [name.strip() for name in header[1:]]
        rows, states = [], {}
        for record in reader:
            if not record or not record[0].strip():
                continue
            label = record[0].strip()
            rows.append(label)
            for bench, cell in zip(benchmarks, record[1:]):
                states[(bench, label)] = parse_cell(cell)
    return rows, benchmarks, states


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
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "pdf.fonttype": 42,  # embed TrueType, not Type 3 (ACM requirement)
            "ps.fonttype": 42,
            "axes.linewidth": 0.6,
        }
    )


def draw_marker(ax, x, y, state, **kwargs):
    """One cell glyph, in data coords or (with a transform) in axes coords."""
    if state == SUPPORTED:
        ax.scatter(x, y, s=MARKER_SIZE, facecolors=ACCENT, edgecolors="none",
                   zorder=3, **kwargs)
    elif state == UNSUPPORTED:
        ax.scatter(x, y, s=MARKER_SIZE, facecolors=SURFACE, edgecolors=OPEN_EDGE,
                   linewidths=0.8, zorder=3, **kwargs)
    else:  # not applicable - deliberately not a circle
        ax.scatter(x, y, s=MARKER_SIZE, marker="_", color=OPEN_EDGE,
                   linewidths=0.9, zorder=3, **kwargs)


def build(rows, benchmarks, states, out_dir, stem):
    n_rows, n_cols = len(rows), len(benchmarks)
    panel_h_in = ROW_PITCH_IN * n_rows

    fig_w = M_LEFT + PANEL_W_IN + M_RIGHT
    fig_h = M_BOTTOM + panel_h_in + M_TOP
    fig = plt.figure(figsize=(fig_w, fig_h))
    ax = fig.add_axes(
        [M_LEFT / fig_w, M_BOTTOM / fig_h, PANEL_W_IN / fig_w, panel_h_in / fig_h]
    )

    x = list(range(n_cols))
    y = list(range(n_rows))

    # Faint row guides so the eye can track a dimension across columns.
    for yi in y:
        ax.plot([x[0] - 0.35, x[-1] + 0.35], [yi, yi],
                color=GRID, linewidth=0.6, zorder=1, solid_capstyle="butt")

    for xi, bench in enumerate(benchmarks):
        for yi, row in enumerate(rows):
            draw_marker(ax, xi, yi, states[(bench, row)])

    # Same 8-column, unit-per-column geometry as task_landscape.py Panel B.
    ax.set_xlim(-0.6, n_cols - 0.4)
    ax.set_ylim(n_rows - 0.5, -0.5)  # first row on top
    ax.set_xticks(x)
    ax.set_xticklabels(benchmarks, fontsize=FS_TICK, rotation=45, ha="left",
                       rotation_mode="anchor")
    ax.xaxis.set_ticks_position("top")
    ax.tick_params(axis="x", length=0, pad=2)
    ax.set_yticks(y)
    ax.set_yticklabels(rows, fontsize=FS_TICK)
    ax.tick_params(axis="y", length=0, pad=3)
    for side in ("top", "right", "bottom", "left"):
        ax.spines[side].set_visible(False)

    # ---------------------------------------------------------------- Legend
    # Hand-drawn so each key is the exact glyph used in the matrix. Offsets are
    # Panel B's, rescaled to this axes height so the gap matches in inches.
    key_y1 = -0.128 / panel_h_in
    key_y2 = key_y1 - 0.158 / panel_h_in
    keys = [(0.055, key_y1, SUPPORTED, "Observed"),
            (0.455, key_y1, UNSUPPORTED, "Not observed"),
            (0.055, key_y2, NA, "Not applicable")]
    for kx, ky, state, label in keys:
        draw_marker(ax, kx, ky, state, transform=ax.transAxes, clip_on=False)
        ax.text(kx + 0.045, ky, label, ha="left", va="center", fontsize=FS_NOTE,
                color=INK_SOFT, transform=ax.transAxes, clip_on=False, zorder=5)

    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{stem}.pdf", bbox_inches="tight", pad_inches=0.02)
    fig.savefig(out_dir / f"{stem}.png", dpi=400, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default=DATA_DIR / f"{DEFAULT_STEM}.csv",
                        type=Path, help="matrix CSV to render")
    parser.add_argument("--stem", default=None,
                        help="output basename (defaults to the CSV's stem)")
    args = parser.parse_args()
    stem = args.stem or Path(args.data).stem

    rows, benchmarks, states = read_mapping(args.data)

    style()
    build(rows, benchmarks, states, OUT_DIR, stem)

    glyph = {SUPPORTED: "o", UNSUPPORTED: ".", NA: "-"}
    pad = max(len(r) for r in rows) + 2
    print(f"{args.data} (o = observed, . = not observed, - = n/a):")
    print(f"{'':<{pad}}" + "".join(f"{b[:13]:>15}" for b in benchmarks))
    for row in rows:
        cells = "".join(f"{glyph[states[(b, row)]]:>15}" for b in benchmarks)
        print(f"{row:<{pad}}{cells}")

    print(f"\nWrote {OUT_DIR / (stem + '.pdf')}")
    print(f"Wrote {OUT_DIR / (stem + '.png')}")


if __name__ == "__main__":
    main()
