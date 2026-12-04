"""CK2: Bay Area workplace job concentration, 2017–2023."""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.visualization.chart_style import (
    PALETTE, INK, MUTED, apply_style, title_block, source_note, save,
)

INPUT = Path("outputs/tables/ck1a_job_center_typology.csv")
TABLE = Path("outputs/tables/ck2_concentration_trends.csv")
FIGURE = Path("outputs/figures/fig_ck2_concentration_trends.png")

df = pd.read_csv(INPUT)
results = []

for year, group in sorted(df.groupby("year")):
    jobs = group["WAC"]
    total = jobs.sum()
    n_top = math.ceil(len(jobs) * 0.10)

    top_share = jobs.nlargest(n_top).sum() / total * 100
    hhi = ((jobs / total) ** 2).sum() * 10000

    results.append({
        "year": int(year),
        "total_jobs": int(total),
        "top_10_share_pct": top_share,
        "hhi": hhi,
    })

result = pd.DataFrame(results)

TABLE.parent.mkdir(parents=True, exist_ok=True)
FIGURE.parent.mkdir(parents=True, exist_ok=True)
result.to_csv(TABLE, index=False)

fig, axes = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
fig.subplots_adjust(left=0.10, right=0.95, top=0.82, bottom=0.13, hspace=0.38)
panels = [
    ("top_10_share_pct", "Share of all jobs in the top 10% of tracts (%)", "{:.1f}%"),
    ("hhi", "Concentration index, HHI (0-10,000)", "{:.1f}"),
]
for ax, (column, label, fmt) in zip(axes, panels):
    ax.plot(result["year"], result[column], marker="o", linewidth=2.2,
            markersize=5, color=PALETTE[0])
    for x, y in zip(result["year"], result[column]):
        if x in (2017, 2019, 2023):
            ax.annotate(fmt.format(y), (x, y), xytext=(0, 8), textcoords="offset points",
                        ha="center", fontsize=9, color=INK)
    ax.axvline(2019, linestyle="--", color=MUTED, linewidth=1, alpha=0.6)
    apply_style(ax)
    ax.set_title(label, loc="left", fontsize=11, color=INK, fontweight="bold")
    low, high = result[column].min(), result[column].max()
    pad = (high - low) * 0.6
    ax.set_ylim(low - pad, high + pad)
    ax.set_xticks(result["year"])
axes[1].set_xlabel("Year", color=MUTED)
title_block(
    fig,
    "How concentrated Bay Area workplace jobs are, 2017-2023",
    "Two measures of concentration across 1,765 census tracts; dashed line marks 2019",
)
source_note(
    fig,
    "Source: LEHD LODES8 WAC, primary jobs. Vertical axes are zoomed in and do not start at zero: "
    "every change shown is under 1.5 percentage points (top panel)\nand under 3.5 HHI points "
    "(bottom panel). HHI = sum of squared tract job shares x 10,000.",
)
save(fig, FIGURE, dpi=180)

print(result.round(2).to_string(index=False))
print("\nSaved:", TABLE)
print("Saved:", FIGURE)
