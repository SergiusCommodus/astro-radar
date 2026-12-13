"""The archive (archive_pages.py): the last 12 months of flown launches from Launch Library's record, one small page each and a month index.
Needs a build in dist/."""
import re
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import archive_pages as ap  # noqa: E402
import launch_pages as lp  # noqa: E402

NOW = datetime(2026, 12, 12, tzinfo=timezone.utc)


class Load(unittest.TestCase):
    def setUp(self):
        self.rows, self.fetched = ap.load(ROOT / "data/history/stats.json", NOW)
        ap.assign(self.rows, lp)

    def test_window_and_order(self):
        self.assertGreater(len(self.rows), 250)
        self.assertTrue(all(NOW - timedelta(days=366) <= r["when"] <= NOW for r in self.rows))
        self.assertEqual([r["when"] for r in self.rows], sorted((r["when"] for r in self.rows), reverse=True))
        self.assertEqual(len({r["id"] for r in self.rows}), len(self.rows))

    def test_only_flown_with_a_result(self):
        self.assertTrue(all(r["res"] in ap.RESULT for r in self.rows))

    def test_slugs_unique_and_dated(self):
        s = [r["slug"] for r in self.rows]
        self.assertEqual(len(s), len(set(s)))
        for r in self.rows:
            self.assertTrue(r["slug"].startswith(r["when"].strftime("%Y-%m-%d")))

    def test_name_split(self):
        r = next(x for x in self.rows if " | " in x["name"])
        self.assertEqual(r["mis"], r["name"].split(" | ", 1)[1].strip())
        self.assertEqual(r["veh"], r["name"].split(" | ", 1)[0].strip())


@unittest.skipUnless((DIST / "archive/index.html").exists(), "needs a build")
class Built(unittest.TestCase):
    def test_index_months_and_counts(self):
        h = (DIST / "archive/index.html").read_text(encoding="utf-8")
        months = re.findall(r'href="/archive/(\d{4}-\d\d)/"', h)
        self.assertGreaterEqual(len(months), 12)
        for ym in months:
            self.assertTrue((DIST / "archive" / ym / "index.html").exists(), ym)
        self.assertIn("Launch Library 2", h)

    def test_every_launch_page_small_with_source(self):
        pages = [p for p in (DIST / "archive").glob("*/index.html") if re.match(r"\d{4}-\d\d-\d\d", p.parent.name)]
        self.assertGreater(len(pages), 250)
        for p in pages:
            raw = p.read_bytes()
            self.assertLess(len(raw), 9000, p)
            h = raw.decode("utf-8")
            self.assertIn("Launch Library 2", h, p)
            self.assertRegex(h, r"<dt>Result</dt><dd>(Success|Failure|Partial failure)</dd>", p)
            self.assertEqual("No replay link is kept" in h, "Watch the replay" not in h, p)

    def test_month_page_counts_match_its_list(self):
        h = (DIST / "archive/2026-03/index.html").read_text(encoding="utf-8")
        n = int(re.search(r"(\d+) flown launches", h).group(1))
        self.assertEqual(n, h.count('<li><span class="t"><a href="/archive/2026-03-'))

    def test_sitemap_and_spanish(self):
        sm = (DIST / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("https://astroradar.io/archive/", sm)
        self.assertIn("https://astroradar.io/archive/2026-03/", sm)
        es = (DIST / "es/archive/2026-03/index.html").read_text(encoding="utf-8")
        self.assertIn("lanzamientos realizados", es)
        self.assertIn("Archivo", (DIST / "es/archive/index.html").read_text(encoding="utf-8"))

    def test_no_hyphen_between_words_in_our_copy(self):
        h = (DIST / "archive/index.html").read_text(encoding="utf-8")
        text = re.sub(r"<[^>]+>", " ", h.split("<main")[1])
        self.assertNotIn(" - ", text)


if __name__ == "__main__":
    unittest.main()
