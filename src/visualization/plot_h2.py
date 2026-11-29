"""Render the final H2 figures for the nine Bay Area counties and San Joaquin."""

import argparse
from math import ceil

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, MultipleLocator, PercentFormatter, StrMethodFormatter
import pandas as pd

from src.data.clean_san_joaquin_acs import SAN_JOAQUIN_FIPS, load_san_joaquin_acs
from src.data.load_data import load_acs_county
from src.utils.config import BAY_AREA_COUNTIES, PRE_COVID_YEAR, TABLES_DIR, YEARS
from src.utils.helpers import save_figure

POST_YEAR = YEARS[-1]
COUNTY_NAMES = {**BAY_AREA_COUNTIES, SAN_JOAQUIN_FIPS: "San Joaquin"}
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
COUNTY_MARKERS = dict(zip(
    COUNTY_CATEGORIES,
    ["o", "s", "^", "D", "v", "P", "X", ">", "<", "d"],
))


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
    panel["acs_minus_lodes"] = panel["daytime_proxy_acs"] - panel["daytime_proxy_lodes"]
    endpoints = panel.loc[panel.year.isin([PRE_COVID_YEAR, POST_YEAR])]
    paired = endpoints.pivot(
        index="county_fips", columns="year",
        values="work_from_home_pct",
    ).sort_index()
    if set(paired.index) != set(COUNTY_NAMES) or paired.isna().any().any():
        raise ValueError("H2 requires one complete endpoint pair for each comparison county.")
    if panel.duplicated(["county_fips", "year"]).any():
        raise ValueError("H2 county panel contains duplicate county-year rows.")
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


def plot_county_estimates(panel):
    county_count = panel["county_fips"].nunique()
    nrows = (county_count + 2) // 3
    fig, axes = plt.subplots(nrows, 3, figsize=(12, 2.8 * nrows), sharex=True, squeeze=False)
    fig.subplots_adjust(left=0.095, right=0.97, top=0.77, bottom=0.1, wspace=0.34, hspace=0.42)
    heading(fig, "ACS and LODES daytime estimates by county",
            "Bay Area counties and San Joaquin. Each estimate starts with resident population; panels use separate scales.")
    for ax, (county, county_rows) in zip(axes.flat, panel.groupby("county_name")):
        data = county_rows.set_index("year").reindex(YEARS)
        setup_axis(ax, "y")
        ax.axvspan(2019.65, 2020.35, color="#edf1f3", zorder=0)
        ax.plot(YEARS, data["daytime_proxy_acs"] / 1000, label="ACS-based estimate",
                color=AFTER, marker="o", linewidth=1.9, markersize=4)
        ax.plot(YEARS, data["daytime_proxy_lodes"] / 1000, label="LODES-based estimate",
                color=BEFORE, marker="s", linestyle="--", linewidth=1.9, markersize=4)
        ax.set_title(county, loc="left", color=INK, weight="bold", fontsize=11)
        ax.set_xticks(YEARS)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=3, integer=True))
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    for ax in list(axes.flat)[county_count:]:
        ax.set_visible(False)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.04, 0.85),
               frameon=False, ncol=2, labelcolor=INK)
    fig.supylabel("Estimated daytime population (thousands)", x=0.025, color=INK, fontsize=11)
    footer(fig, "Sources  ACS 1-year (B01003, B08301, B08604) and LEHD LODES v8 (WAC/RAC, primary jobs).\n"
                "Neither proxy is available in 2020. Napa’s ACS estimate is also missing in 2021–22.")
    return save_figure(fig, "fig_h2_daytime_estimates_by_county.png")


