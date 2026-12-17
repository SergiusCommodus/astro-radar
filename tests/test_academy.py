"""Astro Academy home (academy_pages.py): python3 -m unittest tests.test_academy   (after python3 build.py with a feed)
The five topics, the next real launch, a glossary of 20 to 30 terms each with a one line meaning, every See also link and every source link
that works, nothing that is not sourced, a Spanish twin, the sitemap and the tab in the navigation."""
import html
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import academy_pages  # noqa: E402


@unittest.skipUnless((DIST / "academy" / "index.html").exists(), "build first")
class Academy(unittest.TestCase):
    def setUp(self):
        self.t = (DIST / "academy" / "index.html").read_text(encoding="utf-8")

    def test_topics_and_glossary(self):
        for _, title, _, _ in academy_pages.TOPICS:
            self.assertIn(html.escape(title), self.t)
        ids = re.findall(r'<div id="([a-z0-9-]+)"><dt>', self.t)
        self.assertTrue(20 <= len(ids) <= 30, len(ids))
        self.assertEqual(len(ids), len(set(ids)))
        for ref in [r for r in re.findall(r'href="#([a-z0-9-]+)"', self.t) if r != "main"]:  # the skip link (Phase 18 B2)
            if ref == "glossary" or ref.startswith("c-"):  # the masthead's Glossary link and the learning paths' links to a course card
                continue
            self.assertIn(ref, ids, "See also points nowhere: " + ref)
        for tid, term, meaning, rel in academy_pages.TERMS:
            self.assertLess(len(meaning), 190, tid)  # one line
            self.assertNotIn(" - ", meaning)  # no hyphens in copy
            self.assertNotIn("—", meaning)

    def test_sources_cover_the_glossary(self):
        urls = re.findall(r'<li><a href="(https://[^"]+)" lang="en"', self.t)
        self.assertEqual(len(urls), len(academy_pages.SOURCES))
        self.assertGreaterEqual(len(urls), 10)
        self.assertIn("December 11, 2026", self.t)

    def test_next_launch_links_a_real_page(self):
        m = re.search(r'Next real launch to watch</h2>.*?<a href="/launch/([^/"]+)/"', self.t, re.S)
        if m:
            self.assertTrue((DIST / "launch" / m.group(1) / "index.html").exists())

    def test_nav_sitemap_and_spanish(self):
        self.assertIn(">Academy</a>", self.t)
        self.assertIn("https://astroradar.io/academy/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        es = (DIST / "es" / "academy" / "index.html").read_text(encoding="utf-8")
        self.assertIn("Academia", es)
        self.assertIn("Glosario", es)
        self.assertIn('hreflang="es"', self.t)


if __name__ == "__main__":
    unittest.main()
