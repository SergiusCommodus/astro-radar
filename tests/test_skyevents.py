"""Sky events (Phase 10 M1): the data against the published times it was copied from, the page, the Next line and the allowed sources."""
import json
import pathlib
import sys
import unittest
from datetime import datetime, timezone
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import skyevents_page as S  # noqa: E402

D = S.load()
NOW = datetime(2026, 12, 12, 12, 0, tzinfo=timezone.utc)


class Data(unittest.TestCase):
    def test_published_times(self):
        # the IMO 2026 calendar: Geminids peak December 14 at 14h UT, ZHR 150; Ursids December 22 at 22h UT (the IMO table)
        g = next(m for m in D["meteors"] if m["name"] == "Geminids")
        self.assertEqual((g["peak"], g["utc"], g["zhr"]), ("2026-12-14", "14:00", "150"))
        # the Naval Observatory: full Moon 24 December 2026 at 01:28 UT, new Moon 7 January 2027 at 20:24 UT
        moon = {(p["phase"], p["utc"]) for p in D["moon"]}
        self.assertIn(("full", "2026-12-24T01:28"), moon)
        self.assertIn(("new", "2027-01-07T20:24"), moon)
        # NASA: the annular solar eclipse of 6 February 2027 is not visible from the US
        e = next(x for x in D["eclipses"] if x["date"] == "2027-02-06")
        self.assertIn("annular", e["kind"])
        self.assertIn("Not visible from the US", e["us"])

    def test_every_event_has_an_allowed_source(self):
        for v in S.events(D):
            u = urlparse(v["source"])
            self.assertEqual(u.scheme, "https", v["title"])
            self.assertIn(u.netloc, S.ALLOWED, v["title"])
            self.assertTrue(v["stitle"], v["title"])

    def test_no_hyphens_between_letters_in_copy(self):
        import re
        for v in S.events(D):
            for t in (v["title"], v["line"], v["note"], v["look"]):
                self.assertIsNone(re.search(r"[A-Za-z0-9]-[A-Za-z0-9]", t), t)


class Page(unittest.TestCase):
    def test_upcoming_starts_today_and_is_sorted(self):
        ev = S.upcoming(D, NOW)
        self.assertTrue(ev)
        self.assertEqual([v["when"] for v in ev], sorted(v["when"] for v in ev))
        self.assertGreaterEqual(ev[0]["when"], NOW.replace(hour=0))

    def test_next_line_only_when_near(self):
        self.assertIn("Geminids meteor shower peaks, December 14", S.next_line(D, NOW))
        # three days after the peak nothing shows until the next shower or eclipse is within a week
        later = S.next_line(D, datetime(2026, 12, 17, 12, tzinfo=timezone.utc))
        self.assertNotIn("Geminids", later)
        self.assertEqual(S.next_line(None, NOW), "")

    def test_built_page(self):
        p = ROOT / "dist/sky-events/index.html"
        if not p.exists():
            self.skipTest("no build")
        h = p.read_text(encoding="utf-8")
        self.assertIn("Geminids meteor shower peaks", h)
        self.assertIn("What is not here yet", h)
        self.assertNotIn("<script>", h.replace('<script src', ""))


if __name__ == "__main__":
    unittest.main()
