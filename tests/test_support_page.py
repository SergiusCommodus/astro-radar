"""Support Radar (support_page.py, Phase 8 M6): hidden until a payment link is set, only on known payment hosts, honest wording, no script."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import support_page as sp  # noqa: E402


class Config(unittest.TestCase):
    def test_hidden_by_default(self):
        self.assertIsNone(sp.load({}, {}))
        self.assertIsNone(sp.load({"support": {"url": ""}}, {}))
        self.assertEqual(json.loads((ROOT / "data/config.json").read_text(encoding="utf-8"))["support"]["url"], "")

    def test_only_https_on_payment_hosts(self):
        for ok in ("https://buy.stripe.com/abc", "https://donate.stripe.com/x", "https://ko-fi.com/name", "https://buymeacoffee.com/name",
                   "https://github.com/sponsors/name"):
            self.assertEqual(sp.load({"support": {"url": ok}}, {}), {"url": ok})
        self.assertEqual(sp.load({}, {"SUPPORT_URL": "https://ko-fi.com/x"}), {"url": "https://ko-fi.com/x"})
        for bad in ("http://ko-fi.com/x", "https://evil.example/x", "https://ko-fi.com.evil.example/x", "https://github.com/someone/repo",
                    'https://ko-fi.com/x"onclick="y', "javascript:alert(1)", "https://ko-fi.com/a b"):
            with self.assertRaises(sp.SupportConfigError, msg=bad):
                sp.load({"support": {"url": bad}}, {})


@unittest.skipUnless((DIST / "privacy/index.html").exists(), "needs a build")
class Built(unittest.TestCase):
    def test_page_follows_the_switch(self):
        on = (DIST / "support/index.html").exists()
        idx = (DIST / "index.html").read_text(encoding="utf-8")
        self.assertEqual('href="support/"' in idx or 'href="/support/"' in idx, on)
        self.assertEqual("/support/" in (DIST / "sitemap.xml").read_text(encoding="utf-8"), on)
        self.assertEqual((DIST / "es/support/index.html").exists(), on)
        if on:
            h = (DIST / "support/index.html").read_text(encoding="utf-8")
            self.assertEqual(h.count('class="btn pri"'), 1)
            self.assertIn('rel="noopener noreferrer"', h)
            self.assertNotRegex(re.sub(r"<style>.*?</style>", "", h, flags=re.S), r"<script(?![^>]*src=)[^>]*>")
            self.assertIn("no ads and no sponsors", h)


if __name__ == "__main__":
    unittest.main()
