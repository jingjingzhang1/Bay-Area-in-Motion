"""Story map checks: builds both pages and checks the embedded data."""

import json
import re
import unittest

from src.visualization import story_maps


def payload(path):
    html = path.read_text()
    return html, json.loads(re.search(r"const D=(\{.*?\});\n\(\(\)=>", html, re.S).group(1))


class StoryMapsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        story_maps.main()

    def test_population_map(self):
        html, d = payload(story_maps.OUT["pop"])
        self.assertEqual(len(d["lon"]), 1764)
        self.assertTrue(all(len(r) == 7 for r in d["pop"]))
        self.assertTrue(all(0 <= v <= 4 for r in d["cls"] for v in r))
        self.assertNotRegex(html, r'(src|href)="https?://')

    def test_flow_map(self):
        html, d = payload(story_maps.OUT["flows"])
        n = len(d["cells"])
        self.assertEqual(set(d["flows"]), {str(y) for y in d["years"]})
        for year, rows in d["flows"].items():
            self.assertEqual(len(rows), story_maps.TOP_FLOWS)
            for o, dest, v, cross in rows:
                self.assertTrue(0 <= o < n and 0 <= dest < n and o != dest and v > 0 and cross in (0, 1))
        self.assertEqual(len(d["cross_share"]), 7)
        self.assertNotRegex(html, r'(src|href)="https?://')

    def test_remote_map(self):
        html, d = payload(story_maps.OUT["remote"])
        self.assertEqual(len(d["years"]), 7)
        self.assertEqual(len(d["wfh"]), 9)
        self.assertTrue(all(len(v) == 7 for v in d["wfh"].values()))
        self.assertNotRegex(html, r'(src|href)="https?://')


if __name__ == "__main__":
    unittest.main()
