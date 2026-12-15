"""Local notes on the region guides (gowatch.local_notes, Phase 16 B3): every line is official, with its source and the day it was read, or says it is a gap;
the sources are pages the research read (docs/research_localnotes_dec2026.json); no hyphens in copy; Spanish for every line."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OFFICIAL = ("cameroncountytx.gov", "www.starbase.texas.gov", "forecast.weather.gov", "aa.usno.navy.mil", "www.nps.gov", "kennedyspacecenter.com", "www.nasa.gov")


class Notes(unittest.TestCase):
    def setUp(self):
        self.notes = json.loads((ROOT / "data/local_notes.json").read_text(encoding="utf-8"))["notes"]
        res = json.loads((ROOT / "docs/research_localnotes_dec2026.json").read_text(encoding="utf-8"))
        self.read = {i["page"] for i in res["items"] if i["status"] == "read"}

    def test_every_line_has_an_official_source_read_or_is_a_gap(self):
        for r, ns in self.notes.items():
            for n in ns:
                self.assertRegex(n["read"], r"^\d{4}-\d\d-\d\d$")
                self.assertIn(n["kind"], ("official", "gap"))
                if n["kind"] == "gap":
                    self.assertFalse(n["src"], "a gap names no source")
                    continue
                self.assertTrue(n["src"], f"{r}/{n['h']}: an official line needs a source")
                for t, u in n["src"]:
                    self.assertIn(urlparse(u).hostname, OFFICIAL, u)
                    self.assertTrue(u.startswith("https://"), u)
                    self.assertIn(u, self.read, f"{u} was not read by the research")

    def test_no_hyphens_and_spanish(self):
        es = json.loads((ROOT / "data/es/97-localnotes.json").read_text(encoding="utf-8"))["exact"]
        for r, ns in self.notes.items():
            for n in ns:
                for k in (n["h"], n["p"]):
                    self.assertNotRegex(k, r"\w-\w", k[:50])
                    self.assertIn(k, es)
                    self.assertNotRegex(es[k], r"\w-\w")

    @unittest.skipUnless((DIST / "starbase/index.html").exists(), "needs a build")
    def test_built_pages_show_them_with_the_day(self):
        for slug, r in (("starbase", "starbase"), ("vandenberg", "vandenberg"), ("spacecoast", "cape")):
            h = (DIST / slug / "index.html").read_text(encoding="utf-8")
            self.assertIn("<h2>Local notes</h2>", h)
            for n in self.notes[r]:
                self.assertIn(n["h"], h)
            self.assertIn("read Dec 15, 2026", h)
            s = (DIST / "es" / slug / "index.html").read_text(encoding="utf-8")
            self.assertIn("Notas locales", s)


if __name__ == "__main__":
    unittest.main()
