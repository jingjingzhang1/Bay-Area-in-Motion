"""Who commutes to job centers, and Santa Clara's commuting shift: python -m src.analysis.commute_by_area_type

Uses the LODES OD files (California "main" files, primary jobs, JT01) and the CK1a tract
typology (job center / balanced area / bedroom community, 1.25 rule, recomputed each year).

1. outputs/tables/commutes_by_area_type.csv: for commutes with both home and work in the nine
   counties, the share ending in a job-center tract, and among those, the share starting in
   each area type. Job-center tracts hold most jobs, so the first share mostly restates that;
   the second (where their workers live) is the informative one.
2. outputs/tables/santa_clara_commute_flows_2019_2023.csv: jobs located in Santa Clara by the
   worker's home county, and Santa Clara residents' jobs by work county, 2019 and 2023
   (California home and work counties, not only the nine).
"""
import pandas as pd

from src.utils.config import BAY_AREA_COUNTIES, PROCESSED_DIR, TABLES_DIR, YEARS

TYPOLOGY = TABLES_DIR / "ck1a_job_center_typology.csv"
MIX_OUT = TABLES_DIR / "commutes_by_area_type.csv"
SC_OUT = TABLES_DIR / "santa_clara_commute_flows_2019_2023.csv"
SANTA_CLARA = "06085"
OTHER_COUNTIES = {"06077": "San Joaquin", "06087": "Santa Cruz", "06037": "Los Angeles",
                  "06069": "San Benito", "06099": "Stanislaus", "06067": "Sacramento", "06059": "Orange"}
COLUMNS = ["h_tract", "w_tract", "h_county", "w_county", "S000"]


def read_od(year):
    return pd.read_csv(PROCESSED_DIR / f"lodes_od_bay_area_{year}.csv.gz", usecols=COLUMNS,
                       dtype={"h_tract": str, "w_tract": str, "h_county": str, "w_county": str})


def area_type_mix(od, types):
    """Shares for one year. `types` maps tract id -> area type for that year."""
    inside = od[od.h_county.isin(BAY_AREA_COUNTIES) & od.w_county.isin(BAY_AREA_COUNTIES)]
    home, work = inside.h_tract.map(types), inside.w_tract.map(types)
    to_jc = inside.S000[work == "Job Center"]
    from_type = to_jc.groupby(home[work == "Job Center"]).sum()
    return {
        "commutes_in_region": int(inside.S000.sum()),
        "pct_ending_in_job_center": round(100 * to_jc.sum() / inside.S000.sum(), 1),
        "pct_of_those_from_bedroom": round(100 * from_type.get("Bedroom Community", 0) / to_jc.sum(), 1),
        "pct_of_those_from_balanced": round(100 * from_type.get("Balanced Area", 0) / to_jc.sum(), 1),
        "pct_of_those_from_job_center": round(100 * from_type.get("Job Center", 0) / to_jc.sum(), 1),
    }


def santa_clara_flows(od_by_year, start=2019, end=2023):
    names = {**BAY_AREA_COUNTIES, **OTHER_COUNTIES}
    rows = []
    for side, other, own in (("jobs in Santa Clara, by home county", "h_county", "w_county"),
                             ("Santa Clara residents, by work county", "w_county", "h_county")):
        counts = {y: od_by_year[y][od_by_year[y][own] == SANTA_CLARA].groupby(other).S000.sum() for y in (start, end)}
        table = pd.DataFrame(counts).fillna(0).astype(int)
        table["change"] = table[end] - table[start]
        table = table.sort_values(end, ascending=False).head(8)
        for county, r in table.iterrows():
            rows.append({"flow": side, "county": names.get(county, county), str(start): r[start],
                         str(end): r[end], "change": r["change"]})
    return pd.DataFrame(rows)


def main():
    typ = pd.read_csv(TYPOLOGY, dtype={"tract_geoid": str})
    od = {}
    mix = []
    for year in YEARS:
        od[year] = read_od(year)
        types = typ[typ.year == year].set_index("tract_geoid").tract_type
        mix.append({"year": year, **area_type_mix(od[year], types)})
    mix = pd.DataFrame(mix)
    mix.to_csv(MIX_OUT, index=False)
    flows = santa_clara_flows(od)
    flows.to_csv(SC_OUT, index=False)
    print(mix.to_string(index=False))
    print(flows.to_string(index=False))


if __name__ == "__main__":
    main()
