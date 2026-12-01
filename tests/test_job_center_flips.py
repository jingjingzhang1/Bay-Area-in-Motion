"""CK1c county flip table: small synthetic case plus a check against the real typology."""
import unittest

import pandas as pd

from src.analysis.job_center_flips import TYPOLOGY, county_flip_table


class CountyFlipTableTest(unittest.TestCase):
    def test_counts_changes_by_county(self):
        rows = [
            ("06001000100", "06001", "Job Center", "Balanced Area"),
            ("06001000200", "06001", "Bedroom Community", "Job Center"),
            ("06001000300", "06001", "Job Center", "Job Center"),
            ("06041000100", "06041", "Balanced Area", "Balanced Area"),
        ]
        typ = pd.DataFrame(
            [(t, c, y, k) for t, c, a, b in rows for y, k in ((2017, a), (2023, b))],
            columns=["tract_geoid", "county_fips", "year", "tract_type"])
        out = county_flip_table(typ).set_index("county")
        self.assertEqual(out.loc["Alameda", "changed"], 2)
        self.assertEqual(out.loc["Alameda", "change_rate_pct"], 66.7)
        self.assertEqual(out.loc["Alameda", "stopped_being_job_center"], 1)
        self.assertEqual(out.loc["Alameda", "became_job_center"], 1)
        self.assertEqual(out.loc["Marin", "changed"], 0)
        self.assertEqual(out.loc["Bay Area (nine counties)", "tracts"], 4)

    def test_real_typology_totals(self):
        typ = pd.read_csv(TYPOLOGY, dtype={"tract_geoid": str, "county_fips": str})
        total = county_flip_table(typ).set_index("county").loc["Bay Area (nine counties)"]
        self.assertEqual((total.tracts, total.changed), (1765, 134))
        self.assertEqual((total.stopped_being_job_center, total.became_job_center), (33, 27))
        self.assertEqual((total.job_centers_2017, total.job_centers_2023), (343, 337))


if __name__ == "__main__":
    unittest.main()
