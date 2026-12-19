"""George's review (Phase 19 A1, A2, review_page.py): the private /review/ page and docs/REVIEW.md list the same items from data/review.json;
the page is noindex, out of the sitemap, the search index and the Spanish set, linked from no other page, has no script in its own content (src/review.js from the head), and every item has Keep, Change, Redo and a note
(tests/review.cjs taps them in a browser)."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import review_page  # noqa: E402


class Data(unittest.TestCase):
    def test_review_md_is_made_from_the_data(self):
        self.assertEqual((ROOT / "docs/REVIEW.md").read_text(encoding="utf-8"), review_page.md(),
                         "docs/REVIEW.md is out of date: run python review_page.py --md")

    def test_items(self):
        its = review_page.items()
        self.assertLessEqual(len(its), 40, "the queue allows at most 40 items: group small ones")
        self.assertEqual({g for g, _ in its}, {"Launches", "Go watch", "Academy", "Space now", "Tools", "Alerts and access", "Effects behind the switch"})
        for _, it in its:
            for k in ("u", "u2"):
                if it.get(k):
                    self.assertTrue(it[k].startswith("/") or it[k] in review_page.MD_LINK, it)
            self.assertNotRegex(it["t"] + it["w"], r"[A-Za-z]-[A-Za-z]", "no hyphens in copy")


@unittest.skipUnless((DIST / "review/index.html").exists(), "needs a build")
class Built(unittest.TestCase):
    def setUp(self):
        self.t = (DIST / "review/index.html").read_text(encoding="utf-8")

    def test_private(self):
        self.assertIn('<meta name="robots" content="noindex,nofollow">', self.t)
        self.assertNotIn("<script", self.t.split('<main')[1].split("</main>")[0], "no script in the page's own content")
        self.assertNotIn("/review/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertFalse((DIST / "es/review").exists(), "no Spanish twin")
        self.assertNotIn('"/review/"', (DIST / "search.json").read_text(encoding="utf-8"))

    def test_tap_to_review(self):
        n = len(review_page.items())
        self.assertEqual(self.t.count('class="rv-i"'), n)
        for a in ("keep", "change", "redo"):
            self.assertEqual(self.t.count(f'data-a="{a}"'), n, a)
        self.assertEqual(self.t.count('<input type="text" maxlength="200"'), n)
        self.assertIn('id="rvCopy"', self.t)
        self.assertIn('<script src="/review.js" defer></script>', self.t)
        self.assertTrue((DIST / "review.js").exists() and (DIST / "review.css").exists())
        js = (DIST / "review.js").read_text(encoding="utf-8")
        for no in ("localStorage", "sessionStorage", "indexedDB", "fetch(", "XMLHttpRequest", "sendBeacon", "cookie"):
            self.assertNotIn(no, js, "nothing stored or sent")
        fx = [it for g, it in review_page.items() if g == "Effects behind the switch"]
        self.assertEqual([it["t"].split()[0] for it in fx], [f"F{i}" for i in range(6, 14)])
        self.assertTrue(all("?fx=1" in it["u"] for it in fx))

    def test_linked_from_nowhere(self):
        for h in DIST.rglob("*.html"):
            if h.parent.name == "review" and h.parent.parent == DIST:
                continue
            self.assertNotRegex(h.read_text(encoding="utf-8"), r'href="(https://astroradar\.io)?/review/', h)

    def test_every_item_and_its_pages(self):
        links = review_page.resolve(DIST)
        for _, it in review_page.items():
            self.assertIn(f'href="{links.get(it["u"], it["u"])}"', self.t)
            for k in ("u", "u2"):
                u = links.get(it.get(k), it.get(k))
                if not u or u.startswith("/launch/") or u.startswith("/#"):
                    continue   # a launch moves on after liftoff; the list is a tab of the main page
                p = u.split("#")[0].split("?")[0].strip("/")
                self.assertTrue((DIST / p / "index.html").exists() if p else (DIST / "index.html").exists(), u)

    def test_the_launch_is_still_to_come(self):
        """@launch is the soonest launch of the feed with a page, never a flown one (every launch page has the I saw it block); @year is a
        year page the build wrote"""
        import json
        from datetime import datetime, timezone
        links = review_page.resolve(DIST)
        if links["@launch"].startswith("/launch/"):
            lid = links["@launch"].split("/")[2]
            feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
            self.assertIn(lid, [L.get("id") for L in feed.get("launches") or []], "a launch of the feed, not of recent")
            self.assertIn("<h2>Plan your trip", (DIST / "launch" / lid / "index.html").read_text(encoding="utf-8"))
        self.assertTrue(links["@year"] == "/stats/" or (DIST / links["@year"].strip("/") / "index.html").exists(), links["@year"])


if __name__ == "__main__":
    unittest.main()
