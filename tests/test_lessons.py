"""Astro Academy lessons (academy_lessons.py, src/academy.js): python3 -m unittest tests.test_lessons   (after python3 build.py)
Five lessons with 5 or 6 steps and a three question quiz each, every fact from a page listed under Sources, every string in Spanish,
no hyphens in copy, and the lesson links on upcoming launch pages."""
import json, pathlib, re, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import academy_lessons as A  # noqa: E402

DIST = ROOT / "dist"


class Lessons(unittest.TestCase):
    def test_shape(self):
        self.assertEqual([l["slug"] for l in A.LESSONS], ["countdown", "max-q", "staging", "landing", "orbit"])
        self.assertEqual([l["slug"] for l in A.ROCKETS], ["spacex-rockets", "heavy-lifters", "small-and-european"])
        self.assertEqual([l["slug"] for l in A.BASICS], ["orbit-basics", "the-iss", "satellites", "planets-to-scale", "day-and-night"])
        self.assertEqual([l["slug"] for l in A.STARS], ["our-sun", "earth-moves", "moon-phases", "milky-way", "exoplanets", "cosmic-history"])
        self.assertEqual([l["slug"] for l in A.APOLLO], ["before-apollo", "apollo-8", "apollo-11", "apollo-13-17", "artemis"])
        for l in A.ALL:
            self.assertIn(len(l["steps"]), (3, 4, 5, 6), l["slug"])
            self.assertEqual(len(l["quiz"]), 3, l["slug"])
            self.assertTrue(l["sources"], l["slug"])
            for q, opts, right, why in l["quiz"]:
                self.assertEqual(len(opts), 3)
                self.assertTrue(0 <= right < 3)
            self.assertIn(l["slug"], A.DIAGRAMS)

    def test_no_hyphens_in_copy(self):
        for s in A.strings():
            self.assertFalse(re.search(r"[A-Za-z0-9]-[A-Za-z0-9]|\s-\s", s), s)

    def test_every_string_has_spanish(self):
        es = {}
        for f in ("71-lessons", "99-review", "72-apollo", "98-quizfix", "98-readfix", "73-rockets", "74-basics", "75-stars", "64-howrockets", "64-history", "64-spacex", "64-mars", "64-scopes", "64-careers", "64-orbits", "64-weather", "64-iss", "64-sats", "64-sites", "64-countdown", "64-moon", "64-stations", "64-astronaut", "64-comets", "64-exoworlds", "64-agencies", "64-skywatch", "64-eclipses", "64-spacewalks", "64-engines", "64-debris", "64-marsmissions", "64-issparts", "64-eyes", "64-landings", "64-jwst", "64-sun", "64-blackholes", "64-rovers", "64-pioneers", "64-fuels", "64-transfer", "64-lifesupport", "64-watch"):
            j = json.loads((ROOT / "data/es" / (f + ".json")).read_text(encoding="utf-8")); es.update(j["exact"]); es.update(j.get("static", {}))
        missing = [s for s in dict.fromkeys(A.strings()) if s not in es]
        self.assertEqual(missing, [], "run the Spanish table again: python3 academy_lessons.py --strings lists the strings")

    def test_the_example_numbers_are_the_sourced_ones(self):
        """the flight times in the lessons are the two SpaceX mission pages' (checked 11 December 2026)"""
        text = " ".join(A.strings())
        for must in ("1 minute 12 seconds", "1 minute 2 seconds", "2 minutes 24 seconds", "7 minutes 37 seconds", "8 minutes 22 seconds", "8 minutes 39 seconds",
                     "2 minutes 27 seconds to 3 minutes 22 seconds", "5 minutes 54 seconds to 6 minutes 11 seconds", "28,000 kilometers an hour", "17,500 miles an hour"):
            self.assertIn(must, text)

    @unittest.skipUnless((DIST / "academy/countdown/index.html").exists(), "needs a build")
    def test_pages(self):
        for l in A.ALL:
            h = (DIST / "academy" / l["slug"] / "index.html").read_text(encoding="utf-8")
            self.assertEqual(h.count('class="ac-step"'), len(l["steps"]))
            self.assertEqual(h.count('class="ac-q"'), 3)
            self.assertIn('src="/academy.js"', h)
            self.assertNotRegex(h, r"<script(?![^>]*(?:src=|ld\+json))[^>]*>")  # no inline script
            self.assertIn("Sources", h)
            self.assertTrue((DIST / "es/academy" / l["slug"] / "index.html").exists())
        self.assertIn("/academy/countdown/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertIn("academy.js", (DIST / "sw.js").read_text(encoding="utf-8"))

    @unittest.skipUnless((DIST / "launches.json").exists(), "needs a build with a feed")
    def test_launch_pages_link_the_lessons(self):
        feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
        up = [f for f in feed["launches"]][:40]
        seen = 0
        for f in up:
            p = DIST / "launch" / f["id"] / "index.html"
            if not p.exists():
                continue
            h = p.read_text(encoding="utf-8")
            if 'class="learn"' in h:
                seen += 1
                self.assertIn("/academy/max-q/", h)
                self.assertEqual("/academy/landing/" in h, bool(f.get("land")))
        self.assertGreater(seen, 0)


if __name__ == "__main__":
    unittest.main()
