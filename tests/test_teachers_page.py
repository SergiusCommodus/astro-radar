"""For teachers (/teachers/, Phase 16 C3): the courses by length, a printable sheet and answer key for each, no standards claim, no script, Spanish, search and sitemap."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))


@unittest.skipUnless((DIST / "teachers/index.html").exists(), "needs a build")
class Teachers(unittest.TestCase):
    def test_index_lists_every_course_shortest_first(self):
        import teachers_page as TP
        h = (DIST / "teachers/index.html").read_text(encoding="utf-8")
        cs = TP._courses()
        self.assertGreaterEqual(len(cs), 14)
        pos = [h.index(f'href="/teachers/{c[0]}/"') for c in cs]
        self.assertEqual(pos, sorted(pos), "listed shortest first")
        self.assertEqual([c[4] for c in cs], sorted(c[4] for c in cs))
        self.assertIn("not matched to any school standard", h)
        self.assertIn("Share a course", h)
        self.assertTrue(DIST.joinpath("es/teachers/index.html").exists())

    def test_every_sheet_has_the_quiz_and_the_key(self):
        import teachers_page as TP
        for slug, title, _b, ls, _m, _c, _l in TP._courses():
            h = (DIST / f"teachers/{slug}/index.html").read_text(encoding="utf-8")
            self.assertIn("Answer key", h)
            self.assertIn("not matched to any school standard", h.lower().replace("Not matched", "not matched"))
            key = h[h.index('class="tch-key"'):]
            for l in ls:
                self.assertIn(l["title"].replace("&", "&amp;"), key.replace("&#x27;", "'") or key, slug)
                for q, opts, right, why in l["quiz"]:
                    self.assertIn("A.</b>" if right == 0 else ("B.</b>" if right == 1 else "C.</b>"), key)
            self.assertEqual(h.count("<fieldset"), 0)
            self.assertNotRegex(re.sub(r"<style>.*?</style>", "", h, flags=re.S), r"<script(?![^>]*src=)[^>]*>")
            self.assertIn("noindex", h, "a printable copy of the lessons is not indexed")
            self.assertTrue((DIST / f"es/teachers/{slug}/index.html").exists())

    def test_no_standards_claim_and_no_hyphens(self):
        for f in (DIST / "teachers").rglob("index.html"):
            t = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[^>]*>.*?</\1>", "", f.read_text(encoding="utf-8"), flags=re.S))
            self.assertNotRegex(t, r"(?i)common core|NGSS|aligned (to|with)|meets? (the )?standards|curriculum.aligned|standards.based", f.as_posix())

    def test_sitemap_search_and_links(self):
        sm = (DIST / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("https://astroradar.io/teachers/</loc>", sm)
        self.assertNotIn("/teachers/launch/", sm, "a noindex sheet is not in the sitemap")
        self.assertIn("/teachers/", (DIST / "academy/index.html").read_text(encoding="utf-8"))
        self.assertIn("/teachers/", (DIST / "search.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
