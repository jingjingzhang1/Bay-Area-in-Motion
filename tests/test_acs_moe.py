"""ACS margin-of-error helpers and the H2 MOE table."""
import unittest

import numpy as np
import pandas as pd

from src.analysis.acs_moe import SOURCE, moe_table, share_moe, sum_moe


class AcsMoeTest(unittest.TestCase):
    def test_sum_moe_is_root_sum_of_squares_and_ignores_missing(self):
        self.assertAlmostEqual(float(sum_moe(3, 4)), 5.0)
        self.assertAlmostEqual(float(sum_moe(np.nan, 6195, 13016)), float(np.hypot(6195, 13016)))

    def test_share_moe_proportion_formula(self):
        # 20 of 100 with MOEs 5 and 10: sqrt(25 - 0.04 * 100) / 100 = 4.58 percentage points
        self.assertAlmostEqual(float(share_moe(20, 5, 100, 10)), 100 * np.sqrt(21) / 100, places=6)

    def test_share_moe_falls_back_to_ratio_formula(self):
        # under the root would be 1 - 0.25 * 100 < 0, so use the ratio formula
        self.assertAlmostEqual(float(share_moe(50, 1, 100, 10)), 100 * np.sqrt(1 + 25) / 100, places=6)

    def test_real_table(self):
        table = moe_table(pd.read_csv(SOURCE, dtype={"county_fips": str})).set_index("county_name")
        self.assertEqual(len(table), 10)                      # nine counties plus San Joaquin
        sf = table.loc["San Francisco"]
        self.assertEqual(sf.gap_2023, -104028)
        self.assertTrue(sf.gap_beyond_moe_2023 and sf.gap_change_beyond_moe)
        self.assertTrue(table.wfh_rise_beyond_moe.all())     # every county's WFH rise is beyond the MOE


if __name__ == "__main__":
    unittest.main()
