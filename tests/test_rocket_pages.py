"""Rocket pages (rocket_pages.py, scripts/fetch_rockets.py): the fetch keeps only Launch Library's own numbers, every page carries its source
and date, launch and provider pages link their rocket, the sitemap lists them, and the Spanish twin exists. Needs a build in dist/."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))
import fetch_rockets  # noqa: E402
import rocket_pages  # noqa: E402

RAW = json.loads((ROOT / "tests/rockets_ll2.json").read_text(encoding="utf-8"))


class Fetch(unittest.TestCase):
    def test_builds_from_the_saved_answer(self):
        out = fetch_rockets.build([RAW], "2026-12-12T00:00:00Z")
        names = {r["name"] for r in out["rockets"]}
        self.assertIn("Falcon 9", names)
        f9 = next(r for r in out["rockets"] if r["name"] == "Falcon 9")
        self.assertEqual(f9["total"], 655)
        self.assertEqual(f9["maiden"], "2018-05-11")
        self.assertTrue(f9["info"].startswith("https://"))
        self.assertEqual(out["rockets"], sorted(out["rockets"], key=lambda r: (-(r.get("total") or 0), r["name"])))

    def test_nothing_invented_and_links_are_https(self):
        r = fetch_rockets.rocket_of({"id": 1, "name": "X", "info_url": "http://x.example", "wiki_url": "javascript:1", "length": "tall", "description": "Details TBD"})
        self.assertEqual(r, {"id": 1, "name": "X"})

    def test_description_has_no_hyphen_between_letters(self):
        self.assertEqual(fetch_rockets.clean("A two-stage rocket that flies from the Cape every week."), "A two stage rocket that flies from the Cape every week.")

    def test_empty_answer_keeps_the_last_copy(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "e.json"
            p.write_text(json.dumps({"results": []}), encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts/fetch_rockets.py"), str(Path(d) / "o.json"), "--from-file", str(p)], capture_output=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertFalse((Path(d) / "o.json").exists())


class Slugs(unittest.TestCase):
    def test_slug_and_key(self):
        self.assertEqual(rocket_pages.slug_of("Space Launch System (SLS)"), "space-launch-system-sls")
        self.assertEqual(rocket_pages.slug_of("Long March 3B/E"), "long-march-3b-e")
        self.assertEqual(rocket_pages.key("Proton-M"), rocket_pages.key("Proton M"))

    def test_slugs_unique(self):
        s = [r["slug"] for r in rocket_pages.data()["rockets"]]
        self.assertEqual(len(s), len(set(s)))


@unittest.skipUnless((DIST / "rocket/index.html").exists(), "needs a build")
class Built(unittest.TestCase):
    def test_every_page_has_source_and_date(self):
        pages = list((DIST / "rocket").glob("*/index.html"))
        self.assertGreater(len(pages), 100)
        for p in pages:
            h = p.read_text(encoding="utf-8")
            self.assertIn("Launch Library 2", h, p)
            self.assertTrue(re.search(r"fetched \d{4}-\d\d-\d\d", h) or "launch feed (Launch Library 2)" in h, p)
            self.assertNotIn(" - ", re.sub(r"<[^>]+>", "", h).split("Specs and flight")[0].replace("Astro Radar - ", ""), p)

    def test_launch_page_links_its_rocket(self):
        hits = 0
        for p in (DIST / "launch").glob("*/index.html"):
            h = p.read_text(encoding="utf-8")
            if re.search(r'<dt>Vehicle</dt><dd><a href="/rocket/[a-z0-9-]+/">', h):
                hits += 1
        self.assertGreater(hits, 3)

    def test_provider_page_lists_rockets(self):
        h = (DIST / "provider/spacex/index.html").read_text(encoding="utf-8")
        self.assertIn('href="/rocket/falcon-9/"', h)

    def test_sitemap_and_spanish_twin(self):
        sm = (DIST / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("https://astroradar.io/rocket/falcon-9/", sm)
        self.assertIn("https://astroradar.io/rocket/", sm)
        es = (DIST / "es/rocket/falcon-9/index.html").read_text(encoding="utf-8")
        self.assertIn("Fabricante", es)
        self.assertIn("Historial de vuelos", es)

    def test_numbers_are_launch_librarys(self):
        h = (DIST / "rocket/falcon-9/index.html").read_text(encoding="utf-8")
        f9 = next(r for r in rocket_pages.data()["rockets"] if r["name"] == "Falcon 9")
        self.assertIn(f"{int(f9['total']):,}", h)
        self.assertIn(str(f9["maiden"][:4]), h)


class ManufacturerLang(unittest.TestCase):
    """Phase 18 A1: the live crawl found /es/rocket/long-march-4c/ with the manufacturer's English name unmarked when it links a
    provider page (the plain name already carried lang="en"), so a screen reader read it as Spanish"""
    def test_every_manufacturer_is_marked_english(self):
        pages = sorted((DIST / "rocket").glob("*/index.html")) if (DIST / "rocket").exists() else []
        if not pages:
            self.skipTest("no build")
        import re
        for f in pages:
            m = re.search(r"Manufacturer</dt><dd>(<[^>]+>)", f.read_text(encoding="utf-8"))
            if m:
                self.assertIn('lang="en"', m.group(1), f)


if __name__ == "__main__":
    unittest.main()


class FeedPagesAndLessons(unittest.TestCase):
    """Phase 13 M5: every vehicle in the feed has a page, one the record lacks says only what the feed says, and lesson links go to lessons that exist."""

    def test_every_feed_vehicle_has_a_page(self):
        feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
        rocket_pages._DATA = None
        provs = json.loads((ROOT / "data/providers.json").read_text(encoding="utf-8"))["providers"]
        rocket_pages.add_feed_only(feed, provs)
        for f in feed["launches"] + feed.get("recent", []):
            r = rocket_pages.find(f["veh"])
            self.assertIsNotNone(r, f["veh"])
            self.assertTrue((DIST / "rocket" / r["slug"] / "index.html").exists(), f["veh"])
        rocket_pages._DATA = None

    def test_feed_only_page_makes_no_spec_claims(self):
        feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
        feed_only = [d for d in (DIST / "rocket").iterdir() if d.is_dir() and "it has no specs for this rocket yet" in (d / "index.html").read_text(encoding="utf-8")]
        for d in feed_only:
            t = (d / "index.html").read_text(encoding="utf-8")
            for word in ("Liftoff mass", "Height", "Flight record", "To low Earth orbit"):
                self.assertNotIn(word, t, d.name)

    def test_lesson_links_exist(self):
        for p in (DIST / "rocket").glob("*/index.html"):
            for h in re.findall(r'href="(/academy/[a-z0-9-]+/)"', p.read_text(encoding="utf-8")):
                self.assertTrue((DIST / h.lstrip("/") / "index.html").exists(), (p.parent.name, h))
        self.assertIn("Learn about it", (DIST / "rocket/falcon-9/index.html").read_text(encoding="utf-8"))
