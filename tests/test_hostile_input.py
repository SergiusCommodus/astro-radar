"""Phase 17 C1: hostile or corrupt input (the security review, docs/SECURITY_REVIEW.md). Each check fails on the code before its fix."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class HostileInput(unittest.TestCase):
    def read(self, p):
        return (ROOT / p).read_text(encoding="utf-8")

    def test_replay_links_are_https_only_on_the_archive_and_week_pages(self):
        for p in ("archive_pages.py", "week_pages.py"):
            self.assertIn('launch_pages").safe(f["vid"])', self.read(p), p)

    def test_a_bad_compare_link_does_not_break_the_page(self):
        js = self.read("src/compare.js")
        self.assertNotRegex(js, r"decodeURIComponent\(m\[1\]\)")
        self.assertIn("safeDecode(m[1])", js)

    def test_a_corrupt_saved_place_or_reminders_do_not_break_the_page(self):
        app = self.read("src/app.js")
        self.assertIn("typeof zc.city==='string'", app)
        self.assertIn("Array.isArray(r)", app)
        self.assertIn("String(z.city||'')", self.read("src/lookup.js"))

    def test_an_imported_site_name_cannot_be_an_object_property(self):
        self.assertIn("hasOwnProperty.call(SITE, l.site)", self.read("src/logcore.js"))

    def test_the_alert_pages_cannot_be_framed(self):
        w = self.read("worker/src/alertstate.js")
        self.assertIn("frame-ancestors 'none'", w)
        self.assertIn("'X-Frame-Options': 'DENY'", w)


if __name__ == "__main__":
    unittest.main()
