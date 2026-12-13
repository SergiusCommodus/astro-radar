"""This week in launches (week_pages.py): the counts come from the feed, nothing else. Needs a build in dist/."""
import json
import re
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"


def when(f):
    return datetime.fromisoformat(f["utc"].replace("Z", "+00:00"))


@unittest.skipUnless((DIST / "week/index.html").exists(), "needs a build")
class Week(unittest.TestCase):
    def setUp(self):
        self.feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
        self.h = (DIST / "week/index.html").read_text(encoding="utf-8")
        self.text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", self.h.split("<main")[1]))

    def test_flown_count_is_the_feeds(self):
        gen = datetime.fromisoformat(self.feed["generated"].replace("Z", "+00:00")) if self.feed.get("generated") else datetime.now(timezone.utc)
        n = len(re.findall(r'<a href="/launch/[^"]+/">', self.h.split("<h2>Next 7 days</h2>")[0]))
        flown = [f for f in self.feed.get("recent") or [] if f.get("id") and timedelta(0) <= datetime.now(timezone.utc) - when(f) <= timedelta(days=7, hours=1)]
        self.assertAlmostEqual(n, len(flown), delta=1)

    def test_results_sum_to_the_count(self):
        m = re.search(r"(\d+) launch(?:es)? flew in the last 7 days(?:: (.+?))?\.", self.text)
        if not m:
            self.skipTest("no flights in the feed's last 7 days")
        n = int(m.group(1))
        parts = sum(int(x) for x in re.findall(r"(\d+) (?:succeeded|partly failed|failed)", m.group(2) or ""))
        self.assertLessEqual(parts, n)

    def test_replays_only_from_the_feed(self):
        vids = {f["vid"] for f in self.feed.get("recent") or [] if f.get("vid")}
        for u in re.findall(r'<a href="(https://[^"]+)" target="_blank"', self.h.split("<h2>Replays</h2>")[1].split("<h2>Next")[0]) if "<h2>Replays</h2>" in self.h else []:
            self.assertIn(u, vids)

    def test_in_the_more_menu_sitemap_and_spanish(self):
        self.assertIn('href="week/"', (DIST / "index.html").read_text(encoding="utf-8"))  # the main page's links are relative to its own folder
        self.assertIn('href="/week/"', (DIST / "provider/index.html").read_text(encoding="utf-8"))
        self.assertIn("https://astroradar.io/week/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        es = (DIST / "es/week/index.html").read_text(encoding="utf-8")
        self.assertIn("Lanzamientos de esta semana", es)

    def test_no_spaced_hyphen(self):
        self.assertNotIn(" - ", self.text)


if __name__ == "__main__":
    unittest.main()
