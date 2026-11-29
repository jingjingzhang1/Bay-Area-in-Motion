import pandas as pd
import pytest

from src.visualization.plot_h2 import COUNTY_CATEGORIES, categorize_counties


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
