import pandas as pd
import pytest

from src.visualization.plot_h2 import COUNTY_CATEGORIES, categorize_counties
from src.utils.config import TABLES_DIR, YEARS


def test_county_categories_match_the_requested_groups():
    counties = pd.DataFrame({"county_name": list(COUNTY_CATEGORIES)})

    categorized = categorize_counties(counties)

    assert categorized.set_index("county_name")["category"].to_dict() == COUNTY_CATEGORIES
    assert set(categorized.loc[categorized.category.eq("ACS below LODES"), "county_name"]) == {
        "Alameda", "San Mateo", "Santa Clara",
    }
    assert set(categorized.loc[categorized.category.eq("San Francisco (standalone)"), "county_name"]) == {
        "San Francisco",
    }
    assert len(categorized.loc[categorized.category.eq("ACS above LODES")]) == 6


def test_county_categories_reject_unmapped_counties():
    with pytest.raises(ValueError, match="No ACS-LODES category"):
        categorize_counties(pd.DataFrame({"county_name": ["Unknown County"]}))


def test_county_categories_match_2023_gap_sign():
    panel = pd.read_csv(TABLES_DIR / "hy2a_county_2017_2023.csv")
    latest = panel.loc[panel["year"].eq(YEARS[-1])].copy()
    latest["acs_minus_lodes"] = latest["daytime_proxy_acs"] - latest["daytime_proxy_lodes"]

    categorized = categorize_counties(latest)
    for row in categorized.itertuples():
        if row.county_name == "San Francisco":
            assert row.category == "San Francisco (standalone)"
            assert row.acs_minus_lodes < 0
        else:
            expected = "ACS below LODES" if row.acs_minus_lodes < 0 else "ACS above LODES"
            assert row.category == expected