def plot_county_estimates_by_category(panel):
    data = categorize_counties(panel)
    county_count = data["county_fips"].nunique()
    nrows = (county_count + 2) // 3
    fig, axes = plt.subplots(nrows, 3, figsize=(12, 2.8 * nrows), sharex=True, squeeze=False)
    fig.subplots_adjust(left=0.095, right=0.97, top=0.77, bottom=0.1, wspace=0.34, hspace=0.54)
    heading(fig, "ACS and LODES daytime estimates by county",
            "New category view. Each county panel is labeled by its fixed ACS-minus-LODES group.")
    for ax, (county, county_rows) in zip(axes.flat, data.groupby("county_name")):
        category = COUNTY_CATEGORIES[county]
        rows = county_rows.set_index("year").reindex(YEARS)
        setup_axis(ax, "y")
        ax.axvspan(2019.65, 2020.35, color="#edf1f3", zorder=0)
        ax.plot(YEARS, rows["daytime_proxy_acs"] / 1000, label="ACS-based estimate",
                color=AFTER, marker="o", linewidth=1.9, markersize=4)
        ax.plot(YEARS, rows["daytime_proxy_lodes"] / 1000, label="LODES-based estimate",
                color=BEFORE, marker="s", linestyle="--", linewidth=1.9, markersize=4)
        ax.set_title(f"{county}\n{category}", loc="left", color=CATEGORY_COLORS[category],
                     weight="bold", fontsize=9.5)
        ax.set_xticks(YEARS)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=3, integer=True))
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    for ax in list(axes.flat)[county_count:]:
        ax.set_visible(False)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.04, 0.85),
               frameon=False, ncol=2, labelcolor=INK)
    fig.supylabel("Estimated daytime population (thousands)", x=0.025, color=INK, fontsize=11)
    footer(fig, "Category labels are fixed by county, not recalculated each year. "
                "Sources  ACS 1-year and LEHD LODES v8. Neither estimate is available in 2020.")
    return save_figure(fig, "fig_h2_daytime_estimates_by_county_categories.png")


def plot_county_gap_trends(panel):
    gaps = panel.pivot(index="year", columns="county_name", values="acs_minus_lodes").reindex(YEARS)
    fig, (all_counties, detail) = plt.subplots(1, 2, figsize=(13.2, 6.6))
    fig.subplots_adjust(left=0.095, right=0.97, top=0.71, bottom=0.17, wspace=0.26)
    heading(fig, "ACS minus LODES by county",
            "Above zero, ACS estimates a larger daytime population. Below zero, LODES estimates a larger one.")
    for ax, title in [(all_counties, "All ten comparison counties"),
                      (detail, "Nine counties without San Francisco")]:
        setup_axis(ax, "y")
        ax.axvspan(2019.65, 2020.35, color="#edf1f3", zorder=0)
        ax.axhline(0, color=MUTED, linewidth=1)
        ax.set(xticks=YEARS)
        ax.set_title(title, loc="left", color=INK, weight="bold", fontsize=11, pad=10)
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    colors = plt.get_cmap("tab10").colors
    markers = ["o", "s", "^", "v", "D", "P", "X", ">", "<", "d"]
    for (county, values), color, marker in zip(gaps.items(), colors, markers):
        highlight = county == "San Francisco"
        axes = (all_counties,) if highlight else (all_counties, detail)
        for ax in axes:
            ax.plot(values.index, values / 1000, label=county, marker=marker,
                    color="#ae571d" if highlight else color,
                    linewidth=2.7 if highlight else 1.6, markersize=4.5,
                    zorder=4 if highlight else 3)
    all_counties.set_ylabel("Difference in estimates (thousands)")
    all_counties.yaxis.set_major_locator(MultipleLocator(40))
    detail.yaxis.set_major_locator(MultipleLocator(15))
    handles, labels = all_counties.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.039, 0.828),
               ncol=5, frameon=False, labelcolor=INK, fontsize=9)
    footer(fig, "Sources  ACS 1-year (B01003, B08301, B08604) and LEHD LODES v8 (WAC/RAC, primary jobs).\n"
                "No standard ACS 1-year release in 2020. Napa also lacks resident-worker estimates in 2021–22.")
    return save_figure(fig, "fig_h2_acs_minus_lodes_by_county.png")


