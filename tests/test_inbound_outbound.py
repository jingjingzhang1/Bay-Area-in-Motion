"""Inbound/outbound checks: every cross-county commuter is outbound once and inbound once."""

import unittest
import pandas as pd

from src.analysis.inbound_outbound import inbound_outbound


class InboundOutboundTest(unittest.TestCase):
    def test_small_example(self):
        pairs = pd.DataFrame({
            "h_county": ["06001", "06001", "06075", "06075", "06013", "06001"],
            "w_county": ["06001", "06075", "06001", "06075", "06075", "06999"],
            "S000": [10, 4, 2, 7, 5, 100],
        })
        out = inbound_outbound(pairs).set_index("county_fips")
        self.assertEqual(out.loc["06075", "inbound"], 4 + 5)
        self.assertEqual(out.loc["06075", "outbound"], 2)
        self.assertEqual(out.loc["06001", "outbound"], 4)
        self.assertEqual(out.loc["06001", "stay"], 10)
        self.assertEqual(out.loc["06013", "net_inbound"], -5)
        self.assertEqual(out.inbound.sum(), out.outbound.sum())  # outside-Bay commute (06999) is excluded


if __name__ == "__main__":
    unittest.main()
