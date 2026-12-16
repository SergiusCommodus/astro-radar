"""Printable launch calendar (Phase 17 D3): the page, its data, its no script fallback, its Spanish twin, its links and its print rules. Needs a build."""
import json
import re
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"


@unittest.skipUnless((DIST / "wall" / "index.html").exists(), "needs a build")
class Wall(unittest.TestCase):
    def test_data_matches_the_feed(self):
        h = (DIST / "wall" / "index.html").read_text(encoding="utf-8")
        d = json.loads(re.search(r'id="wlD">([^<]*)<', h).group(1))["l"]
        f = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
        self.assertEqual(len(d), len(f["launches"]) + len(f.get("recent") or []))
        for l in d:
            self.assertRegex(l["u"], r"^\d{4}-\d\d-\d\dT")
            self.assertIn(l["r"], ("FL", "CA", "TX", "x"))
        self.assertTrue(all(any(x["id"] == l["id"] for x in f["launches"] + (f.get("recent") or [])) for l in d))

    def test_no_script_fallback_lists_upcoming_with_links(self):
        h = (DIST / "wall" / "index.html").read_text(encoding="utf-8")
        ns = re.search(r"<noscript>(.*?)</noscript>", h, re.S).group(1)
        self.assertIn('href="/launch/', ns)
        self.assertIn("Times are at the pad", ns)

    def test_in_the_sitemap_search_and_go_watch_and_spanish(self):
        self.assertIn("https://astroradar.io/wall/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertIn('"/wall/"', (DIST / "search.json").read_text(encoding="utf-8").replace("\\/", "/"))
        self.assertIn('href="/wall/"', (DIST / "guide" / "index.html").read_text(encoding="utf-8"))
        es = (DIST / "es" / "wall" / "index.html").read_text(encoding="utf-8")
        self.assertIn("Calendario de lanzamientos para imprimir", es)
        self.assertIn("Imprimir este calendario", es)
        self.assertIn("Horas en", es)   # the template word wall.js writes

    def test_script_has_no_storage_or_requests_and_no_hand_written_words(self):
        js = (DIST / "wall.js").read_text(encoding="utf-8")
        for bad in ("localStorage", "sessionStorage", "document.cookie", "fetch(", "XMLHttpRequest"):
            self.assertNotIn(bad, js)
        # every word it writes is from #wlT: the only string literals are class names, attribute values and Intl options
        for lit in re.findall(r"el\('(?:span|p|h2|div|time|a)', '[^']*', '([^']+)'\)", js):
            self.fail("a word written by the script: " + lit)


if __name__ == "__main__":
    unittest.main()
