"""Launch sites map (map_page.py): every pad with a launch in the feed is on the map at its own coordinates, nothing invented, no inline style."""
import json
import re
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"


class MapPage(unittest.TestCase):
    def setUp(self):
        self.t = (DIST / "map/index.html").read_text(encoding="utf-8")
        self.feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))

    def test_every_pad_with_a_position_is_listed(self):
        pads = {}
        for f in self.feed["launches"]:
            p = f.get("pad") or {}
            if p.get("n") and isinstance(p.get("lat"), (int, float)) and isinstance(p.get("lon"), (int, float)):
                pads.setdefault((p["n"], p.get("full")), []).append(f)
        items = re.findall(r'<li class="mp-item" id="mp-[^"]+">', self.t)
        self.assertEqual(len(items), len(pads))
        self.assertGreater(len(items), 5)

    def test_markers_inside_the_frame_and_counted(self):
        for x, y in re.findall(r'<circle class="mp-dot" cx="([\d.]+)" cy="([\d.]+)"', self.t):
            self.assertTrue(0 <= float(x) <= 960 and 0 <= float(y) <= 360, (x, y))
        total = sum(int(n) for n in re.findall(r"(\d+) launch(?:es)? in the feed</span>", self.t))
        self.assertEqual(total, len([f for f in self.feed["launches"] if (f.get("pad") or {}).get("lat") is not None and (f.get("pad") or {}).get("n")]))

    def test_no_inline_style_and_no_outside_host(self):
        self.assertNotIn(' style="', self.t)
        self.assertNotRegex(self.t, r'(src|href)="https?://(?!astroradar\.io|thespacedevs)[^"]*(tile|map)')
        self.assertIn('href="/live/world-960.webp"', self.t)

    def test_links_and_places(self):
        for h in re.findall(r'href="(/(?:launch|pad)/[^"]+/)"', self.t):
            self.assertTrue((DIST / h.lstrip("/") / "index.html").exists(), h)
        self.assertIn('/map/', (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertTrue((DIST / "map.js").exists())

    def test_spanish_twin(self):
        es = (DIST / "es/map/index.html").read_text(encoding="utf-8")
        self.assertIn("Mapa de sitios de lanzamiento", es)
        self.assertIn("lanzamiento", es)


if __name__ == "__main__":
    unittest.main()
