"""The error log on the page side (errorlog.py, src/errors.js, Phase 8 M2): off unless switched on, the script and the policy only when on,
nothing on the artifact, and the Privacy page follows the switch."""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import errorlog  # noqa: E402

PAGE = ('<!doctype html><html><head><meta charset="utf-8">\n<meta http-equiv="Content-Security-Policy" content="default-src \'self\'; '
        'script-src \'self\'; connect-src \'self\' https://api.weather.gov; object-src \'none\'"></head><body></body></html>')


class Switch(unittest.TestCase):
    def test_off_by_default(self):
        self.assertIsNone(errorlog.load({}, "", {}))
        self.assertIsNone(errorlog.load({"errors": {"on": False, "url": "https://w.example"}}, "", {}))
        self.assertIs(json.loads((ROOT / "data/config.json").read_text(encoding="utf-8"))["errors"]["on"], False)

    def test_on_needs_an_https_origin(self):
        self.assertEqual(errorlog.load({"errors": {"on": True, "url": "https://w.example.workers.dev/"}}, "", {})["origin"], "https://w.example.workers.dev")
        self.assertEqual(errorlog.load({"errors": {"on": True}}, "https://feed.example", {})["origin"], "https://feed.example", "an empty url uses the feed Worker")
        self.assertEqual(errorlog.load({}, "", {"ERRORS": "on", "ERRORS_URL": "http://127.0.0.1:8305"})["origin"], "http://127.0.0.1:8305")
        for bad in ("", "http://evil.example", "https://a.example/path", "javascript:alert(1)"):
            with self.assertRaises(errorlog.ErrorsConfigError):
                errorlog.load({"errors": {"on": True, "url": bad}}, "", {})


class Page(unittest.TestCase):
    def test_script_sends_only_what_the_privacy_page_says(self):
        js = errorlog.script(ROOT, "https://w.example")
        code = re.sub(r"/\*.*?\*/", "", js, flags=re.S)  # the comment may name what is hidden
        self.assertIn('"https://w.example"', js)
        self.assertNotIn("__ERRORS_URL__", js)
        self.assertIn('credentials: "omit"', js)
        for banned in ("localStorage", "sessionStorage", "document.cookie", "navigator.geolocation", "zip", "ZIP"):
            self.assertNotIn(banned, code)
        self.assertEqual(sorted(set(re.findall(r"\b(?:msg|src|line|col|page):", js))), ["col:", "line:", "msg:", "page:", "src:"])

    def test_inject(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "es").mkdir()
            for n in ("index.html", "es/index.html", "artifact.html"):
                (Path(d) / n).write_text(PAGE, encoding="utf-8")
            self.assertEqual(errorlog.inject(d, "https://w.example"), 2)
            h = (Path(d) / "es/index.html").read_text(encoding="utf-8")
            self.assertIn('<script defer src="/errors.js"></script>', h)
            self.assertIn("connect-src https://w.example 'self' https://api.weather.gov", h)
            self.assertNotIn("errors.js", (Path(d) / "artifact.html").read_text(encoding="utf-8"))
            self.assertEqual(errorlog.inject(d, "https://w.example"), 0)


@unittest.skipUnless((DIST / "privacy/index.html").exists(), "needs a build")
class Built(unittest.TestCase):
    def test_privacy_and_pages_follow_the_switch(self):
        p = (DIST / "privacy/index.html").read_text(encoding="utf-8")
        on = 'src="/errors.js"' in (DIST / "index.html").read_text(encoding="utf-8")
        self.assertTrue(not on or (DIST / "errors.js").exists())
        self.assertEqual('id="errors"' in p, on)
        self.assertEqual('src="/errors.js"' in p, on)
        self.assertEqual('src="/errors.js"' in (DIST / "index.html").read_text(encoding="utf-8"), on)


if __name__ == "__main__":
    unittest.main()
