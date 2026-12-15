"""Find and share (Part C, cities.py): python3 -m unittest tests.test_growth   (after python3 build.py with a feed)
The city pages (/see/, /see/<city>/) and the What was that in the sky? pages (/sky/<id>/): each in the sitemap with its Spanish twin, valid
Event and ItemList markup pointing at pages the build wrote, the city verdicts the site's own model gives (scripts/city_view.cjs run again
here), only real data, and the links between them."""
import json, pathlib, re, shutil, subprocess, sys, unittest
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SITE = "https://astroradar.io/"
CITIES = json.loads((ROOT / "data/cities.json").read_text(encoding="utf-8"))["cities"]
sys.path.insert(0, str(ROOT))


def read(rel):
    return (DIST / rel / "index.html").read_text(encoding="utf-8")


def lds(html):
    return [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]


def events(obj):
    """every Event in a JSON LD block, at the top or as ItemList items"""
    if obj.get("@type") == "Event":
        yield obj
    for it in obj.get("itemListElement") or []:
        if (it.get("item") or {}).get("@type") == "Event":
            yield it["item"]


def sky_dirs():
    p = DIST / "sky"
    return sorted(x.name for x in p.iterdir() if (x / "index.html").exists()) if p.exists() else []


@unittest.skipUnless((DIST / "see" / "index.html").exists() and (DIST / "launches.json").exists(), "build first with a feed: python3 build.py")
class Growth(unittest.TestCase):
    def test_every_page_in_the_sitemap_with_its_twin(self):
        sm = (DIST / "sitemap.xml").read_text(encoding="utf-8")
        rels = ["see"] + ["see/" + c["key"] for c in CITIES] + ["sky/" + i for i in sky_dirs()]
        for rel in rels:
            self.assertIn(f"<loc>{SITE}{rel}/</loc>", sm, rel)
            self.assertTrue((DIST / "es" / rel / "index.html").exists(), "no Spanish twin: " + rel)
            h = read(rel)
            self.assertIn(f'hreflang="es" href="{SITE}es/{rel}/"', h, rel)
            self.assertIn(f'<link rel="canonical" href="{SITE}{rel}/">', h, rel)

    def test_event_markup_is_valid(self):
        rels = ["see"] + ["see/" + c["key"] for c in CITIES] + ["sky/" + i for i in sky_dirs()]
        seen = 0
        for rel in rels:
            for obj in lds(read(rel)):
                self.assertEqual(obj.get("@context"), "https://schema.org", rel)
                if obj.get("@type") == "ItemList":
                    items = obj["itemListElement"]
                    self.assertEqual([x["position"] for x in items], list(range(1, len(items) + 1)), rel)
                    for x in items:
                        url = x.get("url") or (x.get("item") or {}).get("url")
                        self.assertTrue(url and url.startswith(SITE), rel)
                        self.assertTrue((DIST / url[len(SITE):] / "index.html").exists(), f"{rel}: {url} was not written")
                for ev in events(obj):
                    seen += 1
                    for k in ("name", "startDate", "eventStatus", "eventAttendanceMode", "location", "url"):
                        self.assertIn(k, ev, f"{rel}: Event without {k}")
                    datetime.fromisoformat(ev["startDate"].replace("Z", "+00:00"))
                    self.assertTrue(ev["eventStatus"].startswith("https://schema.org/Event"), rel)
                    self.assertTrue(ev["location"].get("name"), rel)
                    self.assertNotIn("Unknown Payload", ev["name"])
                    if "previousStartDate" in ev:
                        self.assertEqual(ev["eventStatus"], "https://schema.org/EventRescheduled")
                    if ev.get("image"):
                        self.assertTrue((DIST / ev["image"][len(SITE):]).exists(), ev["image"])
        self.assertGreater(seen, 0, "no Event markup on the new pages")

    def test_verdicts_are_the_models(self):
        """each city page's verdicts are what the site's model says for that ZIP (city_view.cjs run again, independently of the build)"""
        if not shutil.which("node"):
            self.skipTest("node not found")
        import cities
        feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
        now = datetime.now(timezone.utc)
        up = [f for f in feed.get("launches") or [] if cities.modeled(f) and cities._dt(f["utc"]) > now and f.get("st") != "flight"]
        out = json.loads(subprocess.run(["node", str(ROOT / "scripts/city_view.cjs")], input=json.dumps({"cities": cities.cities(), "launches": up}),
                                        capture_output=True, text=True, encoding="utf-8", check=True).stdout)
        checked = 0
        for c in CITIES:
            h = read("see/" + c["key"])
            for fid, lvl in re.findall(r'<li><a href="/launch/([^/]+)/">.*?<b class="lvl l\d">([^<]+)</b>', h):
                if fid in out:
                    self.assertEqual(lvl, out[fid][c["key"]]["level"], f"{c['key']} {fid}")
                    checked += 1
        self.assertGreater(checked, 0)

    def test_city_points_are_the_zip_table(self):
        import cities
        for c in cities.cities():
            self.assertTrue(re.fullmatch(r"\d{5}", c["zip"]))
            self.assertTrue(24 < c["lat"] < 36 and -125 < c["lon"] < -78, c)
            self.assertIn(f'is ZIP {c["zip"]}.', read("see/" + c["key"]))

    def test_twenty_six_cities_in_three_regions(self):
        import cities
        cs = cities.cities()
        self.assertEqual(len(cs), 26)
        self.assertEqual(len({c["key"] for c in cs}), 26)
        self.assertEqual({c["region"] for c in cs}, {"spacecoast", "vandenberg", "starbase"})
        idx = read("see")
        for c in cs:
            self.assertIn(f'href="/see/{c["key"]}/"', idx)
        self.assertIn("/starbase/", read("see/houston"))
        self.assertNotIn("Other cities near the same coast: <a href=\"/see/houston/\"", read("see/houston"))

    def test_sky_pages_are_flown_launches_with_their_card(self):
        feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
        byid = {f["id"]: f for f in (feed.get("launches") or []) + (feed.get("recent") or []) if isinstance(f, dict) and f.get("id")}
        now = datetime.now(timezone.utc)
        for i in sky_dirs():
            self.assertIn(i, byid, "a sky page for a launch not in the feed")
            self.assertLessEqual(datetime.fromisoformat(byid[i]["utc"].replace("Z", "+00:00")), now, "a sky page for a launch still to come")
            h = read("sky/" + i)
            self.assertIn(f'href="/launch/{i}/"', h)
            if (DIST / "launch" / i / "share.jpg").exists():
                self.assertIn(f'<meta property="og:image" content="{SITE}launch/{i}/share.jpg">', h)
            self.assertIn("modeled estimate", h)
            self.assertNotRegex(h, r"\ba [AEIO]", "a before a vowel")
            self.assertNotIn("undefined", h)

    def test_links_between_them(self):
        self.assertIn('href="/see/"', read("guide"))
        idx = read("see")
        for c in CITIES:
            self.assertIn(f'href="/see/{c["key"]}/"', idx)
            self.assertIn('href="/see/', read("see/" + c["key"]))
        for i in sky_dirs():
            self.assertIn(f'href="/sky/{i}/"', read("launch/" + i), "a flown launch links its sky page")
        t = read("tonight")
        for i in sky_dirs():
            self.assertIn(f'/sky/{i}/', t, "the tonight page lists the week's sky pages")
        nf = (DIST / "launch.js").read_text(encoding="utf-8")
        self.assertIn("(?:launch|sky)", nf, "a gone sky page goes to the radar")

    def test_card_note_and_article(self):
        import cities, launch_pages as lp
        self.assertEqual(cities.an("Electron"), "an Electron")
        self.assertEqual(cities.an("Atlas V"), "an Atlas V")
        self.assertEqual(cities.an("Falcon 9"), "a Falcon 9")
        self.assertEqual(lp.card_note({"res": "success"}, "recent", {}), "Launched · Success")
        self.assertIsNone(lp.card_note({"res": None}, "recent", {}))
        cs = [{"key": "miami", "name": "Miami"}, {"key": "orlando", "name": "Orlando"}]
        ctx = {"city_list": cs, "city_views": {"x": {"miami": {"level": "Maybe", "az": 0, "padKm": 300},
                                                     "orlando": {"level": "Likely", "az": 90, "padKm": 80}}}}
        self.assertEqual(lp.card_note({"id": "x"}, "up", ctx), "May be seen from Orlando, look east")
        ctx["city_views"]["x"]["orlando"]["level"] = "Maybe"
        self.assertIsNone(lp.card_note({"id": "x"}, "up", ctx), "a Maybe never goes on a card")
        ctx["city_views"]["x"]["orlando"]["level"] = "Yes"
        ctx["now"] = datetime(2026, 12, 2, 9, tzinfo=timezone.utc)
        self.assertEqual(lp.card_note({"id": "x", "utc": "2026-12-02T10:00:00Z"}, "up", ctx), "May be seen from Orlando, look east")
        self.assertIsNone(lp.card_note({"id": "x", "utc": "2026-12-02T08:05:00Z"}, "up", ctx), "after liftoff, never may be seen")


if __name__ == "__main__":
    unittest.main()
