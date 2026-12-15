"""Going to a launch (/going/, Phase 16 B4): a printable checklist from the guide's own sourced lines, the sound explainer, in Go watch, search, the sitemap and Spanish."""
import re
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"


@unittest.skipUnless((DIST / "going/index.html").exists(), "needs a build")
class Going(unittest.TestCase):
    def test_page(self):
        h = (DIST / "going/index.html").read_text(encoding="utf-8")
        self.assertIn("<h1>Going to a launch</h1>", h)
        for w in ("When to arrive", "What to bring", "Children and pets", "Leaving after", "Why does the sound come late?"):
            self.assertIn(w, h)
        self.assertIn("343 metres a second", h)
        self.assertIn("We have not read a source", h, "kids and pets is a stated gap, not an invented rule")
        self.assertGreaterEqual(h.count('class="chk"'), 4)
        self.assertNotRegex(re.sub(r"<style>.*?</style>", "", h, flags=re.S), r"<script(?![^>]*src=)[^>]*>")
        self.assertIn('href="/going/"', (DIST / "guide/index.html").read_text(encoding="utf-8"))
        self.assertIn("/going/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertIn("Ir a un lanzamiento", (DIST / "es/going/index.html").read_text(encoding="utf-8"))
        self.assertTrue((DIST / "going.js").exists())

    def test_in_search(self):
        import json
        idx = json.loads((DIST / "search.json").read_text(encoding="utf-8")) if (DIST / "search.json").exists() else None
        if idx is None:
            self.skipTest("no search index file")
        self.assertIn("/going/", json.dumps(idx))


if __name__ == "__main__":
    unittest.main()