def plot_county_gap_trends_by_category(panel):
    data = categorize_counties(panel)
    county_count = data["county_name"].nunique()
    nrows = (county_count + 2) // 3
    fig, axes = plt.subplots(nrows, 3, figsize=(12, 2.5 * nrows), sharex=True, squeeze=False)
    fig.subplots_adjust(left=0.095, right=0.97, top=0.77, bottom=0.1, wspace=0.34, hspace=0.55)
    heading(fig, "ACS minus LODES by county",
            "New category view. Positive values mean ACS is higher; each panel has its own vertical scale.")
    for ax, (county, county_rows) in zip(axes.flat, data.groupby("county_name")):
        category = COUNTY_CATEGORIES[county]
        rows = county_rows.set_index("year").reindex(YEARS)
        setup_axis(ax, "y")
        ax.axvspan(2019.65, 2020.35, color="#edf1f3", zorder=0)
        ax.axhline(0, color=MUTED, linewidth=1)
        ax.plot(YEARS, rows["acs_minus_lodes"] / 1000, color=CATEGORY_COLORS[category],
                marker=COUNTY_MARKERS[county], linewidth=2, markersize=4)
        ax.set_title(f"{county}\n{category}", loc="left", color=CATEGORY_COLORS[category],
                     weight="bold", fontsize=9.5)
        ax.set_xticks(YEARS[::2])
        ax.yaxis.set_major_locator(MaxNLocator(nbins=3, integer=True))
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    for ax in list(axes.flat)[county_count:]:
        ax.set_visible(False)
    fig.supylabel("ACS minus LODES (thousands)", x=0.025, color=INK, fontsize=11)
    footer(fig, "Category labels are fixed by county, not recalculated each year. "
                "Independent panel scales highlight each county's trend.")
    return save_figure(fig, "fig_h2_acs_minus_lodes_by_county_categories.png")


def plot_remote_work(paired):
    remote = paired
    fig, ax = plt.subplots(figsize=(11.7, 6.3))
    fig.subplots_adjust(left=0.105, right=0.96, top=0.81, bottom=0.18)
    heading(fig, "Working from home increased across the comparison counties",
            "Share of resident workers who reported working from home")
    setup_axis(ax, "y")
    rows = range(len(paired))
    for year, offset, color, period in [
        (PRE_COVID_YEAR, -0.17, BEFORE, "before COVID-19"),
        (POST_YEAR, 0.17, AFTER, "after pandemic onset"),
    ]:
        bars = ax.bar([row + offset for row in rows], remote[year], width=0.31,
                      color=color, label=f"{year} {period}")
        ax.bar_label(bars, fmt="%.1f%%", padding=4, fontsize=9, color=INK)
    labels = [county.replace(" ", "\n") for county in paired.index]
    ax.set(xticks=rows, xticklabels=labels, ylim=(0, 30),
           ylabel="Worked from home (% of resident workers)")
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.legend(loc="upper left", frameon=False, labelcolor=INK, fontsize=9, ncol=2)
    footer(fig, "Source  ACS 1-year B08301, worked from home (021E) divided by total resident workers (001E).")
    return save_figure(fig, "fig_h2_remote_work_before_after.png")


def plot_remote_work_by_category(paired):
    data = categorize_counties(paired.rename_axis("county_name").reset_index())
    counties_by_category = {
        category: sorted(data.loc[data["category"].eq(category), "county_name"])
        for category in CATEGORY_ORDER
    }
    fig, axes = plt.subplots(
        1, 3, figsize=(16, 5.7), sharey=True,
        gridspec_kw={"width_ratios": [3, 2, 6]},
    )
    fig.subplots_adjust(left=0.08, right=0.98, top=0.77, bottom=0.22, wspace=0.24)
    heading(fig, "Working from home before and after COVID-19 onset",
            "The same county groups as the ACS-minus-LODES charts; bars show each county's ACS work-from-home share.")
    for ax, category in zip(axes, CATEGORY_ORDER):
        counties = counties_by_category[category]
        positions = range(len(counties))
        before_values = [data.loc[data.county_name.eq(county), PRE_COVID_YEAR].iloc[0] for county in counties]
        after_values = [data.loc[data.county_name.eq(county), POST_YEAR].iloc[0] for county in counties]
        before_bars = ax.bar([x - 0.18 for x in positions], before_values, width=0.34,
                             color=BEFORE, label=f"{PRE_COVID_YEAR}")
        after_bars = ax.bar([x + 0.18 for x in positions], after_values, width=0.34,
                            color=AFTER, label=f"{POST_YEAR}")
        ax.bar_label(before_bars, fmt="%.1f%%", padding=2, fontsize=7, color=INK)
        ax.bar_label(after_bars, fmt="%.1f%%", padding=2, fontsize=7, color=INK)
        ax.set_title(category, color=CATEGORY_COLORS[category], weight="bold", fontsize=11)
        ax.set_xticks(list(positions), [county.replace(" ", "\n") for county in counties], fontsize=8)
        ax.set_ylim(0, 32)
        ax.yaxis.set_major_locator(MultipleLocator(5))
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
        setup_axis(ax, "y")
    axes[0].set_ylabel("Worked from home (% of resident workers)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.04, 0.85),
               frameon=False, ncol=2, labelcolor=INK)
    footer(fig, "Source  ACS 1-year B08301. Category membership is fixed by county; it does not change between 2019 and 2023.")
    return save_figure(fig, "fig_h2_remote_work_before_after_categories.png")


