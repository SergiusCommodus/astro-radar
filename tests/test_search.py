"""Site search (search_site.py): the index holds the site's real pages, both languages, under the size limit, and every page carries the button and script."""
import gzip
import json
import re
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"


class Search(unittest.TestCase):
    def idx(self, es=False):
        return json.loads((DIST / ("es/search.json" if es else "search.json")).read_text(encoding="utf-8"))

    def test_index_shape_and_size(self):
        for es in (False, True):
            d = self.idx(es)
            self.assertEqual(len(d["g"]), 5)
            self.assertGreater(len(d["e"]), 50)
            for t, path, g, k in d["e"]:
                self.assertTrue(t and path.startswith("/") and 0 <= g < 5 and k)
                self.assertTrue((DIST / path.split("#")[0].lstrip("/") / "index.html").exists() or (DIST / path.split("#")[0].lstrip("/")).exists(), path)
                self.assertEqual(path.startswith("/es/"), es, path)
            raw = (DIST / ("es/search.json" if es else "search.json")).read_bytes()
            self.assertLess(len(gzip.compress(raw)), 60 * 1024)

    def test_groups_hold_the_right_pages(self):
        d = self.idx()
        by = {}
        for t, p, g, k in d["e"]:
            by.setdefault(g, []).append(p)
        self.assertTrue(any(p.startswith("/launch/") for p in by[0]))
        self.assertTrue(any(p.startswith("/pad/") for p in by[1]) or any(p.startswith("/guide/") for p in by[1]))
        self.assertTrue(any(p.startswith("/provider/") for p in by[2]))
        self.assertTrue(any(p.startswith("/academy/") for p in by[3]))
        self.assertFalse(any("/search/" in p or "/signin" in p for p in sum(by.values(), [])))

    def test_spanish_titles(self):
        d = self.idx(True)
        self.assertIn("Lanzamientos", d["g"])
        self.assertTrue(any(k == "Lección" for _, _, _, k in d["e"]))

    def test_every_page_has_search(self):
        n = 0
        for p in list(DIST.rglob("index.html"))[:400]:
            t = p.read_text(encoding="utf-8")
            if 'http-equiv="refresh"' in t or p.parent.name == "embed":   # a moved page; the framed countdown (a bare widget on purpose)
                continue
            n += 1
            self.assertTrue('href="/search/"' in t or 'href="/es/search/"' in t, p)
            self.assertIn('src="/search.js"', t, p)
            self.assertEqual(t.count('src="/search.js"'), 1, p)
        self.assertGreater(n, 100)

    def test_search_page_is_not_indexed(self):
        t = (DIST / "search/index.html").read_text(encoding="utf-8")
        self.assertIn("noindex", t)
        self.assertNotIn("/search/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
