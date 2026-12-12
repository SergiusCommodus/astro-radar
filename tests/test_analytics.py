"""Page counts (analytics.py, Phase 8 M1): off unless switched on, a token Cloudflare's own shape, the beacon and its policy hosts only when on,
nothing on the artifact, and the Privacy page's wording follows the switch."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import analytics  # noqa: E402

TOKEN = "0123456789abcdef0123456789abcdef"
PAGE = ('<!doctype html><html><head><meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; '
        'script-src \'self\' \'sha256-abc=\'; connect-src \'self\' https://api.weather.gov; object-src \'none\'"></head><body></body></html>')


class Switch(unittest.TestCase):
    def test_off_by_default(self):
        self.assertIsNone(analytics.load({}, {}))
        self.assertIsNone(analytics.load({"analytics": {"on": False, "token": TOKEN}}, {}))
        cfg = json.loads((ROOT / "data/config.json").read_text(encoding="utf-8"))
        self.assertIs(cfg["analytics"]["on"], False, "the committed config keeps page counts off until George turns them on")

    def test_on_needs_a_real_token(self):
        self.assertEqual(analytics.load({"analytics": {"on": True, "token": TOKEN}}, {}), {"token": TOKEN})
        self.assertEqual(analytics.load({}, {"ANALYTICS": "on", "ANALYTICS_TOKEN": TOKEN}), {"token": TOKEN})
        for bad in ("", "abc", TOKEN.upper(), TOKEN + "0", "<script>" + TOKEN[:24]):
            with self.assertRaises(analytics.AnalyticsConfigError):
                analytics.load({"analytics": {"on": True, "token": bad}}, {})


class Inject(unittest.TestCase):
    def test_beacon_and_policy(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "es").mkdir()
            for n in ("index.html", "es/index.html", "artifact.html"):
                (Path(d) / n).write_text(PAGE, encoding="utf-8")
            self.assertEqual(analytics.inject(d, TOKEN), 2)
            a = (Path(d) / "index.html").read_text(encoding="utf-8")
            self.assertIn('src="https://static.cloudflareinsights.com/beacon.min.js"', a)
            self.assertIn(TOKEN, a)
            self.assertIn("script-src https://static.cloudflareinsights.com 'self'", a)
            self.assertIn("connect-src https://cloudflareinsights.com 'self' https://api.weather.gov", a)
            self.assertNotIn("cloudflareinsights", (Path(d) / "artifact.html").read_text(encoding="utf-8"))
            self.assertEqual(analytics.inject(d, TOKEN), 0, "running it twice changes nothing")

    def test_a_page_with_no_connect_src_gets_one(self):
        h = analytics.allow('<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; script-src \'self\'">')
        self.assertIn("connect-src 'self' https://cloudflareinsights.com", h)


@unittest.skipUnless((DIST / "privacy/index.html").exists(), "needs a build")
class Built(unittest.TestCase):
    def test_privacy_follows_the_switch(self):
        p = (DIST / "privacy/index.html").read_text(encoding="utf-8")
        on = "beacon.min.js" in p
        self.assertEqual('id="counts"' in p, on)
        self.assertEqual("no analytics or tracking scripts" in p, not on)
        for f in DIST.rglob("*.html"):
            if f.name != "artifact.html" and "</head>" in f.read_text(encoding="utf-8"):
                self.assertEqual("static.cloudflareinsights.com" in f.read_text(encoding="utf-8"), on, f)
                break


if __name__ == "__main__":
    unittest.main()
