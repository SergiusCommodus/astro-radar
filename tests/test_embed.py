"""Embeddable countdown (Phase 17 D1): the framed page has the strictest policy it can (no connection, no form, no inline script, only its own files), carries no
tracker, cookie or storage call, is noindex and out of the Spanish twins; the help page is in the sitemap and search with a Spanish twin. Needs a build."""
import re
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"


@unittest.skipUnless((DIST / "embed" / "index.html").exists(), "needs a build")
class Embed(unittest.TestCase):
    def test_policy_and_privacy(self):
        h = (DIST / "embed" / "index.html").read_text(encoding="utf-8")
        csp = re.search(r'Content-Security-Policy" content="([^"]+)"', h).group(1)
        for d in ("default-src 'none'", "script-src 'self'", "connect-src 'none'", "form-action 'none'", "object-src 'none'"):
            self.assertIn(d, csp)
        self.assertNotIn("unsafe-inline", csp)
        self.assertIn('content="noindex"', h)
        self.assertNotRegex(re.sub(r'<script type="application/json".*?</script>', "", h, flags=re.S), r"<script(?![^>]*\bsrc=)")
        js = (DIST / "embed.js").read_text(encoding="utf-8")
        for bad in ("localStorage", "sessionStorage", "document.cookie", "fetch(", "XMLHttpRequest", "sendBeacon", "navigator.geolocation"):
            self.assertNotIn(bad, js, bad)
        self.assertFalse((DIST / "es" / "embed" / "index.html").exists(), "the widget picks its language by ?lang=es")

    def test_help_page_is_findable_and_spanish(self):
        self.assertIn("https://astroradar.io/embed/help/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertIn("embed/help/", (DIST / "search.json").read_text(encoding="utf-8"))
        es = (DIST / "es" / "embed" / "help" / "index.html").read_text(encoding="utf-8")
        self.assertIn("Incrusta una cuenta regresiva", es)
        self.assertNotIn("http://", (DIST / "embed" / "help" / "index.html").read_text(encoding="utf-8").replace("http://www.w3.org", ""))

    def test_provider_names_not_keys(self):
        h = (DIST / "embed" / "help" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<option value="spacex">SpaceX</option>', h)


if __name__ == "__main__":
    unittest.main()
