"""Render the final H2 figures for the nine Bay Area counties and San Joaquin."""

import argparse

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, MultipleLocator, PercentFormatter, StrMethodFormatter
import pandas as pd

from src.data.clean_san_joaquin_acs import SAN_JOAQUIN_FIPS, SAN_JOAQUIN_NAME
from src.utils.config import BAY_AREA_COUNTIES, PRE_COVID_YEAR, TABLES_DIR, YEARS
from src.analysis.acs_moe import moe_table
from src.utils.helpers import save_figure

POST_YEAR = YEARS[-1]
COUNTY_NAMES = {**BAY_AREA_COUNTIES, SAN_JOAQUIN_FIPS: SAN_JOAQUIN_NAME}
BEFORE = "#52677b"
AFTER = "#087b79"
INK = "#182d3b"
MUTED = "#465967"
GRID = "#dce4e8"
CATEGORY_ORDER = [
    "ACS below LODES",
    "San Francisco (standalone)",
    "ACS above LODES",
]
CATEGORY_COLORS = {
    "ACS below LODES": "#2879aa",
    "San Francisco (standalone)": "#c74936",
    "ACS above LODES": "#4b8b63",
}
# Plain-language panel labels for the three groups. The gap is the 2023 ACS-based daytime
# estimate minus the LODES-based one (see the H2 report for both formulas).
CATEGORY_LABELS = {
    "ACS below LODES": "Survey puts fewer people here by day than job records\n(ACS estimate below LODES)",
    "San Francisco (standalone)": "San Francisco\n(largest gap, survey below records)",
    "ACS above LODES": "Survey puts more people here by day than job records\n(ACS estimate above LODES)",
}
GAP_NOTE = ("Groups use the 2023 gap between two daytime-population estimates: ACS (a survey asking residents where they work, "
            "so people working from home count at home)\nminus LODES (employer job records, which count a job at the employer's address "
            "even when the worker stays home).")
COUNTY_CATEGORIES = {
    "Alameda": "ACS below LODES",
    "San Mateo": "ACS below LODES",
    "Santa Clara": "ACS below LODES",
    "San Francisco": "San Francisco (standalone)",
    "Contra Costa": "ACS above LODES",
    "Marin": "ACS above LODES",
    "Napa": "ACS above LODES",
    "San Joaquin": "ACS above LODES",
    "Solano": "ACS above LODES",
    "Sonoma": "ACS above LODES",
}


def categorize_counties(frame):
    """Assign the requested fixed ACS-minus-LODES grouping to each county."""
    unknown = set(frame["county_name"].dropna()) - set(COUNTY_CATEGORIES)
    if unknown:
        raise ValueError(f"No ACS-LODES category is defined for: {sorted(unknown)}")
    return frame.assign(category=frame["county_name"].map(COUNTY_CATEGORIES))


def load_comparison():
    """Read the county panel and pair the ten comparison counties at the endpoints."""
    source = TABLES_DIR / "hy2a_county_2017_2023.csv"
    panel = pd.read_csv(source, dtype={"county_fips": str})
    if panel.duplicated(["county_fips", "year"]).any():
        raise ValueError("H2 county panel contains duplicate county-year rows.")
    endpoints = panel.loc[panel.year.isin([PRE_COVID_YEAR, POST_YEAR])]
    paired = endpoints.pivot(
        index="county_fips", columns="year",
        values="work_from_home_pct",
    ).sort_index()
    if (
        set(paired.index) != set(COUNTY_NAMES)
        or set(paired.columns) != {PRE_COVID_YEAR, POST_YEAR}
        or paired.isna().any().any()
    ):
        raise ValueError("H2 requires one complete endpoint pair for each comparison county.")
    paired.index = paired.index.map(COUNTY_NAMES)
    return panel, paired


def setup_axis(ax, grid_axis):
    ax.set_axisbelow(True)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0, pad=7, colors=MUTED)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)


def heading(fig, title, subtitle):
    fig.text(0.045, 0.945, title, fontsize=23, weight="bold", color=INK, va="top")
    fig.text(0.045, 0.878, subtitle, fontsize=11, color=MUTED, va="top")


def footer(fig, text):
    fig.text(0.045, 0.025, text, fontsize=9, color=MUTED, va="bottom", linespacing=1.35)


