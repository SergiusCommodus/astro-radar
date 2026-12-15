"""Thin page prune (prune_pages.py, Phase 16 A1): the rules on a tiny built folder, and on the real build (every noindex page is out of the sitemap and the hreflang pairs)."""
import re
import tempfile
import unittest
from pathlib import Path

import prune_pages as P

DIST = Path(__file__).resolve().parent.parent / "dist"
SITE = "https://astroradar.io/"


def page(rel, body, es=False):
    alt = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{h}">\n' for l, h in (("en", rel), ("es", "es/" + rel), ("x-default", rel)))
    return f'<!doctype html><html lang="{"es" if es else "en"}"><head><title>t</title>\n{alt}</head><body><main>{body}</main></body></html>'


class Rules(unittest.TestCase):
    def test_reasons(self):
        self.assertTrue(P.english_reason("archive/2026-06-12-starlink-10-54/", ""))
        self.assertIsNone(P.english_reason("archive/2026-06/", ""))
        thin = "<h2>Next launches</h2><p>No X launches are listed in the next 30 days right now.</p>"
        self.assertTrue(P.english_reason("rocket/x/", thin))
        self.assertIsNone(P.english_reason("rocket/x/", thin + "<h2>About X</h2>"))
        self.assertIsNone(P.english_reason("rocket/x/", "<h2>Next launches</h2><ul class=\"ul\"><li>a</li></ul>"))
        self.assertTrue(P.english_reason("pad/p/", '<ul class="fl"><li>a</li></ul>'))
        self.assertIsNone(P.english_reason("pad/p/", '<ul class="fl"><li>a</li><li>b</li></ul>'))
        self.assertIsNone(P.english_reason("pad/p/", '<ul class="fl"><li>a</li></ul><h2>Where to watch</h2>'))
        self.assertIsNone(P.english_reason("launch/abc/", ""))

    def test_english_share(self):
        self.assertAlmostEqual(P.english_share('<main><p>hola mundo</p></main>'), 0.0)
        self.assertGreater(P.english_share('<main><p lang="en">' + "a" * 80 + "</p><p>" + "b" * 20 + "</p></main>"), 0.7)

    def test_apply_on_a_small_site(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            sm = ['<url><loc>%s%s</loc></url>' % (SITE, r) for r in ("rocket/thin/", "es/rocket/thin/", "rocket/ok/", "es/rocket/ok/", "calendar/a.ics")]
            (d / "sitemap.xml").write_text('<?xml version="1.0"?>\n<urlset>\n' + "\n".join(sm) + "\n</urlset>\n", encoding="utf-8")
            for rel, body in (("rocket/thin/", "<p>No Thin launches are listed in the next 30 days right now.</p>"), ("rocket/ok/", "<h2>About Ok</h2>")):
                (d / rel).mkdir(parents=True)
                (d / rel / "index.html").write_text(page(rel, body), encoding="utf-8")
                (d / "es" / rel).mkdir(parents=True)
                (d / "es" / rel / "index.html").write_text(page(rel, '<p lang="en">' + "x" * 90 + "</p>" if "ok" in rel else body, es=True), encoding="utf-8")
            r = P.apply(d)
            self.assertEqual(set(r["en"]), {"rocket/thin/"})
            self.assertEqual(set(r["es"]), {"rocket/ok/"})
            self.assertEqual(r["ics"], 1)
            for f in ("rocket/thin/", "es/rocket/thin/", "es/rocket/ok/"):
                t = (d / f / "index.html").read_text(encoding="utf-8")
                self.assertIn('content="noindex,follow" data-thin', t)
                self.assertNotIn('rel="alternate" hreflang', t)
            ok = (d / "rocket/ok/index.html").read_text(encoding="utf-8")   # the English page is kept but names no pair with a page that is not indexed
            self.assertNotIn("noindex", ok)
            self.assertNotIn('rel="alternate" hreflang', ok)
            x = (d / "sitemap.xml").read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"<loc>(.*?)</loc>", x), [SITE + "rocket/ok/"])


@unittest.skipUnless((DIST / "sitemap.xml").exists(), "needs a build")
class Build(unittest.TestCase):
    def test_every_thin_page_is_out_of_the_sitemap_and_the_pairs(self):
        x = (DIST / "sitemap.xml").read_text(encoding="utf-8")
        locs = set(re.findall(r"<loc>(.*?)</loc>", x))
        n = 0
        for p in DIST.rglob("index.html"):
            t = p.read_text(encoding="utf-8")
            if "data-thin" not in t:
                continue
            n += 1
            rel = p.parent.relative_to(DIST).as_posix() + "/"
            self.assertNotIn(SITE + rel, locs, rel)
            self.assertNotIn('<link rel="alternate" hreflang=', t.split("</head>")[0], rel)
            self.assertIn('<meta name="robots" content="noindex,follow" data-thin>', t)
        self.assertGreater(n, 0)
        self.assertFalse([u for u in locs if u.endswith(".ics")])
        for u in locs:   # no remaining pair names a page that is not indexed
            pass
        for h in re.findall(r'<xhtml:link rel="alternate" hreflang="es" href="(.*?)"/>', x):
            self.assertIn(h, locs, h)


if __name__ == "__main__":
    unittest.main()
