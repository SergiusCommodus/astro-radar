"""Tell us what broke (Phase 19 C3): every footer links /broke/ (short, for the launch pages' budget), the page is noindex and out of the
sitemap, its button opens a new GitHub issue on our own repository with the four line template, and the Spanish twin is in Spanish.
Needs a build."""
import sys
import unittest
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))


@unittest.skipUnless((DIST / "broke" / "index.html").exists(), "needs a build")
class Broke(unittest.TestCase):
    def test_every_footer_links_it(self):
        pages = [DIST / "index.html", DIST / "about" / "index.html", DIST / "es" / "index.html"] + sorted((DIST / "launch").glob("*/index.html"))[:3]
        for p in pages:
            t = p.read_text(encoding="utf-8")
            self.assertRegex(t[t.rindex("<footer"):], r'href="(/es)?/broke/"', p)

    def test_the_page(self):
        import launch_pages
        t = (DIST / "broke" / "index.html").read_text(encoding="utf-8")
        self.assertIn('name="robots" content="noindex"', t)
        self.assertNotIn("/broke/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        url = launch_pages.BROKE_URL
        self.assertTrue(url.startswith("https://github.com/SergiusCommodus/astro-radar/issues/new?"), url)
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        for line in ("Page (its address):", "What you did:", "What happened, and what you expected:", "Phone or computer, and which browser:"):
            self.assertIn(line, q["body"][0])
        self.assertIn('rel="noopener noreferrer"', t)
        self.assertNotIn("<form", t)

    def test_spanish(self):
        t = (DIST / "es" / "broke" / "index.html").read_text(encoding="utf-8")
        for w in ("Cuéntanos qué falló", "Lo que ayuda", "Abrir un reporte en GitHub"):
            self.assertIn(w, t)


if __name__ == "__main__":
    unittest.main()
