"""Phase 18 E: the year page, the replays page, the mission briefs and the provider pages' year line.
python -m unittest tests.test_launch_history (the Built checks need a build with a feed)"""
import json
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
DIST = ROOT / "dist"

import flagship  # noqa: E402
import replays_page  # noqa: E402
import stats_page  # noqa: E402
import year_page  # noqa: E402


def text(h):
    h = re.sub(r"<(script|style)\b.*?</\1>", " ", h, flags=re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))


class Year(unittest.TestCase):
    def setUp(self):
        self.d = stats_page.load()
        if not self.d:
            self.skipTest("no data/history/stats.json")

    def test_counts_match_the_record(self):
        L = year_page.flown(self.d)
        self.assertEqual(len(L), sum(1 for l in self.d["launches"] if l.get("status") in stats_page.FLOWN))
        b = year_page.body(self.d)
        t = text(b)
        self.assertIn(f"{len(L):,}", t)
        # every launch of the record is on the page by its own name
        for l in L[:40]:
            self.assertIn(year_page.short(l).split(" ")[0], t)

    def test_no_hyphens_in_our_words(self):
        t = text(year_page.body(self.d))
        names = {str(l.get(k, "")) for l in self.d["launches"] for k in ("name", "rocket", "provider", "pad", "location")}
        for n in names:
            t = t.replace(n, " ")
        for l in self.d["launches"]:
            t = t.replace(year_page.short(l), " ")
        self.assertNotRegex(t, r"[A-Za-z]-[A-Za-z]", "a hyphen in the year page's own copy")

    def test_spanish_table(self):
        es = year_page.es_table(self.d)
        self.assertTrue(es.get("static") or es.get("exact"))


class Replays(unittest.TestCase):
    # the shape launch_pages.build_pages passes: providers.json's entries (key, n), not a made up one (the first version read
    # "name" by the feed's key and showed "Launch provider" for every replay)
    PROV = {p["key"]: p for p in json.loads((ROOT / "data" / "providers.json").read_text(encoding="utf-8"))["providers"]}

    def test_keeps_only_flights_with_a_safe_replay_newest_first(self):
        feed = {"recent": [
            {"id": "a", "veh": "Falcon 9", "utc": "2026-12-10T10:00:00Z", "vid": "https://www.youtube.com/watch?v=x1", "prov": "spacex"},
            {"id": "b", "veh": "Falcon 9", "utc": "2026-12-12T10:00:00Z", "vid": "https://www.youtube.com/watch?v=x2", "prov": "spacex"},
            {"id": "c", "veh": "Electron", "utc": "2026-12-11T10:00:00Z"},                       # no replay
            {"id": "d", "veh": "Electron", "utc": "not a time", "vid": "https://example.com/v"},  # a bad time
            {"id": "e", "veh": "Electron", "utc": "2026-12-11T10:00:00Z", "vid": "javascript:alert(1)"},
            "not a launch",
            {"id": "f", "utc": "2026-12-11T10:00:00Z", "vid": "https://example.com/v"},          # no rocket
        ]}
        got = replays_page.items(feed, self.PROV)
        self.assertEqual([x[0]["id"] for x in got], ["b", "a"])
        self.assertEqual(got[0][3], "SpaceX")

    def test_names_from_providers_json(self):
        feed = {"recent": [{"id": "r", "veh": "Electron", "utc": "2026-12-11T10:00:00Z", "vid": "https://www.youtube.com/watch?v=x3", "prov": "rocketlab"}]}
        self.assertEqual(replays_page.items(feed, self.PROV)[0][3], "Rocket Lab")
        self.assertEqual(replays_page.items(feed, list(self.PROV.values()))[0][3], "Rocket Lab")

    def test_empty_feed(self):
        self.assertEqual(replays_page.items({}, {}), [])
        self.assertEqual(replays_page.items({"recent": None}, {}), [])


class Briefs(unittest.TestCase):
    def setUp(self):
        self.d = flagship.load()

    def test_every_brief_has_official_https_sources_and_spanish(self):
        self.assertTrue(self.d.get("read"), "the day the pages were read")
        for k, m in self.d["missions"].items():
            self.assertTrue(m.get("links"), k)
            for x in m["links"]:
                self.assertTrue(x["url"].startswith("https://"), x["url"])
            self.assertTrue(m.get("es", {}).get("what") and m["es"].get("where"), k + " has its Spanish")
            for s in (m["what"], m["where"]):
                self.assertNotRegex(s, r"\d\s?(km|mi)\b", "distances are never written by hand: " + k)

    def test_matched_by_id_or_name_and_nothing_otherwise(self):
        k, m = next(iter(self.d["missions"].items()))
        self.assertIn("Mission brief", flagship.section({"id": k}, self.d))
        if m.get("match"):
            self.assertIn("Mission brief", flagship.section({"id": "zz", "mis": m["match"].upper()}, self.d))
        self.assertEqual(flagship.section({"id": "nothing", "mis": "No such mission"}, self.d), "")

    def test_spanish_covers_every_brief(self):
        st = flagship.es_table(self.d)["static"]
        for m in self.d["missions"].values():
            self.assertIn(m["what"], st)
            self.assertIn(m["where"], st)


@unittest.skipUnless((DIST / "launches.json").exists(), "needs a build with a feed")
class Built(unittest.TestCase):
    def test_year_page_and_its_links(self):
        d = stats_page.load()
        y = d["year"]
        self.assertTrue((DIST / "year" / str(y) / "index.html").exists())
        self.assertTrue((DIST / "es" / "year" / str(y) / "index.html").exists())
        self.assertIn(f'href="/year/{y}/"', (DIST / "stats" / "index.html").read_text(encoding="utf-8"))
        self.assertIn(f"/year/{y}/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))

    def test_replays_page(self):
        h = (DIST / "replays" / "index.html").read_text(encoding="utf-8")
        feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
        n = len(replays_page.items(feed, {}))
        self.assertEqual(h.count("<li data-prov="), n, "one row per flight with a replay")
        self.assertNotIn(" · </span>", h, "no empty result after a dot")
        self.assertTrue((DIST / "es" / "replays" / "index.html").exists())

    def test_provider_pages_next_three_and_year(self):
        d = stats_page.load()
        for p in (DIST / "provider").glob("*/index.html"):
            h = p.read_text(encoding="utf-8")
            if "<h2>Next launches</h2>" in h:
                main = h.split("<h2>Next launches</h2>", 1)[1].split("<h2", 1)[0]
                before_fold = main.split('<details class="fold">', 1)[0]
                self.assertLessEqual(before_fold.count('href="/launch/'), 3 * 2, p.parent.name + " shows at most three before the fold")
            if f"<h2>{d['year']} so far</h2>" in h:
                self.assertIn(f'href="/year/{d["year"]}/"', h)


if __name__ == "__main__":
    unittest.main()
