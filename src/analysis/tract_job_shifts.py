"""Evidence for the tract gain/loss read-out: python -m src.analysis.tract_job_shifts

Two tables, both from the LODES WAC/RAC tract table (primary jobs):

1. outputs/tables/county_net_jobs_2017_2023.csv: jobs located in each county (WAC), its
   residents holding jobs (RAC) and net jobs (WAC - RAC) in 2017, 2019 and 2023. It shows
   whether a county gained or lost net jobs overall, which the tract chart cannot.
2. outputs/tables/tract_job_shift_pairs.csv: pairs of tracts in the same area where one lost
   and the other gained a similar number of jobs located there in the same year. Same-year,
   similar-size moves point to jobs being recorded at a different address (an employer moving
   or changing how it reports), not jobs appearing or disappearing.
"""
import pandas as pd

from src.utils.config import BAY_AREA_COUNTIES, PROCESSED_DIR, TABLES_DIR
from src.visualization.plot_od import TRACT_AREAS

TRACTS = PROCESSED_DIR / "lodes_wac_rac_tracts_2017_2023.csv"
COUNTY_OUT = TABLES_DIR / "county_net_jobs_2017_2023.csv"
PAIRS_OUT = TABLES_DIR / "tract_job_shift_pairs.csv"
YEARS = (2017, 2019, 2023)
# (tract that lost jobs, tract that gained jobs, year of the move), chosen from the
# largest gains and losses in the tract chart. The UC Berkeley campus loss (2019) and the
# downtown Berkeley gain (2021) are not in the same year, so they are not listed.
PAIRS = [
    ("06085508101", "06085508102", 2018),   # Cupertino west -> east
    ("06085511705", "06085513000", 2020),   # Stanford Research Park -> Stanford campus
    ("06085511608", "06085511609", 2023),   # Stanford campus west -> medical area
    ("06075017700", "06075030101", 2021),   # Mission / SoMa West -> Inner Sunset
    ("06075017700", "06075012405", 2023),   # Mission / SoMa West -> Civic Center
]


def county_net_jobs(tracts):
    t = tracts[tracts["year"].isin(YEARS)].assign(county=lambda d: d.tract_geoid.str[:5].map(BAY_AREA_COUNTIES))
    g = t.groupby(["county", "year"])[["WAC", "RAC"]].sum().unstack("year")
    out = pd.DataFrame(index=g.index)
    for y in YEARS:
        out[f"jobs_{y}"] = g[("WAC", y)]
        out[f"working_residents_{y}"] = g[("RAC", y)]
        out[f"net_jobs_{y}"] = g[("WAC", y)] - g[("RAC", y)]
    out["change_jobs_2017_2023"] = out.jobs_2023 - out.jobs_2017
    out["change_working_residents_2017_2023"] = out.working_residents_2023 - out.working_residents_2017
    out["change_net_jobs_2017_2023"] = out.net_jobs_2023 - out.net_jobs_2017
    out["change_jobs_2019_2023"] = out.jobs_2023 - out.jobs_2019
    return out.astype(int).sort_values("change_net_jobs_2017_2023", ascending=False).reset_index()


def job_shift_pairs(tracts, pairs=PAIRS):
    wac = tracts.pivot(index="tract_geoid", columns="year", values="WAC")
    rows = []
    for lost, gained, year in pairs:
        rows.append({
            "year": year,
            "tract_lost": lost, "area_lost": TRACT_AREAS.get(lost, ""),
            "jobs_change_lost": int(wac.loc[lost, year] - wac.loc[lost, year - 1]),
            "tract_gained": gained, "area_gained": TRACT_AREAS.get(gained, ""),
            "jobs_change_gained": int(wac.loc[gained, year] - wac.loc[gained, year - 1]),
        })
    return pd.DataFrame(rows)


def main():
    tracts = pd.read_csv(TRACTS, dtype={"tract_geoid": str})
    county = county_net_jobs(tracts)
    county.to_csv(COUNTY_OUT, index=False)
    pairs = job_shift_pairs(tracts)
    pairs.to_csv(PAIRS_OUT, index=False)
    print(county[["county", "change_jobs_2017_2023", "change_working_residents_2017_2023", "change_net_jobs_2017_2023"]].to_string(index=False))
    print(pairs.to_string(index=False))


if __name__ == "__main__":
    main()
