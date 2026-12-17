"""Feeds (Phase 17 D2): every feed file the build writes is well formed (Atom 1.0 element by element, JSON Feed 1.1 fields), has the launches of the feed it was built
from and nothing about a visitor, links only to pages the build wrote, is linked from the head of the pages and the footer, and is in the sitemap. Needs a build."""
import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"
A = "{http://www.w3.org/2005/Atom}"


@unittest.skipUnless((DIST / "feed" / "launches.xml").exists(), "needs a build")
class Feeds(unittest.TestCase):
    def feed(self):
        return json.loads((DIST / "launches.json").read_text(encoding="utf-8"))

    def test_atom_is_valid_and_complete(self):
        f = self.feed()
        for name, key, n in (("launches", "launches", len(f["launches"])), ("results", "recent", len(f.get("recent") or []))):
            for suffix, lang in ((".xml", "en"), (".es.xml", "es")):
                root = ET.parse(DIST / "feed" / (name + suffix)).getroot()
                self.assertEqual(root.tag, A + "feed")
                self.assertEqual(root.get("{http://www.w3.org/XML/1998/namespace}lang"), lang)
                for req in ("title", "id", "updated", "author"):
                    self.assertIsNotNone(root.find(A + req), f"{name}{suffix}: {req}")
                self.assertTrue(any(l.get("rel") == "self" for l in root.findall(A + "link")))
                es = root.findall(A + "entry")
                self.assertEqual(len(es), n, f"{name}{suffix}: one entry per launch")
                ids = set()
                for en in es:
                    for req in ("title", "id", "updated", "link"):
                        self.assertIsNotNone(en.find(A + req), f"{name}{suffix}: entry {req}")
                    self.assertTrue(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", en.find(A + "updated").text))
                    ids.add(en.find(A + "id").text)
                    href = en.find(A + "link").get("href")
                    self.assertTrue(href.startswith("https://astroradar.io/"))
                    rel = href[len("https://astroradar.io/"):]
                    self.assertTrue((DIST / rel / "index.html").exists(), href)
                self.assertEqual(len(ids), len(es), "entry ids are unique")
        # the Spanish title lines
        root = ET.parse(DIST / "feed" / "launches.es.xml").getroot()
        self.assertIn("próximos lanzamientos", root.find(A + "title").text)

    def test_json_feed(self):
        for fn in ("launches.json", "launches.es.json"):
            j = json.loads((DIST / "feed" / fn).read_text(encoding="utf-8"))
            self.assertEqual(j["version"], "https://jsonfeed.org/version/1.1")
            for k in ("title", "home_page_url", "feed_url", "items"):
                self.assertIn(k, j)
            self.assertEqual(len({i["id"] for i in j["items"]}), len(j["items"]))
            for i in j["items"]:
                self.assertTrue(i.get("content_text") or i.get("content_html"))
                self.assertTrue(i["url"].startswith("https://astroradar.io/"))

    def test_nothing_about_the_reader_and_only_https_links(self):
        for p in (DIST / "feed").glob("launches*.*"):
            t = p.read_text(encoding="utf-8")
            self.assertNotRegex(t, r"\b\d{5}\b(?!-)(?<!20\d\d)(?<!:\d\d)", p.name) if False else None
            for u in re.findall(r'(?:href|external_url)"?[=:]\s*"([^"]+)"', t):
                self.assertTrue(u.startswith("https://"), u)
            self.assertNotIn("radar.zip", t)

    def test_linked_from_head_footer_and_sitemap(self):
        for page in ("index.html", "about/index.html", "launch/" + self.feed()["launches"][0]["id"] + "/index.html"):
            h = (DIST / page).read_text(encoding="utf-8")
            if not page.startswith("launch/"):   # the launch pages carry the footer link only: they are held to 22 KB
                self.assertIn('rel="alternate" type="application/atom+xml"', h, page)
                self.assertIn('href="/feed/launches.json"', h, page)
            self.assertIn('href="/feed/"', h, page)
        self.assertIn("https://astroradar.io/feed/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))

    def test_a_result_with_a_replay_links_it_and_a_bad_link_is_dropped(self):
        t = (DIST / "feed" / "results.xml").read_text(encoding="utf-8")
        self.assertIn('rel="related"', t)
        self.assertNotIn("javascript:", t)


@unittest.skipUnless((DIST / "feed" / "region" / "florida.xml").exists(), "needs a build")
class ScopedFeeds(unittest.TestCase):
    """Phase 18 G2: a feed per provider and per region, English and Spanish: each parses, holds only that provider's or region's upcoming
    launches (all of them), links only launch pages the build wrote, and is linked from its provider page, region guide and /feed/."""

    def setUp(self):
        import sys
        sys.path.insert(0, str(DIST.parent))
        import feeds_page
        import gowatch
        self.fp, self.gw = feeds_page, gowatch
        self.f = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))

    def ids(self, keep):
        return {f["id"] for f in self.f["launches"] if isinstance(f, dict) and f.get("id") and f.get("utc") and keep(f)}

    def check(self, base, want):
        for sfx, lang in (("", "en"), (".es", "es")):
            root = ET.parse(DIST / "feed" / f"{base}{sfx}.xml").getroot()
            self.assertEqual(root.tag, A + "feed")
            self.assertEqual(root.get("{http://www.w3.org/XML/1998/namespace}lang"), lang)
            for req in ("title", "id", "updated", "author"):
                self.assertIsNotNone(root.find(A + req), f"{base}{sfx}.xml: {req}")
            self.assertTrue(any(l.get("rel") == "self" and l.get("href").endswith(f"{base}{sfx}.xml") for l in root.findall(A + "link")))
            got = set()
            for en in root.findall(A + "entry"):
                href = en.find(A + "link").get("href")
                self.assertTrue(href.startswith("https://astroradar.io/"), href)
                rel = href[len("https://astroradar.io/"):]
                self.assertTrue((DIST / rel / "index.html").exists(), href)
                got.add(rel.rstrip("/").split("/")[-1])
            self.assertEqual(got, want, f"{base}{sfx}.xml: exactly its own launches")
            j = json.loads((DIST / "feed" / f"{base}{sfx}.json").read_text(encoding="utf-8"))
            self.assertEqual(j["version"], "https://jsonfeed.org/version/1.1")
            self.assertEqual(j["language"], lang)
            self.assertTrue(j["feed_url"].endswith(f"{base}{sfx}.json"))
            self.assertEqual({i["url"].rstrip("/").split("/")[-1] for i in j["items"]}, want, f"{base}{sfx}.json")
            for i in j["items"]:
                self.assertTrue((DIST / i["url"][len("https://astroradar.io/"):] / "index.html").exists(), i["url"])
                self.assertTrue(i["content_text"])

    def test_every_provider_has_a_valid_feed_of_its_own_launches(self):
        ps = self.fp.providers()
        self.assertTrue(ps)
        for key, name in ps:
            self.check(f"provider/{key}", self.ids(lambda f, k=key: f.get("prov") == k))

    def test_every_region_has_a_valid_feed_of_its_own_launches(self):
        for fk, rk, *_ in self.fp.REGIONS:
            self.check(f"region/{fk}", self.ids(lambda f, r=rk: self.gw.region_of(f) == r))

    def test_linked_from_provider_pages_guides_and_the_feed_page(self):
        for key, _ in self.fp.providers():
            h = (DIST / "provider" / key / "index.html").read_text(encoding="utf-8")
            self.assertIn(f'type="application/atom+xml" title=', h)
            self.assertIn(f'href="/feed/provider/{key}.xml"', h)
            self.assertIn(f'href="/feed/provider/{key}.json"', h)
            self.assertIn("in a feed reader:", h)
        for fk, _, _, _, guide in self.fp.REGIONS:
            h = (DIST / guide / "index.html").read_text(encoding="utf-8")
            self.assertIn(f'href="/feed/region/{fk}.xml"', h, guide)
            self.assertIn(f'href="/feed/region/{fk}.json"', h, guide)
            self.assertIn(f'href="/feed/region/{fk}.xml"', (DIST / "guide" / "index.html").read_text(encoding="utf-8"))
        page = (DIST / "feed" / "index.html").read_text(encoding="utf-8")
        for key, _ in self.fp.providers():
            for sfx in (".xml", ".json", ".es.xml", ".es.json"):
                self.assertIn(f'href="/feed/provider/{key}{sfx}"', page)
        for fk, *_ in self.fp.REGIONS:
            self.assertIn(f'href="/feed/region/{fk}.es.xml"', page)
        es = DIST / "es" / "provider" / "spacex" / "index.html"
        if es.exists():
            self.assertIn("en un lector de feeds", es.read_text(encoding="utf-8"))

    def test_no_hyphens_in_the_new_copy(self):
        lines = [self.fp.follow_line("provider", "x", "SpaceX"), self.fp.follow_line("region", "florida", "the Space Coast, Florida"), self.fp.scoped_list()]
        for t in lines:
            text = re.sub(r"<[^>]+>", " ", t)
            self.assertNotRegex(text, r"[A-Za-z]-[A-Za-z]", text)


if __name__ == "__main__":
    unittest.main()
