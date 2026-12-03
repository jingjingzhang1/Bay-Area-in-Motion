"""Shared chart style: a colorblind-safe palette, direct line labels and a source footer.

The palette is Okabe-Ito (Okabe & Ito 2008), which stays distinguishable under the common
forms of color vision deficiency. It replaces matplotlib's default palette, as the course's
final-project guidance asks for categorical colors.
"""

import matplotlib.pyplot as plt

INK = "#182d3b"
MUTED = "#5b6b78"
GRID = "#e3e8ec"
CONTEXT_GRAY = "#c4ccd2"

# Okabe-Ito, ordered so the first three colors read well together on white.
PALETTE = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9"]


def apply_style(ax, grid_axis="y"):
    """Light horizontal grid, no top/right spines, muted tick labels."""
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=INK, labelsize=9.5)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def label_line_ends(ax, series, colors, x_pad=0.15, min_gap=None):
    """Write each series name at the right end of its line instead of using a legend.

    series: {label: (x_values, y_values)}. Labels that would overlap are nudged apart.
    """
    ends = sorted(
        ((list(y)[-1], label) for label, (_, y) in series.items()),
        key=lambda item: item[0],
    )
    lo, hi = ax.get_ylim()
    gap = min_gap if min_gap is not None else (hi - lo) * 0.045
    placed = []
    for y, label in ends:
        if placed and y - placed[-1] < gap:
            y = placed[-1] + gap
        placed.append(y)
        x_end = list(series[label][0])[-1]
        ax.annotate(label, (x_end, y), xytext=(x_end + x_pad, y), color=colors[label],
                    fontsize=10, fontweight="bold", va="center", annotation_clip=False)


def title_block(fig, title, subtitle=None, x=0.06):
    """Left-aligned title and one-line subtitle at the top of the figure."""
    fig.text(x, 0.965, title, fontsize=14, fontweight="bold", color=INK, va="top")
    if subtitle:
        fig.text(x, 0.905, subtitle, fontsize=10, color=MUTED, va="top")


def source_note(fig, text, x=0.06, y=0.02):
    """Small source line at the bottom-left of the figure."""
    fig.text(x, y, text, fontsize=8.5, color=MUTED, ha="left", va="bottom", linespacing=1.4)


def save(fig, path, dpi=200):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, facecolor="white")
    plt.close(fig)
