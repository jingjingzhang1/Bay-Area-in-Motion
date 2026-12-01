"""CK1c table: how many tracts changed job-center class between 2017 and 2023, by county.

python -m src.analysis.job_center_flips

Reads the CK1a tract typology (outputs/tables/ck1a_job_center_typology.csv) and writes
outputs/tables/ck1c_county_flips_2017_2023.csv. A tract "changed" when its class
(Job Center, Balanced Area or Bedroom Community) in 2023 differs from 2017.
"""
import pandas as pd

from src.utils.config import BAY_AREA_COUNTIES, TABLES_DIR

TYPOLOGY = TABLES_DIR / "ck1a_job_center_typology.csv"
OUTPUT = TABLES_DIR / "ck1c_county_flips_2017_2023.csv"
JOB_CENTER = "Job Center"


def county_flip_table(typology, start=2017, end=2023):
    """One row per county plus a Bay Area total, sorted by change rate (highest first)."""
    def year(y):
        sub = typology[typology["year"] == y].set_index("tract_geoid")
        return sub["tract_type"], sub["county_fips"].astype(str).str.zfill(5)

    before, county = year(start)
    after, _ = year(end)
    if set(before.index) != set(after.index):
        raise ValueError("Tracts differ between the two years")
    tracts = pd.DataFrame({"before": before, "after": after.reindex(before.index),
                           "county": county.map(BAY_AREA_COUNTIES)})
    if tracts["county"].isna().any():
        raise ValueError("Tract outside the nine counties")

    def summarise(group):
        changed = group["before"] != group["after"]
        return pd.Series({
            "tracts": len(group),
            "changed": int(changed.sum()),
            "change_rate_pct": round(100 * changed.mean(), 1),
            "stopped_being_job_center": int(((group["before"] == JOB_CENTER) & (group["after"] != JOB_CENTER)).sum()),
            "became_job_center": int(((group["before"] != JOB_CENTER) & (group["after"] == JOB_CENTER)).sum()),
            f"job_centers_{start}": int((group["before"] == JOB_CENTER).sum()),
            f"job_centers_{end}": int((group["after"] == JOB_CENTER).sum()),
        })

    rows = tracts.groupby("county").apply(summarise).sort_values(["change_rate_pct", "changed"], ascending=False)
    rows.loc["Bay Area (nine counties)"] = summarise(tracts)
    rows.index.name = "county"
    counts = [c for c in rows.columns if c != "change_rate_pct"]
    rows[counts] = rows[counts].astype(int)
    return rows.reset_index()


def main():
    typology = pd.read_csv(TYPOLOGY, dtype={"tract_geoid": str, "county_fips": str})
    table = county_flip_table(typology)
    table.to_csv(OUTPUT, index=False)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
