"""Satellites tonight (satellites_page.py, Phase 15 M6): the page carries the feed's station elements, nothing assumed, no script fetches from outside, no inline style."""
import json
import re
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"


class SatellitesPage(unittest.TestCase):
    def setUp(self):
        self.t = (DIST / "satellites/index.html").read_text(encoding="utf-8")
        self.feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))

    def test_page_carries_the_feeds_elements(self):
        if not self.feed.get("sats"):
            self.skipTest("this build has no station elements in its feed")
        d = json.loads(re.search(r'<script type="application/json" id="satData">(.*?)</script>', self.t, re.S).group(1))
        self.assertEqual([o["tle"] for o in d["list"]], [o["tle"] for o in self.feed["sats"]["list"]])
        self.assertEqual({o["id"] for o in d["list"]} - {25544, 48274}, set())
        for o in d["list"]:
            self.assertTrue(o["tle"][0].startswith(f"1 {o['id']}"))

    def test_no_zip_is_assumed_and_nothing_is_sent(self):
        if not self.feed.get("sats"):
            self.skipTest("this build has no station elements, so the page has no ZIP box")
        self.assertIn('id="stZip"', self.t)
        self.assertNotIn(' value="', self.t.split('id="stZip"')[1].split(">")[0])
        js = (DIST / "satellites.js").read_text(encoding="utf-8")
        self.assertNotRegex(js, r"https?://")
        self.assertNotRegex(js, r"method\s*:\s*['\"]POST")
        self.assertNotIn(' style="', self.t)

    def test_in_the_site(self):
        self.assertIn("/satellites/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertTrue((DIST / "es/satellites/index.html").exists())
        for h in re.findall(r'href="(/(?:academy|live)/[^"]*)"', self.t):
            if h.startswith("/academy/course/"):
                self.assertTrue((DIST / h.lstrip("/") / "index.html").exists(), h)
        self.assertIn("/satellites/", (DIST / "live/index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
