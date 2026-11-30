"""Inbound vs outbound commuters by county, 2017-2023: python -m src.analysis.inbound_outbound

Inbound  = workers who work in the county but live in a different Bay Area county.
Outbound = workers who live in the county but work in a different Bay Area county.
Both count only commutes where home and work are in the nine counties (LODES OD, main jobs).
"""
import pandas as pd

from src.data.load_data import iter_od
from src.utils.config import BAY_AREA_COUNTIES, TABLES_DIR, YEARS

OUTPUT = TABLES_DIR / "inbound_outbound_county.csv"


def county_pairs(year):
    """Commuters for each home county / work county pair in one year."""
    parts = [c.groupby(["h_county", "w_county"], as_index=False)["S000"].sum() for c in iter_od(year)]
    return pd.concat(parts).groupby(["h_county", "w_county"], as_index=False)["S000"].sum()


def inbound_outbound(pairs):
    """One row per county from a home/work county pair table (one year)."""
    bay = pairs[pairs.h_county.isin(BAY_AREA_COUNTIES) & pairs.w_county.isin(BAY_AREA_COUNTIES)]
    cross = bay[bay.h_county != bay.w_county]
    same = bay[bay.h_county == bay.w_county].set_index("h_county")["S000"]
    out = cross.groupby("h_county")["S000"].sum().rename("outbound")
    inn = cross.groupby("w_county")["S000"].sum().rename("inbound")
    frame = pd.concat([inn, out, same.rename("stay")], axis=1).reindex(list(BAY_AREA_COUNTIES)).fillna(0).astype(int)
    frame["net_inbound"] = frame.inbound - frame.outbound
    frame.index.name = "county_fips"
    return frame.reset_index()


def build(years=YEARS):
    pieces = []
    for year in years:
        frame = inbound_outbound(county_pairs(year))
        frame.insert(0, "year", year)
        pieces.append(frame)
    table = pd.concat(pieces, ignore_index=True)
    table.insert(2, "county", table.county_fips.map(BAY_AREA_COUNTIES))
    return table


def main():
    table = build()
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUTPUT, index=False)
    print(table[table.year.isin([2017, 2019, 2023])].to_string(index=False))


if __name__ == "__main__":
    main()
