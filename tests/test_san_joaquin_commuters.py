"""San Joaquin residents with Bay Area jobs."""
import unittest

import pandas as pd

from src.analysis.san_joaquin_commuters import commuters


class SanJoaquinCommutersTest(unittest.TestCase):
    def test_counts_only_san_joaquin_homes_and_bay_area_jobs(self):
        od = pd.DataFrame({
            "h_county": ["06077", "06077", "06077", "06001"],
            "w_county": ["06001", "06085", "06077", "06001"],   # third works in San Joaquin, fourth lives in Alameda
            "S000": [10, 30, 99, 99], "SE03": [5, 30, 99, 99]})
        out = commuters(od, 2023).set_index("work_county")
        self.assertEqual(out.loc["Nine Bay Area counties", "jobs"], 40)
        self.assertEqual(out.loc["Nine Bay Area counties", "high_earnings_pct"], 87.5)
        self.assertEqual(out.loc["Alameda", "jobs"], 10)
        self.assertNotIn("San Joaquin", out.index)


if __name__ == "__main__":
    unittest.main()