def plot_wfh_share_by_category(acs):
    data = categorize_counties(acs)
    counties_by_category = {
        category: sorted(data.loc[data["category"].eq(category), "county_name"].unique())
        for category in CATEGORY_ORDER
    }
    max_share = float(data["work_from_home_pct"].max())
    upper_limit = max(30, 5 * ceil(max_share / 5))
    fig, axes = plt.subplots(
        1, 3, figsize=(16, 6.2), sharey=True,
        gridspec_kw={"width_ratios": [3, 2, 6]},
    )
    fig.subplots_adjust(left=0.08, right=0.98, top=0.82, bottom=0.31, wspace=0.24)
    heading(fig, "Work-from-home share by county and ACS-LODES category",
            "ACS 1-year B08301; county lines are grouped by their fixed daytime-estimate category.")
    for ax, category in zip(axes, CATEGORY_ORDER):
        counties = counties_by_category[category]
        for county in counties:
            rows = data.loc[data.county_name.eq(county)].sort_values("year")
            ax.plot(rows["year"], rows["work_from_home_pct"], marker=COUNTY_MARKERS[county],
                    linewidth=1.8, markersize=4, color=CATEGORY_COLORS[category], label=county)
        ax.set_title(category, color=CATEGORY_COLORS[category], weight="bold", fontsize=11)
        ax.set_xticks(YEARS[::2])
        ax.set_xlim(YEARS[0] - 0.2, YEARS[-1] + 0.2)
        ax.set_ylim(0, upper_limit)
        ax.yaxis.set_major_locator(MultipleLocator(5))
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
        ax.axvspan(2019.65, 2020.35, color="#edf1f3", zorder=0)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0, pad=7, colors=MUTED)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2,
                  frameon=False, fontsize=8)
    axes[0].set_ylabel("Worked from home (% of resident workers)")
    footer(fig, "Source  ACS 1-year B08301. 2020 is unavailable; Napa's 2021–2022 values are not published. "
                "Category membership is fixed by county.")
    return save_figure(fig, "fig_acs_wfh_share_by_county_categories.png")


def load_acs_comparison():
    return pd.concat([
        load_acs_county(),
        load_san_joaquin_acs(years=[year for year in YEARS if year != 2020]),
    ], ignore_index=True)


def plot_category_figures(panel, paired, acs):
    return [
        plot_county_estimates_by_category(panel),
        plot_county_gap_trends_by_category(panel),
        plot_remote_work_by_category(paired),
        plot_wfh_share_by_category(acs),
    ]


def categories_only():
    """Create only the new category charts, leaving existing figures untouched."""
    panel, paired = load_comparison()
    for path in plot_category_figures(panel, paired, load_acs_comparison()):
        print(path)


def main():
    panel, paired = load_comparison()
    for path in [plot_county_estimates(panel),
                 plot_remote_work(paired), plot_county_gap_trends(panel)]:
        print(path)
    from src.visualization import plot_acs

    acs = load_acs_comparison()
    for path in [
        plot_acs.plot_wfh_share(acs),
        plot_acs.plot_lodes_vs_acs(panel, POST_YEAR),
        plot_acs.plot_county_daytime_trend(panel),
    ]:
        print(path)
    for path in plot_category_figures(panel, paired, acs):
        print(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--categories-only", action="store_true",
        help="Create only the four new category charts; do not rewrite existing figures.",
    )
    arguments = parser.parse_args()
    if arguments.categories_only:
        categories_only()
    else:
        main()
