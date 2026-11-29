import unittest

import pandas as pd

from src.data.clean_san_joaquin_acs import load_san_joaquin_acs


class SanJoaquinACSTests(unittest.TestCase):
    def test_loads_county_estimates_and_preserves_acs_gap(self):
        panel = load_san_joaquin_acs()

        self.assertEqual(panel.county_fips.unique().tolist(), ["06077"])
        self.assertEqual(panel.year.tolist(), [2017, 2018, 2019, 2021, 2022, 2023, 2024])
        self.assertFalse(panel.year.eq(2020).any())

        row = panel.loc[panel.year.eq(2023)].iloc[0]
        self.assertEqual(row.population, 800965)
        self.assertEqual(row.workers_residence, 357976)
        self.assertEqual(row.work_from_home, 34843)
        self.assertEqual(row.workers_workplace, 328948)
        self.assertTrue(pd.isna(row.population_moe))
        self.assertAlmostEqual(row.work_from_home_pct, 100 * 34843 / 357976)

    def test_rejects_2020_acs_request(self):
        with self.assertRaisesRegex(ValueError, "Unsupported San Joaquin ACS years"):
            load_san_joaquin_acs(years=[2020])


if __name__ == "__main__":
    unittest.main()
