"""County ACS charts: LODES vs ACS daytime proxies."""
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from src.utils.helpers import set_chart_style, add_caption, save_figure

set_chart_style()


def plot_lodes_vs_acs(county, year, name="fig_acs_lodes_vs_acs_daytime.png"):
    """Scatter of the LODES and ACS county daytime proxies in one year, with a 1:1 line."""
    rows = county[county["year"] == year].dropna(subset=["daytime_proxy_lodes", "daytime_proxy_acs"])
    lo = min(rows["daytime_proxy_lodes"].min(), rows["daytime_proxy_acs"].min()) * 0.85
    hi = max(rows["daytime_proxy_lodes"].max(), rows["daytime_proxy_acs"].max()) * 1.08
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.plot([lo, hi], [lo, hi], ls="--", color="#8aacc4", label="Equal values")
    ax.scatter(rows["daytime_proxy_acs"], rows["daytime_proxy_lodes"], s=70, color="#2879aa", zorder=3)
    for _, r in rows.iterrows():
        ax.annotate(r["county_name"], (r["daytime_proxy_acs"], r["daytime_proxy_lodes"]),
                    xytext=(6, 6), textcoords="offset points", fontsize=9)
    millions = FuncFormatter(lambda x, _: f"{x / 1e6:.1f}M")
    ax.xaxis.set_major_formatter(millions)
    ax.yaxis.set_major_formatter(millions)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_title(f"LODES vs ACS daytime population proxies by county, {year}")
    ax.set_xlabel("ACS proxy: population + workplace workers - resident workers (people)")
    ax.set_ylabel("LODES proxy: population + WAC - RAC (people)")
    ax.grid(alpha=0.18)
    ax.legend(frameon=False)
    add_caption(fig, f"Source: ACS 1-year B01003, B08301, B08604 and LEHD LODES8 WAC/RAC, {year}. "
                     "Both are commuting-based proxies, not counts of people present.")
    return save_figure(fig, name)


def plot_county_daytime_trend(county, name="fig_acs_county_daytime_trend.png"):
    """County daytime population proxies over time, LODES-based vs ACS-only (Happy Feng).

    One small panel per county keeps the different county sizes readable.
    """
    counties = sorted(county["county_name"].unique())
    years = sorted(county["year"].unique())
    ncols = 3
    nrows = (len(counties) + ncols - 1) // ncols
    fig, axes = plt.subplots(nrows, ncols, figsize=(12, 3 * nrows), sharex=True, squeeze=False)
    for ax, county_name in zip(axes.flat, counties):
        rows = county[county["county_name"] == county_name].sort_values("year")
        ax.plot(rows["year"], rows["daytime_proxy_lodes"] / 1e6, marker="o", ms=3, color="#2879aa", label="LODES-based")
        ax.plot(rows["year"], rows["daytime_proxy_acs"] / 1e6, marker="s", ms=3, ls="--", color="#e08214", label="ACS-only")
        ax.set_title(county_name, fontsize=10)
        ax.set_xticks(years[::2])
        ax.grid(alpha=0.2)
    for ax in list(axes.flat)[len(counties):]:
        ax.set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel("Daytime population (millions)")
    for ax in axes[-1, :]:
        ax.set_xlabel("Year")
    axes.flat[0].legend(frameon=False, fontsize=8)
    geography = (
        "Bay Area and San Joaquin"
        if "San Joaquin" in set(county["county_name"]) else "Bay Area"
    )
    fig.suptitle(
        f"Daytime population proxies by {geography} county, "
        f"LODES-based vs ACS-only, {years[0]}-{years[-1]}"
    )
    fig.tight_layout()
    add_caption(fig, "LODES-based = ACS population + WAC - RAC; ACS-only = population + workplace workers - "
                     "resident workers. Gaps: no 2020 ACS 1-year release; Napa 2021-2022 not published. "
                     "Source: ACS 1-year, LEHD LODES8.")
    return save_figure(fig, name)
