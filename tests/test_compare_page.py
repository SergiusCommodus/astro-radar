"""Compare rockets (compare_page.py): every value is Launch Library's record or a feed count, a missing value says Not listed, the page works without a script."""
import json
import re
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"
import sys
sys.path.insert(0, str(DIST.parent))
import rocket_pages
RAW = rocket_pages.data()["rockets"]


class ComparePage(unittest.TestCase):
    def setUp(self):
        self.t = (DIST / "compare/index.html").read_text(encoding="utf-8")
        self.d = json.loads(re.search(r'<script type="application/json" id="cmpData">(.*?)</script>', self.t, re.S).group(1))

    def test_rows_and_default_table(self):
        self.assertEqual(len(re.findall(r'<tr><th scope="row">', self.t)), len(self.d["rows"]))
        self.assertEqual(len(self.d["default"]), 3)
        self.assertEqual(self.t.count('<th scope="col">'), 4)  # three rockets and the hidden Fact corner (Phase 18 A1)
        for r in self.d["rockets"]:
            self.assertEqual(len(r["c"]), len(self.d["rows"]))

    def test_values_come_from_the_record(self):
        by = {r["name"]: r for r in RAW}
        for r in self.d["rockets"]:
            src = by.get(r["n"])
            self.assertIsNotNone(src, r["n"])
            if not src.get("length"):
                self.assertEqual(r["c"][2], "Not listed")
            if not src.get("mass"):
                self.assertEqual(r["c"][5], "Not listed")
            if src.get("mass"):
                self.assertIn(f"{src['mass']:,.0f} t", r["c"][5])

    def test_links_credit_and_no_inline_style(self):
        self.assertNotIn(' style="', self.t)
        self.assertIn("Launch Library 2", self.t)
        for s in re.findall(r'href="/rocket/([^"/]+)/"', self.t):
            self.assertTrue((DIST / "rocket" / s / "index.html").exists(), s)
        self.assertIn("/compare/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertTrue((DIST / "compare.js").exists())
        self.assertIn("/compare/?r=", (DIST / "rocket/falcon-9/index.html").read_text(encoding="utf-8"))
        self.assertTrue((DIST / "es/compare/index.html").exists())


if __name__ == "__main__":
    unittest.main()
