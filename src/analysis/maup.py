
"""CK3: Compare net-job changes at county, city, and tract scales."""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[2]
TABLES = ROOT / "outputs" / "tables"
TRACT_FILE = ROOT / "data" / "processed" / "lodes_wac_rac_tracts_2017_2023.csv"


def compare_scale(df, scale, id_col, jobs_col, name_col=None):
    """Calculate 2017–2023 change for units observed in both years.

    Also keeps each unit's 2017 workplace jobs (WAC) and jobs held by residents (RAC), so the
    change can be expressed relative to the unit's size.
    """
    df = df[df["year"].isin([2017, 2023])].copy()

    if name_col:
        df["unit_name"] = df[name_col].astype(str)
    else:
        df["unit_name"] = df[id_col].astype(str)

    counts = df.groupby([id_col, "year"]).size()
    if (counts > 1).any():
        raise ValueError(f"Duplicate {scale} IDs and years")

    wide = df.pivot(
        index=id_col,
        columns="year",
        values=jobs_col
    ).dropna(subset=[2017, 2023])

    names = df.drop_duplicates(id_col).set_index(id_col)["unit_name"]
    size = df[df["year"] == 2017].set_index(id_col)[["WAC", "RAC"]]

    result = pd.DataFrame({
        "scale": scale,
        "unit_id": wide.index.astype(str),
        "unit_name": names.reindex(wide.index).values,
        "net_jobs_2017": wide[2017].values,
        "net_jobs_2023": wide[2023].values,
    })

    result["delta_net_jobs"] = (
        result["net_jobs_2023"] - result["net_jobs_2017"]
    )
    result["wac_2017"] = size["WAC"].reindex(wide.index).values
    result["rac_2017"] = size["RAC"].reindex(wide.index).values
    result["delta_pct_of_jobs"] = add_relative_change(result)
    return result


def add_relative_change(result):
    """Net-job change as a percent of the unit's 2017 jobs, counted from both sides.

    The denominator is WAC + RAC in 2017: jobs located in the unit plus jobs held by its
    residents. Dividing by WAC alone would explode for bedroom tracts with few workplaces.
    """
    size = result["wac_2017"] + result["rac_2017"]
    return 100 * result["delta_net_jobs"] / size.where(size > 0)


def main():
    county = pd.read_csv(
        TABLES / "daytime_county.csv",
        dtype={"county_fips": str}
    )
    city = pd.read_csv(
        TABLES / "hy2a_city_2017_2023.csv",
        dtype={"GEOID": str}
    )
    tract = pd.read_csv(
        TRACT_FILE,
        dtype={"tract_geoid": str}
    )

    county_result = compare_scale(
        county, "County", "county_fips",
        "net_jobs", "county_name"
    )
    city_result = compare_scale(
        city, "City", "GEOID",
        "net_jobs", "jurisdiction_name"
    )
    tract_result = compare_scale(
        tract, "Tract", "tract_geoid",
        "net_change"
    )

    all_results = pd.concat(
        [county_result, city_result, tract_result],
        ignore_index=True
    )

    summary = all_results.groupby("scale").agg(
        units=("unit_id", "count"),
        median_abs_change=("delta_net_jobs", lambda s: s.abs().median()),
        largest_gain=("delta_net_jobs", "max"),
        largest_loss=("delta_net_jobs", "min"),
        median_abs_pct=("delta_pct_of_jobs", lambda s: s.abs().median()),
        p90_abs_pct=("delta_pct_of_jobs", lambda s: s.abs().quantile(0.9)),
        share_over_10pct=("delta_pct_of_jobs", lambda s: (s.abs() > 10).mean() * 100),
    )

    TABLES.mkdir(parents=True, exist_ok=True)
    all_results.to_csv(TABLES / "maup_scale_comparison.csv", index=False)
    summary.to_csv(TABLES / "maup_summary.csv")

    plot_relative_change(all_results, summary, ROOT / "outputs" / "figures" / "fig_ck3_maup_scale_comparison.png")

    print(summary)
    print("CK3: MAUP comparison saved")


def plot_relative_change(results, summary, path, clip=40):
    """Strip plot: each unit's net-job change as a percent of its size, one row per scale."""
    import numpy as np
    from src.visualization.chart_style import INK, MUTED, PALETTE, apply_style, title_block, source_note, save

    order = ["County", "City", "Tract"]
    PLURAL = {"County": "counties", "City": "cities", "Tract": "tracts"}
    fig, ax = plt.subplots(figsize=(10, 5.6))
    fig.subplots_adjust(left=0.10, right=0.74, top=0.80, bottom=0.24)
    rng = np.random.default_rng(101)
    for row, scale in enumerate(order):
        values = results.loc[results["scale"] == scale, "delta_pct_of_jobs"].dropna()
        shown = values.clip(-clip, clip)
        jitter = rng.uniform(-0.22, 0.22, len(shown)) if scale != "County" else np.zeros(len(shown))
        alpha = 0.25 if scale == "Tract" else 0.7
        size = 10 if scale == "Tract" else 40
        ax.scatter(shown, row + jitter, s=size, alpha=alpha, color=PALETTE[0], linewidths=0)
        beyond = int((values.abs() > clip).sum())
        stats = summary.loc[scale]
        ax.annotate(
            f"{int(stats['units']):,} {PLURAL[scale]}\n"
            f"typical change: {stats['median_abs_pct']:.1f}%\n"
            f"more than 10%: {stats['share_over_10pct']:.0f}% of units"
            + (f"\n{beyond} beyond the \u00b1{clip}% edge" if beyond else ""),
            (clip, row), xytext=(14, 0), textcoords="offset points", va="center",
            fontsize=9, color=INK, annotation_clip=False,
        )
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.set_yticks(range(len(order)), order)
    ax.set_ylim(len(order) - 0.45, -0.55)
    ax.set_xlim(-clip, clip)
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:+.0f}%" if x else "0%")
    apply_style(ax, grid_axis="x")
    ax.set_xlabel("Change in net jobs, 2017 to 2023, as a percent of the unit's 2017 jobs", color=MUTED)
    title_block(
        fig,
        "The same job data at three scales: county, city and census tract, 2017-2023",
        "Each dot is one unit. Net jobs = jobs located there minus jobs held by its residents.",
    )
    source_note(
        fig,
        "Source: LEHD LODES8 WAC and RAC, primary jobs. Percent = change in net jobs divided by the unit's "
        "2017 jobs counted\nfrom both sides (WAC + RAC), so units of different size can be compared. "
        "\"Typical change\" is the median of the absolute percent.\nCities are the Bay Area's 101 incorporated cities. "
        "Dots past the edge are drawn at the edge.",
    )
    save(fig, path)


if __name__ == "__main__":
    main()