def plot_county_estimates_by_category(panel):
    data = categorize_counties(panel)
    fig, axes = plt.subplots(4, 3, figsize=(12, 11.2), sharex=True)
    rows_by_category = [axes[0], axes[1], axes[2:].flat]
    for ax in axes.flat:
        ax.set_visible(False)
    fig.subplots_adjust(left=0.095, right=0.97, top=0.77, bottom=0.135, wspace=0.34, hspace=0.54)
    heading(fig, "Daytime population by county: survey (ACS) and job-record (LODES) estimates, 2017\u20132023",
            "Daytime population = residents + people who work in the county \u2212 residents who work elsewhere. "
            "ACS uses survey answers; LODES uses employer job records.")
    for category, category_axes in zip(CATEGORY_ORDER, rows_by_category):
        counties = data.loc[data["category"].eq(category)].groupby("county_name")
        for ax, (county, county_rows) in zip(category_axes, counties):
            ax.set_visible(True)
            rows = county_rows.set_index("year").reindex(YEARS)
            setup_axis(ax, "y")
            ax.axvspan(2019.65, 2020.35, color="#edf1f3", zorder=0)
            ax.plot(YEARS, rows["daytime_proxy_acs"] / 1000, label="ACS-based estimate",
                    color=AFTER, marker="o", linewidth=1.9, markersize=4)
            ax.plot(YEARS, rows["daytime_proxy_lodes"] / 1000, label="LODES-based estimate",
                    color=BEFORE, marker="s", linestyle="--", linewidth=1.9, markersize=4)
            short = {"ACS below LODES": "survey below records", "ACS above LODES": "survey above records",
                     "San Francisco (standalone)": "survey below records"}[category]
            ax.set_title(f"{county}\n{short}", loc="left", color=CATEGORY_COLORS[category],
                         weight="bold", fontsize=9.5)
            ax.set_xticks(YEARS)
            ax.tick_params(labelbottom=True)
            ax.yaxis.set_major_locator(MaxNLocator(nbins=3, integer=True))
            ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.04, 0.85),
               frameon=False, ncol=2, labelcolor=INK)
    fig.supylabel("Estimated daytime population (thousands)", x=0.025, color=INK, fontsize=11)
    footer(fig, GAP_NOTE + "\nSources  ACS 1-year and LEHD LODES v8. Nine Bay Area counties and neighboring San Joaquin. "
                "Independent panel scales. Both estimates are unavailable in 2020.")
    return save_figure(fig, "fig_h2_daytime_estimates_by_county_categories.png")


def plot_remote_work_by_category(paired, moe=None):
    data = categorize_counties(paired.rename_axis("county_name").reset_index())
    counties_by_category = {
        category: sorted(data.loc[data["category"].eq(category), "county_name"])
        for category in CATEGORY_ORDER
    }
    fig, axes = plt.subplots(
        1, 3, figsize=(16, 5.7), sharey=True,
        gridspec_kw={"width_ratios": [len(counties_by_category[group]) for group in CATEGORY_ORDER]},
    )
    fig.subplots_adjust(left=0.08, right=0.98, top=0.68, bottom=0.22, wspace=0.24)
    heading(fig, "Share of resident workers working from home by county, 2019 and 2023",
            "2019 is the last year before COVID-19 and 2023 the latest year. Bars show the share of resident workers "
            "who mainly worked from home.")
    for ax, category in zip(axes, CATEGORY_ORDER):
        counties = counties_by_category[category]
        positions = range(len(counties))
        before_values = [data.loc[data.county_name.eq(county), PRE_COVID_YEAR].iloc[0] for county in counties]
        after_values = [data.loc[data.county_name.eq(county), POST_YEAR].iloc[0] for county in counties]
        err = {} if moe is None else {
            y: [moe.loc[county, f"wfh_pct_moe_{y}"] for county in counties] for y in (PRE_COVID_YEAR, POST_YEAR)}
        bar_err = dict(ecolor=INK, capsize=2.5, error_kw={"elinewidth": .9})
        before_bars = ax.bar([x - 0.18 for x in positions], before_values, width=0.34,
                             color=BEFORE, label=f"{PRE_COVID_YEAR}",
                             **({"yerr": err[PRE_COVID_YEAR], **bar_err} if err else {}))
        after_bars = ax.bar([x + 0.18 for x in positions], after_values, width=0.34,
                            color=AFTER, label=f"{POST_YEAR}",
                            **({"yerr": err[POST_YEAR], **bar_err} if err else {}))
        ax.bar_label(before_bars, fmt="%.1f%%", padding=6, fontsize=7, color=INK)
        ax.bar_label(after_bars, fmt="%.1f%%", padding=6, fontsize=7, color=INK)
        ax.set_title(CATEGORY_LABELS[category], color=CATEGORY_COLORS[category], weight="bold", fontsize=9.5)
        ax.set_xticks(list(positions), [county.replace(" ", "\n") for county in counties], fontsize=8)
        ax.set_xlim(-0.5, len(counties) - 0.5)
        ax.set_ylim(0, 32)
        ax.yaxis.set_major_locator(MultipleLocator(5))
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
        setup_axis(ax, "y")
    axes[0].set_ylabel("Worked from home (% of resident workers)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.04, 0.85),
               frameon=False, ncol=2, labelcolor=INK)
    footer(fig, GAP_NOTE + "\nSource  ACS 1-year B08301. Each county stays in the same group in both years. "
                "Black lines show the ACS 90% margin of error; every 2019-2023 rise is larger than it.")
    return save_figure(fig, "fig_h2_remote_work_before_after_categories.png")


