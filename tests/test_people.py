"""Who is in space now (Phase 10 M3): the parser on a saved Launch Library answer, the days, official links only when found, the section."""
import json
import pathlib
import sys
import unittest
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import fetch_people as F  # noqa: E402
import people_page as P  # noqa: E402

RAW = json.loads((ROOT / "tests/people/ll2_astronauts.json").read_text(encoding="utf-8"))   # Launch Library 2, 12 December 2026, trimmed to the fields used
NOW = datetime(2026, 12, 12, 18, 0, tzinfo=timezone.utc)


class Parse(unittest.TestCase):
    def test_who_is_kept(self):
        names = [p["name"] for p in F.people_from(RAW)]
        self.assertNotIn("Starman", names)   # a mannequin in a Roadster
        self.assertNotIn("Laika", names)     # not Active, not human
        self.assertEqual(len(names), 10)
        self.assertIn("Jessica Watkins", names)

    def test_flight_and_agency(self):
        p = {x["name"]: x for x in F.people_from(RAW)}
        self.assertEqual(p["Jessica Watkins"]["flight"], "Crew-13")
        self.assertEqual(p["Jessica Watkins"]["agency"], "NASA")
        self.assertEqual(p["Anil Menon"]["flight"], "Soyuz MS-29")   # a NASA astronaut on a Soyuz
        self.assertEqual(p["Wu Yi"]["agency"], "CNSA")

    def test_duration(self):
        self.assertEqual(F.duration_days("P242DT12H45M40S"), 242)
        self.assertEqual(F.duration_days("PT36H"), 1)
        self.assertIsNone(F.duration_days(None))
        self.assertIsNone(F.duration_days("soon"))

    def test_links_only_when_the_page_answered(self):
        asked = []
        def ok(u):
            asked.append(u)
            return "jessica" in u
        p = {x["name"]: x for x in F.people_from(RAW, ok)}
        self.assertEqual(p["Jessica Watkins"]["bio"], "https://www.nasa.gov/people/jessica-watkins/")
        self.assertIsNone(p["Luke Delaney"]["bio"])
        self.assertTrue(all(u.startswith(("https://www.nasa.gov/", "https://www.asc-csa.gc.ca/")) for u in asked))   # no other agency's address is guessed
        self.assertIsNone(F.people_from(RAW)[0]["bio"])   # no check, no link


class Section(unittest.TestCase):
    D = {"fetched": "2026-12-12T17:00Z", "people": F.people_from(RAW)}

    def test_days_count_from_liftoff(self):
        self.assertEqual(P.days("2026-10-01T15:10:06Z", NOW), 72)
        self.assertEqual(P.days("2026-12-13T00:00:00Z", NOW), 0)

    def test_section(self):
        h = P.section(self.D, NOW)
        self.assertIn("Who is in space now", h)
        self.assertIn("Crew-13", h)
        self.assertIn("72 days in space on this flight", h)
        self.assertIn("10 people in space right now", h)
        self.assertNotIn("Starman", h)
        self.assertEqual(P.section(None, NOW), "")

    def test_built_live_page(self):
        p = ROOT / "dist/live/index.html"
        if not p.exists():
            self.skipTest("no build")
        self.assertIn("Who is in space now", p.read_text(encoding="utf-8"))

    def test_saved_record_is_usable(self):
        d = P.load()
        self.assertTrue(d and d["people"])
        for p in d["people"]:
            self.assertTrue(p["name"] and p["agency"] and p["since"])


if __name__ == "__main__":
    unittest.main()
