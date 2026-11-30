"""Hero map checks: payload shape, class ranges and a rendered page."""

import json
import re
import unittest

from src.utils.config import YEARS
from src.visualization import hero_map


class HeroMapTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        hero_map.main()
        html = hero_map.OUTPUT.read_text()
        match = re.search(r"const D=(\{.*?\});\n\(\(\)=>", html, re.S)
        cls.data = json.loads(match.group(1))

    def test_every_tract_has_every_year(self):
        t = self.data["tracts"]
        n = len(t["id"])
        self.assertEqual(n, 1764)  # 1,765 tracts minus the uninhabited Farallon Islands tract
        self.assertEqual(len(set(t["id"])), n)
        for key in ["pop", "wac", "rac", "type", "flip", "cls_pop", "cls_jobs", "cls_net"]:
            self.assertEqual(len(t[key]), n)
            self.assertTrue(all(len(row) == len(YEARS) for row in t[key]))

    def test_classes_are_in_range(self):
        t = self.data["tracts"]
        for key, top in [("type", 2), ("cls_pop", 4), ("cls_jobs", 4), ("cls_net", 4)]:
            values = {v for row in t[key] for v in row}
            self.assertTrue(values <= set(range(-1, top + 1)), key)
        self.assertTrue(all(row[0] == 0 for row in t["flip"]))

    def test_summary_counts_add_up(self):
        for item in self.data["summary"]:
            self.assertEqual(sum(item["counts"]), 1764)

    def test_page_is_self_contained(self):
        html = hero_map.OUTPUT.read_text()
        self.assertNotIn("unpkg.com", html)
        self.assertNotRegex(html, r'(src|href)="https?://')
        self.assertLess(len(html.encode()), 20_000_000)


if __name__ == "__main__":
    unittest.main()