def plot_wfh_share_by_category(panel):
    """Small multiples: one panel per county, its own line in color and every other county in gray.

    Replaces a three-panel version whose largest panel held six overlapping lines.
    """
    data = categorize_counties(panel)
    shares = (data.pivot_table(index="year", columns="county_name", values="work_from_home_pct")
              .reindex(YEARS))
    order = [county for category in CATEGORY_ORDER
             for county in sorted(data.loc[data["category"].eq(category), "county_name"].unique())]
    fig, axes = plt.subplots(2, 5, figsize=(14, 6.6), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.76, bottom=0.20, wspace=0.12, hspace=0.42)
    heading(fig, "Share of resident workers working from home by county, 2017\u20132023",
            "Share of resident workers who mainly worked from home. Each panel highlights one county; "
            "the other nine are in gray for comparison.")
    for ax, county in zip(axes.flat, order):
        category = COUNTY_CATEGORIES[county]
        color = CATEGORY_COLORS[category]
        setup_axis(ax, "y")
        ax.axvspan(2019.65, 2020.35, color="#edf1f3", zorder=0)
        for other in order:
            if other != county:
                ax.plot(YEARS, shares[other], color="#cfd6db", linewidth=1.1, zorder=1)
        own = shares[county]
        ax.plot(YEARS, own, color=color, linewidth=2.4, marker="o", markersize=3.5, zorder=3)
        last = own.dropna()
        ax.annotate(f"{last.iloc[-1]:.0f}%", (last.index[-1], last.iloc[-1]), xytext=(4, 0),
                    textcoords="offset points", va="center", fontsize=8.5, color=color,
                    weight="bold", annotation_clip=False)
        ax.set_title(county, loc="left", color=color, weight="bold", fontsize=10.5)
        ax.set_xticks([2017, 2019, 2021, 2023])
        ax.tick_params(axis="x", labelsize=8.5)
    for ax in axes[:, 0]:
        ax.set_ylabel("Worked from home (%)", color=INK, fontsize=9.5)
    axes[0, 0].set_ylim(0, 50)
    axes[0, 0].yaxis.set_major_locator(MultipleLocator(10))
    axes[0, 0].yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    fig.text(0.07, 0.80, "Panel color = group:", fontsize=9, color=MUTED, va="bottom")
    x = 0.165
    for category, short in [("ACS below LODES", "survey below job records"),
                            ("San Francisco (standalone)", "San Francisco, largest gap"),
                            ("ACS above LODES", "survey above job records")]:
        fig.text(x, 0.80, "\u25a0 " + short, fontsize=9, color=CATEGORY_COLORS[category], va="bottom",
                 weight="bold")
        x += 0.16
    footer(fig, GAP_NOTE + "\nSource  ACS 1-year B08301. No standard 2020 estimates. Napa is also missing in 2021 and 2022.")
    return save_figure(fig, "fig_acs_wfh_share_by_county_categories.png")


def main():
    panel, paired = load_comparison()
    print(plot_county_estimates_by_category(panel))
    print(plot_remote_work_by_category(paired, moe_table(panel).set_index("county_name")))
    print(plot_wfh_share_by_category(panel))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--categories-only", action="store_true",
        help="Generate the categorized H2 figures (also the default).",
    )
    parser.parse_args()
    main()
