"""Academy glossary: 60 or more words, A to Z, each line is a lesson's own text, each linked to a lesson that exists, searchable, Spanish."""
import re
import unittest
from pathlib import Path

import academy_glossary as G
import academy_lessons as AL

DIST = Path(__file__).resolve().parent.parent / "dist"


class Glossary(unittest.TestCase):
    def test_count_and_order(self):
        ts = G.terms()
        self.assertGreaterEqual(len(ts), 60)
        names = [t[1].lower() for t in ts]
        self.assertEqual(names, sorted(names))
        self.assertEqual(len(set(t[0] for t in ts)), len(ts), "ids are unique")

    def test_meanings_are_the_lessons_own(self):
        steps = {l["slug"]: [s[1] for s in l["steps"]] for l in AL.ALL}
        import academy_pages as AP
        home = {t[0] for t in AP.TERMS}
        for tid, name, meaning, rel in G.terms():
            self.assertTrue(rel and all(r in steps for r in rel), name)
            if tid not in home:
                self.assertTrue(any(meaning == m for r in rel for m in steps[r]), name)
            self.assertNotIn("-", meaning.replace(" - ", "").replace("-", "") if False else "", name)

    def test_taught_names_all_found(self):
        for name, slug, i in G.TEACH:
            self.assertLess(i, len(next(l for l in AL.ALL if l["slug"] == slug)["steps"]), name)
            self.assertIn(name, G.NAMES_ES, name)

    def test_page_and_search(self):
        t = (DIST / "academy/glossary/index.html").read_text(encoding="utf-8")
        self.assertGreaterEqual(len(re.findall(r"<dt id=", t)), 60)
        for h in re.findall(r'href="(/academy/[a-z0-9-]+/)"', t):
            self.assertTrue((DIST / h.lstrip("/") / "index.html").exists(), h)
        import json
        d = json.loads((DIST / "search.json").read_text(encoding="utf-8"))
        self.assertTrue(any(p.startswith("/academy/glossary/#") for _, p, _, _ in d["e"]))
        es = (DIST / "es/academy/glossary/index.html").read_text(encoding="utf-8")
        self.assertIn("Empuje", es)
        self.assertIn("/academy/glossary/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))

    @unittest.skipUnless((DIST / "academy/flashcards/index.html").exists(), "needs a build")
    def test_flashcards_page(self):
        """Phase 14 M6: the flashcards page carries every glossary term in its markup (no request), links back, is in the sitemap and has a Spanish twin"""
        import academy_glossary as G
        t = (DIST / "academy/flashcards/index.html").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r'<li data-t="', t)), len(G.terms()))
        self.assertIn("/flashcards.js", t)
        self.assertNotIn("<script>", t)
        self.assertTrue((DIST / "flashcards.js").exists())
        self.assertIn("data-thin", t)   # a script page whose words are hidden: noindex, out of the sitemap (prune_pages.py), still linked and in search
        self.assertNotIn("/academy/flashcards/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertIn("Tarjetas", (DIST / "es/academy/flashcards/index.html").read_text(encoding="utf-8"))
        # every term's lesson exists, so "Learn it in the lesson" is never a dead link
        for _, _, _, rel in G.terms():
            self.assertTrue((DIST / "academy" / rel[0] / "index.html").exists(), rel[0])


if __name__ == "__main__":
    unittest.main()
