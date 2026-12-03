"""Commutes by area type and the Santa Clara flow table."""
import unittest

import pandas as pd

from src.analysis.commute_by_area_type import area_type_mix, santa_clara_flows


class CommuteByAreaTypeTest(unittest.TestCase):
    def setUp(self):
        self.od = pd.DataFrame({
            "h_tract": ["06001000100", "06001000200", "06085000100", "06077000100"],
            "w_tract": ["06085000100", "06085000100", "06075000100", "06085000100"],
            "h_county": ["06001", "06001", "06085", "06077"],
            "w_county": ["06085", "06085", "06075", "06085"],
            "S000": [60, 20, 20, 50]})
        self.types = pd.Series({"06001000100": "Bedroom Community", "06001000200": "Balanced Area",
                                "06085000100": "Job Center", "06075000100": "Job Center"})

    def test_mix_uses_only_in_region_commutes(self):
        m = area_type_mix(self.od, self.types)
        self.assertEqual(m["commutes_in_region"], 100)          # San Joaquin home is left out
        self.assertEqual(m["pct_ending_in_job_center"], 100.0)
        self.assertEqual(m["pct_of_those_from_bedroom"], 60.0)
        self.assertEqual(m["pct_of_those_from_balanced"], 20.0)

    def test_santa_clara_flows_include_outside_counties(self):
        flows = santa_clara_flows({2019: self.od, 2023: self.od}).set_index(["flow", "county"])
        self.assertEqual(flows.loc[("jobs in Santa Clara, by home county", "San Joaquin"), "2023"], 50)
        self.assertEqual(flows.loc[("Santa Clara residents, by work county", "San Francisco"), "change"], 0)


if __name__ == "__main__":
    unittest.main()
