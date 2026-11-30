"""Small-multiple chart of inbound vs outbound commuters: python -m src.visualization.plot_inbound_outbound"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.utils.config import FIGURES_DIR, TABLES_DIR

INBOUND, OUTBOUND = "#0b7f7a", "#d9731a"
TITLE = ("San Francisco still draws the most workers from other counties,\n"
         "but its inbound commuters were 4% lower in 2023 than in 2019")
CAPTION = ("Source: LEHD LODES origin-destination files (main jobs), 2017-2023. Scope: commutes with home and work both in the nine Bay Area "
           "counties; workers who live or work outside them are excluded.\nEach panel has its own vertical scale. Caveat: LODES counts jobs by workplace address, so remote "
           "workers are still counted where their employer's site is, and 2020 is a pandemic year.")
OUTPUT = FIGURES_DIR / "fig_inbound_outbound_by_county.png"


def draw(table, path=OUTPUT):
    order = table[table.year == table.year.max()].assign(total=lambda d: d.inbound + d.outbound) \
        .sort_values("total", ascending=False).county.tolist()
    fig, axes = plt.subplots(3, 3, figsize=(12, 10.5), sharex=True)
    for ax, county in zip(axes.ravel(), order):
        d = table[table.county == county].sort_values("year")
        ax.plot(d.year, d.inbound, color=INBOUND, lw=2.2, marker="o", ms=3.5)
        ax.plot(d.year, d.outbound, color=OUTBOUND, lw=2.2, marker="o", ms=3.5)
        ax.set_ylim(0, max(d.inbound.max(), d.outbound.max()) * 1.18)
        ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:.0f}k")
        ax.set_title(county, loc="left", fontsize=11, fontweight="bold")
        last = d.iloc[-1]
        net = int(last.net_inbound)
        ax.text(0.98, 0.04, f"2023 net: {net:+,}", transform=ax.transAxes, ha="right", fontsize=8.5, color="#444")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.25)
        ax.set_xticks([2017, 2019, 2021, 2023])
    handles = [plt.Line2D([], [], color=INBOUND, lw=2.2), plt.Line2D([], [], color=OUTBOUND, lw=2.2)]
    fig.legend(handles, ["Inbound: work here, live in another Bay Area county",
                         "Outbound: live here, work in another Bay Area county"],
               loc="upper center", bbox_to_anchor=(.5, .915), ncol=2, frameon=False, fontsize=10)
    fig.suptitle(TITLE, x=.01, ha="left", fontsize=15, fontweight="bold", y=.985)
    fig.text(.01, .012, CAPTION, fontsize=8, color="#555", va="bottom")
    fig.tight_layout(rect=(0, .06, 1, .89))
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    table = pd.read_csv(TABLES_DIR / "inbound_outbound_county.csv", dtype={"county_fips": str})
    draw(table)
    print("wrote", OUTPUT)


if __name__ == "__main__":
    main()
