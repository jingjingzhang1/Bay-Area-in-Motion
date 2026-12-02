"""San Joaquin residents with jobs in the nine Bay Area counties: python -m src.analysis.san_joaquin_commuters

Why San Joaquin is in H2: many of its residents hold Bay Area jobs. This counts LODES primary
jobs (JT01) held by San Joaquin residents (home county 06077) at workplaces in the nine
counties, by year and work county, and the share in the high earnings band (SE03, over
$3,333 a month, nominal). LODES places each job at the employer's address, so a San Joaquin
resident who works from home for a Bay Area employer still counts here.
Reads data/processed/lodes_od_bay_area_{year}.csv.gz, writes
outputs/tables/san_joaquin_bay_area_commuters.csv.
"""
import pandas as pd

from src.utils.config import BAY_AREA_COUNTIES, PROCESSED_DIR, TABLES_DIR, YEARS

SAN_JOAQUIN = "06077"
OUTPUT = TABLES_DIR / "san_joaquin_bay_area_commuters.csv"
COLUMNS = ["h_county", "w_county", "S000", "SE03"]


def commuters(od, year):
    """One row per Bay Area work county plus a nine-county total for one year of OD rows."""
    rows = od[(od.h_county == SAN_JOAQUIN) & od.w_county.isin(BAY_AREA_COUNTIES)]
    by_county = rows.groupby("w_county")[["S000", "SE03"]].sum()
    by_county.index = by_county.index.map(BAY_AREA_COUNTIES)
    by_county.loc["Nine Bay Area counties"] = by_county.sum()
    out = by_county.rename(columns={"S000": "jobs", "SE03": "high_earnings_jobs"}).reset_index(names="work_county")
    out.insert(0, "year", year)
    out["high_earnings_pct"] = (100 * out.high_earnings_jobs / out.jobs).round(1)
    return out


def load_year(year):
    parts = pd.read_csv(PROCESSED_DIR / f"lodes_od_bay_area_{year}.csv.gz", usecols=COLUMNS,
                        dtype={"h_county": str, "w_county": str}, chunksize=2_000_000)
    return pd.concat(p[p.h_county == SAN_JOAQUIN] for p in parts)


def main():
    table = pd.concat(commuters(load_year(y), y) for y in YEARS)
    table.to_csv(OUTPUT, index=False)
    total = table[table.work_county == "Nine Bay Area counties"].set_index("year")
    print(total[["jobs", "high_earnings_pct"]].to_string())


if __name__ == "__main__":
    main()
