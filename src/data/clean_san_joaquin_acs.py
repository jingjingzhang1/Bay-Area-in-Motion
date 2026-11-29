"""Load downloaded ACS 1-year county tables for the San Joaquin comparison."""
from pathlib import Path

import pandas as pd

from src.utils.config import RAW_DIR

SAN_JOAQUIN_FIPS = "06077"
SAN_JOAQUIN_NAME = "San Joaquin"
SAN_JOAQUIN_ACS_YEARS = [year for year in range(2017, 2025) if year != 2020]
SAN_JOAQUIN_ACS_DIR = RAW_DIR / "acs" / "san_joaquin"

TABLE_VARIABLES = {
    "B01003": {"B01003_001E": "population", "B01003_001M": "population_moe"},
    "B08301": {
        "B08301_001E": "workers_residence",
        "B08301_001M": "workers_residence_moe",
        "B08301_021E": "work_from_home",
        "B08301_021M": "work_from_home_moe",
    },
    "B08604": {"B08604_001E": "workers_workplace", "B08604_001M": "workers_workplace_moe"},
}
METRICS = ["population", "workers_residence", "work_from_home", "workers_workplace"]
MOE_COLUMNS = [
    "population_moe", "workers_residence_moe", "work_from_home_moe", "workers_workplace_moe",
]
MISSING_SENTINELS = {"", "-", "*****"}


def _read_estimates(year, table, variables, data_dir):
    path = Path(data_dir) / f"ACSDT1Y{year}.{table}-Data.csv"
    if not path.exists():
        raise FileNotFoundError(f"Missing downloaded ACS table: {path}")
    frame = pd.read_csv(path, dtype=str)
    if not {"GEO_ID", "NAME", *variables}.issubset(frame.columns):
        raise ValueError(f"Unexpected columns in ACS table: {path}")
    row = frame.loc[frame["GEO_ID"].eq(f"0500000US{SAN_JOAQUIN_FIPS}")]
    if len(row) != 1 or row.iloc[0]["NAME"] != f"{SAN_JOAQUIN_NAME} County, California":
        raise ValueError(f"Expected one San Joaquin County row in ACS table: {path}")

    estimates = {}
    for variable, output in variables.items():
        value = row.iloc[0][variable]
        number = pd.to_numeric(value, errors="coerce")
        if pd.isna(number) and value not in MISSING_SENTINELS:
            raise ValueError(f"Unexpected ACS value for {variable} in {path}: {value!r}")
        estimates[output] = number if pd.notna(number) and number >= 0 else float("nan")
    return estimates


def load_san_joaquin_acs(years=SAN_JOAQUIN_ACS_YEARS, data_dir=SAN_JOAQUIN_ACS_DIR):
    """Return one normalized county row per downloaded ACS year, with published MOEs."""
    invalid_years = set(years) - set(SAN_JOAQUIN_ACS_YEARS)
    if invalid_years:
        raise ValueError(f"Unsupported San Joaquin ACS years: {sorted(invalid_years)}")

    rows = []
    for year in years:
        estimates = {}
        for table, variables in TABLE_VARIABLES.items():
            estimates.update(_read_estimates(year, table, variables, data_dir))
        rows.append({
            "year": year,
            "county_fips": SAN_JOAQUIN_FIPS,
            "county_name": SAN_JOAQUIN_NAME,
            **estimates,
        })

    panel = pd.DataFrame(rows)
    if panel.duplicated(["year", "county_fips"]).any():
        raise ValueError("Duplicate San Joaquin ACS county-year estimates")
    panel["work_from_home_pct"] = (
        100 * panel["work_from_home"]
        / panel["workers_residence"].where(panel["workers_residence"] > 0)
    )
    panel["missing_metrics"] = panel[METRICS].apply(
        lambda row: ", ".join(row.index[row.isna()]), axis=1,
    )
    return panel[
        ["year", "county_fips", "county_name"] + METRICS + ["work_from_home_pct"]
        + MOE_COLUMNS + ["missing_metrics"]
    ].sort_values(["year", "county_fips"]).reset_index(drop=True)
