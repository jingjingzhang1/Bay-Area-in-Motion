"""CK2: Plot workplace job trends for three case study areas."""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

from src.visualization.chart_style import (
    PALETTE, MUTED, apply_style, label_line_ends, title_block, source_note, save,
)

INPUT = Path("outputs/tables/ck2_case_studies.csv")
OUTPUT = Path("outputs/figures/fig_ck2_case_study_trends.png")

df = pd.read_csv(INPUT)

# Use 2019 as the baseline for each study area
baseline = (
    df[df["year"] == 2019]
    .set_index("area")["workplace_jobs"]
)

df["jobs_index"] = df.apply(
    lambda r: r["workplace_jobs"] / baseline[r["area"]] * 100,
    axis=1
)

colors = dict(zip(sorted(df["area"].unique()), PALETTE))
fig, ax = plt.subplots(figsize=(10, 6))
fig.subplots_adjust(left=0.08, right=0.79, top=0.80, bottom=0.17)
series = {}
for area, group in df.groupby("area"):
    group = group.sort_values("year")
    ax.plot(group["year"], group["jobs_index"], marker="o", linewidth=2.2,
            markersize=5, color=colors[area])
    series[area] = (group["year"], group["jobs_index"])

ax.axhline(100, linestyle="--", color=MUTED, linewidth=1, alpha=0.7)
ax.annotate("2019 level", (2020.6, 100), xytext=(0, 4), textcoords="offset points",
            color=MUTED, fontsize=9)
apply_style(ax)
ax.set_xlabel("Year", color=MUTED)
ax.set_ylabel("Workplace jobs, index (2019 = 100)", color=MUTED)
ax.set_xticks(range(2017, 2024))
ax.set_ylim(
    min(85, df["jobs_index"].min() - 2),
    max(110, df["jobs_index"].max() + 2)
)
label_line_ends(ax, series, colors)
title_block(
    fig,
    "Workplace jobs in three Bay Area case-study areas, 2017-2023",
    "Jobs located in each area, indexed so that 2019 = 100",
)
source_note(
    fig,
    "Source: LEHD LODES8 WAC, primary jobs. Study areas are approximate tract selections, "
    "not official downtown boundaries.\nThe vertical axis does not start at zero "
    "because the chart compares change over time, not the size of each area.",
)
save(fig, OUTPUT, dpi=180)

print("Success! Created:", OUTPUT)
print("\n2023 index values:")
print(
    df[df["year"] == 2023][
        ["area", "jobs_index"]
    ].round(2).to_string(index=False)
)
