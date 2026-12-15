"""Press (/press/, Phase 16 E1): the numbers come from the feed the page was built with, the files offered are our own and exist, no claim the site cannot show."""
import json
import re
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"


@unittest.skipUnless((DIST / "press/index.html").exists(), "needs a build")
class Press(unittest.TestCase):
    def setUp(self):
        self.h = (DIST / "press/index.html").read_text(encoding="utf-8")

    def test_numbers_are_the_feeds(self):
        feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
        up = [f for f in feed["launches"] if f.get("utc")]
        nums = [int(x) for x in re.findall(r"<li><b>(\d+)</b><span>", self.h)]
        self.assertEqual(nums[0], len(up))
        self.assertEqual(nums[1], len({f["prov"] for f in up if f.get("prov")}))
        self.assertEqual(nums[2], len({f["pad"]["n"].strip() for f in up if (f.get("pad") or {}).get("n")}))

    def test_files_exist_and_are_ours(self):
        for href in re.findall(r'href="(/[^"]+\.(?:svg|png|jpg))"', self.h):
            self.assertTrue((DIST / href.lstrip("/")).exists(), href)
        self.assertNotIn("providers/", self.h, "no provider logos are offered")
        self.assertIn("trademarks", self.h)

    def test_no_claim_it_cannot_show(self):
        t = re.sub(r"<[^>]+>", " ", self.h)
        self.assertNotRegex(t, r"(?i)\b(award|trusted by|millions|thousands of (users|people)|#1|best|leading|as seen)\b")
        self.assertNotRegex(t, r"\w-\w")
        self.assertIn("issues", self.h)
        self.assertIn("not affiliated with", self.h)

    def test_linked_and_listed(self):
        self.assertIn('href="/press/"', (DIST / "about/index.html").read_text(encoding="utf-8"))
        self.assertIn("https://astroradar.io/press/</loc>", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertIn("Prensa", (DIST / "es/press/index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
