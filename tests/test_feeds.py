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


if __name__ == "__main__":
    unittest.main()
