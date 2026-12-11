"""This day in space (data/thisday.json, src/thisday.js): python3 -m unittest tests.test_thisday
Every entry is a date, one plain sentence in English and Spanish, and a NASA https page that states it, with the day it was checked."""
import json, pathlib, re, unittest, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
E = json.loads((ROOT / "data/thisday.json").read_text(encoding="utf-8"))["entries"]


class Entries(unittest.TestCase):
    def test_shape(self):
        self.assertGreaterEqual(len(E), 50)
        seen = set()
        for e in E:
            self.assertRegex(e["md"], r"^\d\d-\d\d$"); datetime.date(2024, int(e["md"][:2]), int(e["md"][3:]))
            self.assertIsInstance(e["year"], int); self.assertTrue(1900 <= e["year"] <= 2026)
            self.assertNotIn((e["md"], e["year"]), seen); seen.add((e["md"], e["year"]))
            for k in ("text", "es"):
                self.assertTrue(e[k].strip().endswith("."), e[k]); self.assertLessEqual(len(e[k]), 160, e[k])
                self.assertNotIn("-", e[k], "no hyphens in copy: " + e[k])
            self.assertRegex(e["url"], r"^https://([a-z0-9-]+\.)*nasa\.gov/", e["url"])
            self.assertRegex(e["checked"], r"^\d{4}-\d\d-\d\d$"); self.assertTrue(e["title"].strip())

    def test_every_month_has_entries(self):
        for m in range(1, 13):
            self.assertGreaterEqual(sum(1 for e in E if int(e["md"][:2]) == m), 2, m)

    def test_built(self):
        p = ROOT / "dist/thisday.json"
        if not p.exists():
            self.skipTest("needs a build")
        out = json.loads(p.read_text(encoding="utf-8"))
        self.assertEqual(len(out), len(E)); self.assertEqual(set(out[0]), {"md", "year", "text", "es", "url", "title"})
        self.assertTrue((ROOT / "dist/thisday.js").exists())
        for page in ("academy/index.html", "index.html"):
            h = (ROOT / "dist" / page).read_text(encoding="utf-8")
            self.assertIn('id="thisDay" hidden', h, page)
        self.assertIn("thisday.js", (ROOT / "dist/academy/index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
