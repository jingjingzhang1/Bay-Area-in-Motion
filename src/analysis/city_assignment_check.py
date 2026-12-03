"""How many tracts cross a city line, and what a whole-tract rule would misplace.

Our city figures add up census blocks with LEHD's block-to-place crosswalk (src/analysis/hy2a.py).
2020 census blocks nest inside places, so every job lands in the city that contains it.
The course labs assign a whole tract to one place instead: by its centroid (Lab 7) or by the
place covering the largest share of it (Lab 9). This script measures what any whole-tract rule
would cost: it gives each tract to the place holding most of its jobs, which is the best a
whole-tract rule can do for job counts, and counts the jobs that end up in the wrong place.

Run: python -m src.analysis.city_assignment_check
"""

import pandas as pd

from src.utils.config import BAY_AREA_COUNTIES, RAW_DIR, RAW_XWALK, TABLES_DIR

YEAR = 2023


def load_crosswalk():
    """Bay Area 2020 blocks with their place code (stplc); '99999' style codes mean outside any place."""
    xwalk = pd.read_csv(RAW_XWALK, usecols=["tabblk2020", "cty", "stplc"], dtype=str)
    xwalk = xwalk[xwalk["cty"].isin(BAY_AREA_COUNTIES)].copy()
    xwalk["tract_geoid"] = xwalk["tabblk2020"].str[:11]
    return xwalk


def whole_tract_cost(blocks, jobs_column="jobs"):
    """Summarize tracts split across places and jobs a best-case whole-tract rule misplaces.

    blocks: one row per block with tract_geoid, stplc and a job count.
    """
    by_place = blocks.groupby(["tract_geoid", "stplc"], as_index=False)[jobs_column].sum()
    places_per_tract = by_place.groupby("tract_geoid")["stplc"].nunique()
    kept = (by_place.sort_values(jobs_column, ascending=False)
            .drop_duplicates("tract_geoid")[jobs_column].sum())
    total = by_place[jobs_column].sum()
    return {
        "tracts": int(len(places_per_tract)),
        "tracts_in_more_than_one_place": int((places_per_tract > 1).sum()),
        "pct_tracts_split": round(100 * (places_per_tract > 1).mean(), 1),
        "jobs": int(total),
        "jobs_misplaced_by_best_whole_tract_rule": int(total - kept),
        "pct_jobs_misplaced": round(100 * (total - kept) / total, 1) if total else 0.0,
    }


def main(year=YEAR):
    xwalk = load_crosswalk()
    rows = []
    for kind, column in (("wac", "w_geocode"), ("rac", "h_geocode")):
        jobs = pd.read_csv(RAW_DIR / "lodes" / f"ca_{kind}_S000_JT01_{year}.csv.gz",
                           usecols=[column, "C000"], dtype={column: str})
        blocks = xwalk.merge(jobs, left_on="tabblk2020", right_on=column, how="left",
                             validate="one_to_one")
        blocks["jobs"] = blocks["C000"].fillna(0)   # LODES omits blocks with no jobs
        rows.append({"year": year, "side": "jobs located here (WAC)" if kind == "wac"
                     else "jobs held by residents (RAC)", **whole_tract_cost(blocks)})
    table = pd.DataFrame(rows)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(TABLES_DIR / "city_assignment_check.csv", index=False)
    print(table.to_string(index=False))
    return table


if __name__ == "__main__":
    main()
