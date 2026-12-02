"""Charts from the LODES OD and WAC/RAC data."""
import textwrap

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from src.utils.config import PRE_COVID_YEAR
from src.utils.helpers import tract_number, set_chart_style, add_caption, save_figure

set_chart_style()


def finding_title(ax, text, width=62):
    """Bold, left-aligned title that states the finding."""
    ax.set_title(textwrap.fill(text, width), loc="left", fontsize=12, fontweight="bold")


def corridor_finding(corr_wide, n):
    """Title text from the data: largest corridor, and the top-n corridor that fell furthest below 2019."""
    top = corr_wide.head(n)
    last = corr_wide.columns.max()
    name = top.index[0]
    text = f"{name} is the largest commute between counties, at {int(top.iloc[0][last]):,} workers in {last}"
    if PRE_COVID_YEAR in top.columns:
        change = (top[last] / top[PRE_COVID_YEAR] - 1) * 100
        worst = change.idxmin()
        text += f"; {worst} is {abs(change[worst]):.0f}% {'below' if change[worst] < 0 else 'above'} its {PRE_COVID_YEAR} level"
    return text


def plot_top_corridors(corr_wide, n=8, name="fig_od_top_corridors_by_year.png"):
    """Line chart of the n largest county-to-county corridors over time."""
    years = list(corr_wide.columns)
    fig, ax = plt.subplots(figsize=(8, 5))
    for corridor, row in corr_wide.head(n).iterrows():
        ax.plot(years, row.values / 1000, marker="o", lw=1.8, label=corridor)
    finding_title(ax, corridor_finding(corr_wide, n))
    ax.set_xlabel("Year")
    ax.set_ylabel("Commuters (thousands of jobs)")
    ax.set_xticks(years)
    ax.legend(fontsize=8, frameon=False, loc="center left", bbox_to_anchor=(1.01, 0.5))
    add_caption(fig, f"Source: LEHD LODES8 origin-destination files (main jobs), {years[0]}-{years[-1]}.\n"
                     f"Scope: the {n} largest corridors; home and work are in two different Bay Area counties, and the direction is home county to work county.\n"
                     "Caveat: LODES places jobs at the employer's address, so remote workers are still counted there, and 2020 is a pandemic year.")
    return save_figure(fig, name)


def gain_loss_finding(chg, n, start, end):
    """Title text from the data: the two counties holding most of the n largest gains and losses."""
    gains, losses = chg.nlargest(n, "delta_net_jobs"), chg.nsmallest(n, "delta_net_jobs")
    both = pd.concat([gains, losses])["county_name"].value_counts()
    first, second = both.index[:2]
    g = int(gains["county_name"].isin([first, second]).sum())
    l = int(losses["county_name"].isin([first, second]).sum())
    return (f"{first} and {second} hold {g} of the {n} largest gains and {l} of the {n} largest losses "
            f"in net daytime jobs, {start}-{end}")


# Approximate area names for the tracts that appear among the largest gains and losses, read
# from each tract's location (tract internal point) on a map. Tracts not listed keep only
# their county and tract number.
TRACT_AREAS = {
    "06085508102": "Cupertino, east", "06085508101": "Cupertino, west",
    "06075012405": "Civic Center, SF", "06075017700": "Mission / SoMa West, SF",
    "06075030101": "Inner Sunset, SF", "06075061503": "SoMa / Transbay, SF",
    "06075061507": "Rincon Hill, SF", "06075017801": "SoMa, SF",
    "06085513000": "Stanford campus", "06085511608": "Stanford campus, west",
    "06085511609": "Stanford medical area", "06085511705": "Stanford Research Park",
    "06001422400": "Downtown Berkeley", "06001982100": "UC Berkeley campus",
    "06081611700": "Menlo Park bayfront", "06085505202": "Santa Clara, north",
    "06085505006": "North San Jose", "06085500200": "San Jose, north of downtown",
    "06095253300": "near Dixon", "06001440301": "Union City",
}


def plot_tract_gain_loss(chg, start, end, n=10, name="fig_lodes_tract_gain_loss.png"):
    """Horizontal bars for the n tracts with the largest gain and the n with the largest loss in net jobs."""
    d = pd.concat([chg.nlargest(n, "delta_net_jobs"), chg.nsmallest(n, "delta_net_jobs")])
    def label(row):
        place = TRACT_AREAS.get(row["tract_geoid"])
        tract = f'{row["county_name"]} {tract_number(row["tract_geoid"])}'
        return f"{place} ({tract})" if place else f'{row["county_name"]}, tract {tract_number(row["tract_geoid"])}'
    d = d.assign(label=d.apply(label, axis=1))
    d = d.sort_values("delta_net_jobs")
    colors = np.where(d["delta_net_jobs"] >= 0, "#1f77b4", "#e08214")
    fig, ax = plt.subplots(figsize=(8, 7))
    ax.barh(d["label"], d["delta_net_jobs"] / 1000, color=colors)
    ax.axvline(0, color="black", lw=0.8)
    finding_title(ax, gain_loss_finding(chg, n, start, end))
    ax.set_xlabel(f"Change in net jobs, {start} to {end} (thousands; jobs at work minus jobs at home)")
    ax.set_ylabel("Area (county and census tract number)")
    add_caption(fig, f"Source: LEHD LODES8 WAC and RAC, {start} and {end}. Net jobs = jobs located in the tract (WAC) minus employed residents (RAC).\n"
                     f"Scope: the {n} largest gains (blue) and the {n} largest losses (orange) among all Bay Area census tracts.\n"
                     "Caveat: a large gain next to a large loss can reflect an employer's address being coded to a different tract, not new jobs. Area names are approximate.")
    return save_figure(fig, name)
