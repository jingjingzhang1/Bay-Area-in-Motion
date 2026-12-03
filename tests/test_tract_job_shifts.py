"""County net jobs and same-year tract job shifts."""
import unittest

import pandas as pd

from src.analysis.tract_job_shifts import TRACTS, county_net_jobs, job_shift_pairs


class TractJobShiftsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tracts = pd.read_csv(TRACTS, dtype={"tract_geoid": str})

    def test_county_net_jobs(self):
        c = county_net_jobs(self.tracts).set_index("county")
        self.assertEqual(len(c), 9)
        sf = c.loc["San Francisco"]
        self.assertEqual(sf.net_jobs_2023, sf.jobs_2023 - sf.working_residents_2023)
        self.assertEqual(sf.change_net_jobs_2017_2023, 39159)

    def test_pairs_move_in_opposite_directions(self):
        p = job_shift_pairs(self.tracts)
        self.assertTrue((p.jobs_change_lost < 0).all() and (p.jobs_change_gained > 0).all())


if __name__ == "__main__":
    unittest.main()
