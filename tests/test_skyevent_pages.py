"""Phase 18 D1 to D3: the sky events data's own way to watch, one page per eclipse and meteor shower, and the Moon now card.
python -m unittest tests.test_skyevent_pages"""
import json
import pathlib
import re
import sys
import unittest
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import skyevents_page as S  # noqa: E402

NOW = datetime(2026, 12, 16, tzinfo=timezone.utc)


def fake_page(slug, title, desc, body, ctx, **kw):
    return f"<title>{title}</title><meta name=description content='{desc}'>{kw.get('head', '')}{body}"


class SkyEventPages(unittest.TestCase):
    def setUp(self):
        self.d = S.load()

    def test_every_event_has_its_own_way_to_watch(self):
        for v in S.events(self.d):
            self.assertTrue(v["look"], v["title"])
            self.assertNotRegex(v["look"], r"(?<=\w)-(?=\w)", "no hyphens in copy")

    def test_next_line_only_within_three_days(self):
        self.assertEqual(S.NEAR_DAYS, 3)
        ev = [v for v in S.events(self.d) if v["kind"] == "meteor"][0]
        self.assertIn("skyline", S.next_line(self.d, ev["when"].replace(hour=0) - __import__("datetime").timedelta(days=2)))
        self.assertEqual(S.next_line(self.d, ev["when"] - __import__("datetime").timedelta(days=5)), "")

    def test_one_page_per_eclipse_and_shower(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            urls = S.write_all(pathlib.Path(t), {}, fake_page, NOW)
            ups = [v for v in S.upcoming(self.d, NOW) if v["kind"] in ("meteor", "eclipse")]
            self.assertEqual(len(urls), 1 + len(ups))
            self.assertEqual(len(set(urls)), len(urls), "slugs are unique")
            for v in ups:
                h = (pathlib.Path(t) / "sky-events" / v["slug"] / "index.html").read_text(encoding="utf-8")
                self.assertIn('href="' + v["source"].replace("&", "&amp;") + '"', h, "the source is linked")
                self.assertIn("/moon.js", h)
                if v["kind"] == "eclipse" and v.get("solar"):
                    self.assertIn("Keep your eyes safe", h)
                    self.assertIn("science.nasa.gov", h)
                    self.assertNotIn('id="seZip"', h, "no ZIP line for a solar eclipse: NASA gives regions only")
                else:
                    self.assertIn('id="seZip"', h)
            index = (pathlib.Path(t) / "sky-events" / "index.html").read_text(encoding="utf-8")
            for v in ups:
                self.assertIn(f'href="/sky-events/{v["slug"]}/"', index)

    def test_safety_rules_are_nasas_and_in_spanish(self):
        sf = S.safety()
        self.assertGreaterEqual(len(sf["facts"]), 4)
        for f in sf["facts"]:
            self.assertTrue(f["page"].startswith("https://science.nasa.gov/"))
            self.assertIn(f["fact"], sf["es"])
            self.assertNotRegex(f["fact"], r"(?<=\w)-(?=\w)")

    def test_spanish_for_every_page_string(self):
        ex = S.es_table(self.d)["static"]
        for v in S.upcoming(self.d, NOW):
            if v.get("slug"):
                self.assertIn(S.event_title(v), ex)
                self.assertIn(v["look"], ex)

    def test_moon_card_and_strings(self):
        import space_pages
        h = space_pages.moon_card()
        self.assertIn('id="mnPath"', h)
        es = json.loads((ROOT / "data/es/81-moon.json").read_text(encoding="utf-8"))
        for t in re.findall(r">([^<>]{3,})<", h):
            t = t.strip()
            if t and not t.startswith("·") and t != "More":
                self.assertTrue(t in es["exact"] or any(t.startswith(k.strip()) for k in es["exact"]), t)
        src = (ROOT / "src/moon.js").read_text(encoding="utf-8")
        for name in ("New Moon", "Waxing crescent", "First quarter", "Waxing gibbous", "Full Moon", "Waning gibbous", "Last quarter", "Waning crescent"):
            self.assertIn(name, src)
            self.assertIn(name, es["exact"])


if __name__ == "__main__":
    unittest.main()
