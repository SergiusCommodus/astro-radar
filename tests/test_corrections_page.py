"""Corrections page (corrections_page.py, Phase 16 A6): python3 -m unittest tests.test_corrections_page   (needs a build for the Built tests)
The hand kept list is complete (a date, a title, what was wrong, what it says now, and Spanish for each, no hyphens in copy), the counts come from the change
log and nothing else, and the page is in More, the sitemap and the Spanish site."""
import json
import re
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import corrections_page as cp  # noqa: E402
import launch_pages as lp  # noqa: E402


class List(unittest.TestCase):
    def test_every_entry_is_complete_and_in_spanish(self):
        es = json.loads((ROOT / "data/es/95-corrections.json").read_text(encoding="utf-8"))["exact"]
        seen = set()
        for c in cp.entries():
            for k in ("date", "title", "was", "now"):
                self.assertTrue(c.get(k), (c.get("title"), k))
            self.assertRegex(c["date"], r"^\d{4}-\d\d-\d\d$")
            for k in ("title", "was", "now"):
                self.assertNotRegex(c[k], r"\w-\w", f"a hyphen in visible copy: {c[k]}")
                self.assertEqual(es.get(c[k]), c["es"][k], "run python scripts/make_es_corrections.py")
                self.assertNotRegex(c["es"][k], r"\w-\w")
            seen.add((c["date"], c["title"]))
        self.assertEqual(len(seen), len(cp.entries()), "no duplicate")
        dates = [c["date"] for c in cp.entries()]
        self.assertEqual(dates, sorted(dates, reverse=True), "newest first")

    def test_counts_come_from_the_change_log(self):
        ch = {"a": [{"k": "slip", "from": "2026-12-01T10:00:00Z", "to": "2026-12-01T11:00:00Z", "at": "2026-12-01T09:00:00Z"},
                    {"k": "scrub", "from": "2026-12-01T11:00:00Z", "to": "2026-12-02T11:00:00Z", "at": "2026-12-01T10:50:00Z"}],
              "b": [{"k": "status", "from": "go", "to": "hold", "at": "2026-12-01T09:00:00Z"}], "c": [{"k": "slip", "from": "2026-12-03T10:00:00Z", "to": "2026-12-03T10:30:00Z", "at": "2026-12-03T08:00:00Z"}]}
        ctx = {"changes": ch, "when_text": lambda dt, tz: dt.isoformat(), "feed_launches": [{"id": "a", "mis": "A", "veh": "F9"}]}
        n_l, n_m, n_s, rows = cp._moves(ctx, lp)
        self.assertEqual((n_l, n_m, n_s), (2, 3, 1), "a status change is not a move; c counts even when its launch left the list")
        self.assertEqual(len(rows), 2, "rows only for launches the feed still names")
        self.assertGreater(rows[0][0], rows[1][0], "newest first")


@unittest.skipUnless((DIST / "corrections/index.html").exists(), "needs a build")
class Built(unittest.TestCase):
    def test_page_in_more_sitemap_and_spanish(self):
        t = (DIST / "corrections/index.html").read_text(encoding="utf-8")
        self.assertIn("<h1>Corrections</h1>", t)
        for c in cp.entries():
            self.assertIn(c["title"], t)
        self.assertIn('href="/corrections/"', (DIST / "about/index.html").read_text(encoding="utf-8"), "in More on every page")
        self.assertIn("/corrections/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        s = (DIST / "es/corrections/index.html").read_text(encoding="utf-8")
        self.assertIn("Correcciones", s)
        self.assertIn(cp.entries()[0]["es"]["title"], s)
        self.assertNotRegex(re.sub(r"<style>.*?</style>", "", t, flags=re.S), r"<script(?![^>]*src=)[^>]*>")

    def test_counts_on_the_page_match_the_log(self):
        t = (DIST / "corrections/index.html").read_text(encoding="utf-8")
        try:
            ch = json.loads((DIST / "changes.json").read_text(encoding="utf-8")).get("launches") or {}
        except (OSError, ValueError):
            self.skipTest("no change log in this build")
        mv = [c for cs in ch.values() for c in cs if c.get("k") in ("slip", "scrub")]
        m = re.search(r"saw (\d+) moves? of a launch time", t)
        self.assertEqual(int(m.group(1)) if m else 0, len(mv))


if __name__ == "__main__":
    unittest.main()
