"""Missions now (Phase 10 M2): the Horizons parser on a real saved answer, the distance rules, the record and the built page."""
import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import fetch_missions as F  # noqa: E402
import launch_pages  # noqa: E402
import missions_page as M  # noqa: E402

C = 299792.458  # km/s
NOW = datetime(2026, 12, 12, 18, 5, tzinfo=timezone.utc)


class Parse(unittest.TestCase):
    def test_voyager1_from_a_real_answer(self):
        # saved from NASA JPL Horizons, Voyager 1 (-31) seen from the Earth's center, 12 December 2026 18:00 UTC
        text = json.loads((ROOT / "tests/missions/horizons_-31.json").read_text(encoding="utf-8"))["result"]
        v = F.parse_vectors(text)
        self.assertAlmostEqual(v["km"] / C, v["lt"], delta=1.0)           # the light time is the range over c
        self.assertTrue(2.5e10 < v["km"] < 2.7e10, v)                       # about 25.9 billion km, 173 au
        self.assertTrue(14 < v["rr"] < 16, v)                               # moving away at about 15 km/s

    def test_no_rows_is_an_error(self):
        with self.assertRaises(ValueError):
            F.parse_vectors("No ephemeris for target")

    def test_a_failed_mission_keeps_its_last_entry_marked_stale(self):
        old = {"missions": [{"key": "voyager1", "km": 1.0, "rr": 2.0, "lt": 3.0, "asof": "2026-12-01T00:00Z", "photo": None}]}
        def boom(t):
            raise ValueError("down")
        rec = F.build(NOW, old, boom)
        self.assertEqual([m["key"] for m in rec["missions"]], ["voyager1"])
        self.assertTrue(rec["missions"][0]["stale"])
        self.assertEqual(rec["missions"][0]["asof"], "2026-12-01T00:00Z")


class Rules(unittest.TestCase):
    def test_distance_text_is_the_site_rule(self):
        for km in (9280031.4, 160384124.5, 25945311809.0, 0.5):
            self.assertEqual(M.mi(km), launch_pages.mi(km))

    def test_light_time(self):
        self.assertEqual(M.lt_text(5.6), "6 s")
        self.assertEqual(M.lt_text(667.8), "11 min")
        self.assertEqual(M.lt_text(86544.2), "24 h 2 min")

    def test_moved_on_at_the_range_rate(self):
        m = {"km": 1000.0, "rr": 2.0, "asof": "2026-12-12T18:00Z"}
        self.assertAlmostEqual(M.km_at(m, NOW), 1000 + 2 * 300)


class Record(unittest.TestCase):
    D = M.load()

    def test_record(self):
        self.assertTrue(self.D)
        for m in self.D["missions"]:
            self.assertTrue(m["km"] > 0 and m["lt"] > 0, m["name"])
            self.assertTrue(m["page"].startswith("https://science.nasa.gov/"), m["name"])
            ph = m.get("photo")
            if ph:
                self.assertTrue((ROOT / "data/missions" / ph["file"]).exists(), m["name"])
                self.assertTrue(ph["url"].startswith("https://images.nasa.gov/details/"))
                self.assertTrue(ph["title"] and ph["credit"] and ph["date"])

    def test_page_text(self):
        h = M.body(self.D, NOW)
        for m in self.D["missions"]:
            self.assertIn(m["name"], h)
        import re
        self.assertIsNone(re.search(r"[A-Za-z0-9]-[A-Za-z0-9]", re.sub(r"<[^>]+>|https?://\S+", " ", h).replace("jpg", "").replace("JPL-Caltech", "JPL")), "a hyphen in copy")

    def test_old_record_is_not_moved_on(self):
        late = NOW + timedelta(days=3)
        h = M.card(self.D["missions"][0], late, False)
        self.assertNotIn("data-rr", h)
        self.assertIn("As of", h)


if __name__ == "__main__":
    unittest.main()
