"""Space Coast visitors (visitors.py, data/visitors.json): every tip and place has an official source and the day it was read, no hyphens in copy,
the map numbers match the list, and the pages carry the sections."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
V = json.loads((ROOT / "data/visitors.json").read_text(encoding="utf-8"))


class Data(unittest.TestCase):
    def test_every_entry_has_a_source_and_a_day(self):
        for t in V["traffic"]:
            self.assertRegex(t["source"], r"^https://")
            self.assertRegex(t["read"], r"^\d{4}-\d\d-\d\d$")
            self.assertIn(t["region"], ("cape", "vandenberg", "starbase"))
            self.assertLess(len(t["tip"].split()), 45)
        for x in V["stay"] + V["eat"]:
            self.assertRegex(x["website"], r"^https://")
            self.assertRegex(x["read"], r"^\d{4}-\d\d-\d\d$")

    def test_no_spaced_dashes_or_hyphenated_words_in_copy(self):
        for t in V["traffic"]:
            self.assertNotRegex(t["tip"], r"\w-\w| - ")
        for x in V["stay"] + V["eat"]:
            self.assertNotRegex(x["what"], r"\w-\w| - ")

    def test_nothing_claims_ratings_or_paid_placement(self):
        blob = json.dumps(V).lower()
        for w in ("rated", "stars", "best in", "sponsored"):
            self.assertNotIn(w, blob)


class Map(unittest.TestCase):
    def test_map_svg(self):
        import visitors
        pts = [(1.0, {"lat": 28.5, "lon": -80.6}), (2.0, {"lat": 28.6, "lon": -80.7}), (3.0, {"lat": 28.4, "lon": -80.5})]
        svg = visitors.map_svg(pts, (28.56, -80.57), "cape")
        self.assertEqual(svg.count('class="vdot"'), 3)
        self.assertEqual(svg.count('class="vn"'), 3)
        self.assertIsNone(visitors.map_svg(pts[:1], (28.56, -80.57), "cape"))
        self.assertNotIn("style=", svg)
        spread = [(1.0, {"lat": 28.0 + i * 0.3, "lon": -80.0 + (i % 2) * 2}) for i in range(8)]
        for cx, cy in re.findall(r'class="vdot" cx="([-\d.]+)" cy="([-\d.]+)"', visitors.map_svg(spread, (28.5, -80.5), "cape")):
            self.assertTrue(12 < float(cx) < 348 and 12 < float(cy) < 288, (cx, cy))


@unittest.skipUnless((DIST / "spacecoast/index.html").exists(), "needs a build")
class Pages(unittest.TestCase):
    def test_sections(self):
        h = (DIST / "spacecoast/index.html").read_text(encoding="utf-8")
        self.assertIn("Launch day traffic and parking", h)
        self.assertIn("Where to eat and stay", h)
        n = len(re.findall(r'<li class="spot"', h))
        self.assertEqual(len(re.findall(r'class="vn"', h)), n)
        sb = (DIST / "starbase/index.html").read_text(encoding="utf-8")
        self.assertIn("Launch day traffic and parking", sb)
        self.assertNotIn("Where to eat and stay", sb)
        self.assertNotIn("Launch day traffic", (DIST / "vandenberg/index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
