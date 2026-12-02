"""ACS margins of error for the H2 county comparison: python -m src.analysis.acs_moe

ACS 1-year figures are survey estimates. The Census Bureau publishes a 90% margin of error
(MOE) for each one. This script carries those MOEs into the numbers H2 uses:

* work-from-home share = work_from_home / workers_residence
  (MOE of a proportion, Census ACS handbook formula; falls back to the ratio formula
  if the value under the square root is negative)
* ACS daytime estimate = population + workers_workplace - workers_residence
  (MOE of a sum: square root of the sum of squared MOEs; county population totals are
  controlled to official estimates and have no published MOE, so they count as 0)
* gap = ACS daytime estimate - LODES daytime estimate (LODES is an administrative count
  with no sampling error, so the gap has the same MOE as the ACS estimate)
* change in the gap, 2019 to 2023: square root of the sum of the two squared MOEs

A difference is called "beyond the MOE" when its absolute size is larger than its MOE.
That is the usual 90% test; it ignores the correlation between years, so it is approximate.
Reads outputs/tables/hy2a_county_2017_2023.csv, writes outputs/tables/h2_acs_moe_2019_2023.csv.
"""
import numpy as np
import pandas as pd

from src.utils.config import TABLES_DIR

SOURCE = TABLES_DIR / "hy2a_county_2017_2023.csv"
OUTPUT = TABLES_DIR / "h2_acs_moe_2019_2023.csv"
BEFORE, AFTER = 2019, 2023


def share_moe(part, part_moe, total, total_moe):
    """90% MOE of part / total for a proportion (ACS handbook), in percentage points."""
    p = part / total
    under = part_moe ** 2 - p ** 2 * total_moe ** 2
    under = np.where(under < 0, part_moe ** 2 + p ** 2 * total_moe ** 2, under)
    return 100 * np.sqrt(under) / total


def sum_moe(*moes):
    """90% MOE of a sum or difference of estimates."""
    return np.sqrt(sum(np.nan_to_num(np.asarray(m, float)) ** 2 for m in moes))


def moe_table(panel):
    rows = panel[panel["year"].isin([BEFORE, AFTER])].copy()
    rows["wfh_pct_moe"] = share_moe(rows.work_from_home, rows.work_from_home_moe,
                                    rows.workers_residence, rows.workers_residence_moe)
    rows["acs_daytime_moe"] = sum_moe(rows.population_moe, rows.workers_workplace_moe, rows.workers_residence_moe)
    rows["gap"] = rows.daytime_proxy_acs - rows.daytime_proxy_lodes
    wide = rows.pivot(index="county_name", columns="year",
                      values=["work_from_home_pct", "wfh_pct_moe", "daytime_proxy_acs", "acs_daytime_moe",
                              "daytime_proxy_lodes", "gap"])
    out = pd.DataFrame(index=wide.index)
    for y in (BEFORE, AFTER):
        out[f"wfh_pct_{y}"] = wide[("work_from_home_pct", y)].round(1)
        out[f"wfh_pct_moe_{y}"] = wide[("wfh_pct_moe", y)].round(1)
    out["wfh_rise_beyond_moe"] = ((out[f"wfh_pct_{AFTER}"] - out[f"wfh_pct_{BEFORE}"]).abs()
                                  > np.sqrt(out[f"wfh_pct_moe_{BEFORE}"] ** 2 + out[f"wfh_pct_moe_{AFTER}"] ** 2))
    for y in (BEFORE, AFTER):
        out[f"acs_daytime_{y}"] = wide[("daytime_proxy_acs", y)].round(0).astype(int)
        out[f"lodes_daytime_{y}"] = wide[("daytime_proxy_lodes", y)].round(0).astype(int)
        out[f"gap_{y}"] = wide[("gap", y)].round(0).astype(int)
        out[f"gap_moe_{y}"] = wide[("acs_daytime_moe", y)].round(0).astype(int)
        out[f"gap_beyond_moe_{y}"] = out[f"gap_{y}"].abs() > out[f"gap_moe_{y}"]
    out["gap_change"] = out[f"gap_{AFTER}"] - out[f"gap_{BEFORE}"]
    out["gap_change_moe"] = np.sqrt(out[f"gap_moe_{BEFORE}"] ** 2 + out[f"gap_moe_{AFTER}"] ** 2).round(0).astype(int)
    out["gap_change_beyond_moe"] = out.gap_change.abs() > out.gap_change_moe
    return out.sort_values(f"gap_{AFTER}").reset_index()


def main():
    panel = pd.read_csv(SOURCE, dtype={"county_fips": str})
    table = moe_table(panel)
    table.to_csv(OUTPUT, index=False)
    print(table[["county_name", f"wfh_pct_{AFTER}", f"wfh_pct_moe_{AFTER}", f"gap_{AFTER}", f"gap_moe_{AFTER}",
                 f"gap_beyond_moe_{AFTER}", "gap_change", "gap_change_moe", "gap_change_beyond_moe"]].to_string(index=False))


if __name__ == "__main__":
    main()
