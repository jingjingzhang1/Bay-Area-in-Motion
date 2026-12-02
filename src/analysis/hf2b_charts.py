"""Render the three H3 figures from the HF2a county period means."""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PERIODS = ["pre", "during", "post"]
BANDS = {
    "CE01": ("Low · $1,250 or less", "#a54d13"),
    "CE02": (r"Middle · \$1,251–\$3,333", "#227560"),
    "CE03": ("High · More than $3,333", "#34558a"),
}
SOURCE = ("Source: LEHD LODES8 WAC and RAC, 2017–2023, nine Bay Area counties. Net jobs = workplace jobs "
          "(WAC) minus jobs held by residents (RAC).\nEarnings bands are nominal monthly earnings, so wage "
          "growth can move jobs into a higher band. Each year has equal weight within its period.")
# Matplotlib scatter sizes are areas in points squared.
JOBS_PER_POINT_SQUARED = 6500


def trends(means):
    regional = means.groupby(["earnings_band", "period"])[
        ["mean_annual_net_jobs", "mean_annual_rac_jobs"]
    ].sum()
    fig, ax = plt.subplots(figsize=(11, 5))
    fig.subplots_adjust(right=.63, left=.11, bottom=.17, top=.85)
    for band, (label, color) in BANDS.items():
        rows = regional.loc[band].loc[PERIODS]
        ax.plot(range(3), rows.mean_annual_net_jobs, color=color,
                label=f"{band}   {label}")
        ax.scatter(range(3), rows.mean_annual_net_jobs,
                   s=rows.mean_annual_rac_jobs / JOBS_PER_POINT_SQUARED,
                   color=color, linewidths=0, zorder=3)
    fig.legend(handles=ax.lines, title="LODES monthly earnings", loc="upper left",
               bbox_to_anchor=(1.03, 1), bbox_transform=ax.transAxes, frameon=False)
    counts = [500_000, 1_500_000, 2_500_000]
    handles = [ax.scatter([], [], s=n / JOBS_PER_POINT_SQUARED,
                          color="#687787", linewidths=0) for n in counts]
    ax.legend(handles, [f"{n / 1e6:g} million" for n in counts],
              title="Mean annual RAC jobs\n(circle area)", labelspacing=1.1,
              loc="upper left", bbox_to_anchor=(1.03, .52), frameon=False)
    ax.set(xticks=range(3), xticklabels=["Pre\n2017–19", "During\n2020–21", "Post\n2022–23"],
           ylabel="Mean annual net jobs (WAC − RAC)", ylim=(0, None), xlim=(-.17, 2.17))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.grid(axis="y", alpha=.18)
    ax.set_title("High-earnings jobs drove the Bay Area's growing job surplus; lower bands shrank",
                 loc="left", pad=16)
    fig.text(.11, .01, SOURCE, fontsize=8, color="#555f68", va="bottom")
    return fig


def county_levels(means):
    high = means[means.earnings_band == "CE03"].pivot(
        index="county_name", columns="period", values="mean_annual_net_jobs"
    ).sort_values("post")
    fig, ax = plt.subplots(figsize=(9, 5.6))
    y = range(len(high))
    ax.hlines(y, high.pre, high.post, color="#a3adb5", linewidth=2)
    ax.scatter(high.pre, y, marker="|", s=125, color="#994817", label="Pre  2017–19", zorder=3)
    ax.scatter(high.post, y, s=36, color="#34558a", label="Post  2022–23", zorder=2)
    ax.set(yticks=list(y), yticklabels=high.index, xlabel="Mean annual net jobs (WAC − RAC)")
    ax.axvline(0, color="#65717a", linewidth=.9)
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.grid(axis="x", alpha=.18)
    ax.set_title("San Francisco and Santa Clara gained the most high-earnings jobs;\n"
                 "Contra Costa and Solano fell further behind", loc="left", pad=14)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout(rect=(0, .08, 1, 1))
    fig.text(.01, .005, SOURCE, fontsize=7.5, color="#555f68", va="bottom")
    return fig


def county_changes(means):
    levels = means.pivot(index=["county_name", "earnings_band"], columns="period",
                         values="mean_annual_net_jobs")
    delta = (levels.post - levels.pre).unstack()[list(BANDS)].sort_values("CE03", ascending=False)
    limit = delta.abs().max().max()
    fig, ax = plt.subplots(figsize=(7.8, 5.8))
    im = ax.imshow(delta, cmap="RdBu", vmin=-limit, vmax=limit, aspect="auto")
    for i, row in enumerate(delta.to_numpy()):
        for j, value in enumerate(row):
            ax.text(j, i, f"{value:+,.0f}", ha="center", va="center",
                    color="white" if abs(value) > .55 * limit else "#17232b")
    ax.set(xticks=range(3), xticklabels=["CE01 · Low", "CE02 · Middle", "CE03 · High"],
           yticks=range(len(delta)), yticklabels=delta.index)
    ax.tick_params(length=0, pad=8)
    ax.xaxis.tick_top()
    ax.set_title("Job-center counties gained high-earnings jobs while their lower bands\n"
                 "shrank; Contra Costa and Solano show the reverse\n"
                 "Change in mean annual net jobs, 2022–23 minus 2017–19", loc="left", pad=15)
    fig.colorbar(im, ax=ax, shrink=.8, label="Change in jobs",
                 format=StrMethodFormatter("{x:,.0f}"))
    fig.tight_layout(rect=(0, .1, 1, 1))
    fig.text(.01, .005, SOURCE, fontsize=7, color="#555f68", va="bottom", wrap=True)
    return fig


def main():
    means = pd.read_csv(ROOT / "outputs/tables/hf2a_county_period_means.csv")
    output = ROOT / "outputs/figures"
    output.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.axisbelow": True, "axes.titleweight": "bold"}):
        for name, chart in [("earnings_trends", trends), ("high_earnings_counties", county_levels),
                            ("county_changes", county_changes)]:
            fig = chart(means)
            fig.savefig(output / f"hf2b_{name}.png", dpi=300, bbox_inches="tight")
            plt.close(fig)


if __name__ == "__main__":
    main()
