"""Clean LODES WAC (jobs by workplace) and RAC (jobs by residence) into one tract table (Happy Feng).

Steps (from Happy's LODES_WAC_RAC_Cleaning notebook):
1. keep blocks whose county is one of the nine Bay Area counties
   (2017: 252,128 -> 49,244 WAC blocks, 363,224 -> 62,832 RAC blocks);
2. sum all-jobs totals (C000, primary jobs JT01) from 2020 blocks to tracts;
3. also sum the three earnings bands (CE01 <= $1,250/month, CE02 $1,251-$3,333, CE03 > $3,333);
4. outer-join WAC and RAC; a tract missing on one side gets 0;
5. net_change = WAC - RAC.
Result: 1,765 tracts x 7 years = 12,355 rows; all 1,765 match TIGER 2020 tracts
(the other 7 TIGER tracts are water).
"""
from pathlib import Path

import pandas as pd

from src.utils.config import BAY_AREA_COUNTIES, RAW_DIR, WAC_RAC_TRACTS

RAW_PATTERN = "ca_{kind}_S000_JT01_{year}.csv.gz"   # in data/raw/lodes/


def raw_wac_rac_path(kind, year):
    return RAW_DIR / "lodes" / RAW_PATTERN.format(kind=kind, year=year)


def tract_totals(kind, year):
    """Sum C000 jobs from blocks to 2020 tracts for one file; keep Bay Area tracts only."""
    totals, _, kept = _tract_totals_with_counts(kind, year)
    return totals, kept


def _tract_totals_with_counts(kind, year):
    geo = "w_geocode" if kind == "wac" else "h_geocode"
    raw = pd.read_csv(
        raw_wac_rac_path(kind, year),
        usecols=[geo, "C000", "CE01", "CE02", "CE03"],
        dtype={geo: str}
    )
    raw_rows = len(raw)
    raw["tract_geoid"] = raw[geo].str[:11]
    raw = raw[raw["tract_geoid"].str[:5].isin(BAY_AREA_COUNTIES)]
    bands = ["C000", "CE01", "CE02", "CE03"]
    totals = raw.groupby("tract_geoid")[bands].sum()
    totals = totals.rename(columns=lambda c: kind.upper() if c == "C000" else f"{kind.upper()}_{c}")
    return totals, raw_rows, len(raw)


def clean_wac_rac(years, output_path=WAC_RAC_TRACTS):
    """Build the tract WAC/RAC table for all years and save it. Returns (table, row_log)."""
    frames, log = [], []
    for year in years:
        if not (raw_wac_rac_path("wac", year).exists() and raw_wac_rac_path("rac", year).exists()):
            print(f"MISSING raw WAC/RAC files for {year}")
            continue
        wac, wac_raw, wac_blocks = _tract_totals_with_counts("wac", year)
        rac, rac_raw, rac_blocks = _tract_totals_with_counts("rac", year)
        tracts = pd.concat([wac, rac], axis=1).fillna(0).astype(int).reset_index()
        tracts["net_change"] = tracts["WAC"] - tracts["RAC"]
        tracts["year"] = year
        tracts["county_fips"] = tracts["tract_geoid"].str[:5]
        frames.append(tracts)
        log.append({"year": year, "wac_raw_blocks": wac_raw, "wac_bay_blocks": wac_blocks,
                    "rac_raw_blocks": rac_raw, "rac_bay_blocks": rac_blocks,
                    "tracts": len(tracts)})
    if not frames:
        return None, pd.DataFrame(log)
    columns = ["tract_geoid", "WAC", "RAC", "net_change",
               "WAC_CE01", "WAC_CE02", "WAC_CE03", "RAC_CE01", "RAC_CE02", "RAC_CE03",
               "year", "county_fips"]
    table = pd.concat(frames, ignore_index=True)[columns]
    if output_path is None:  # Rebuild only the audit log; preserve the cached tract table.
        return table, pd.DataFrame(log)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(output_path, index=False)
    print(f"WAC/RAC: {len(table):,} tract-year rows saved to {Path(output_path).name}")
    return table, pd.DataFrame(log)
