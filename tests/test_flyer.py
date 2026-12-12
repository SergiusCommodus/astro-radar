"""The Space Coast flyer (scripts/make_flyer.py): one US letter page, small, with the QR code's address and the independence line, linked from the
Space Coast page. The PDF is committed; making it needs Chrome, so the tests read it and the page builder only."""
import re
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
PDF = ROOT / "assets/flyer/astro-radar-space-coast.pdf"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))
import make_flyer  # noqa: E402

FEED = {"launches": [
    {"id": "a", "mis": "Starlink Group 10-1", "veh": "Falcon 9", "utc": "2026-12-20T09:00:00Z", "tz": "America/New_York", "pad": {"st": "FL", "n": "SLC 40"}},
    {"id": "b", "mis": "Bandwagon 5", "veh": "Falcon 9", "utc": "2026-12-21T09:00:00Z", "tz": "America/Los_Angeles", "pad": {"st": "CA", "n": "SLC 4E"}},
    {"id": "c", "mis": "Old", "veh": "Atlas V", "utc": "2026-12-01T09:00:00Z", "tz": "America/New_York", "pad": {"st": "FL", "n": "SLC 41"}},
    {"id": "d", "mis": "Globalstar", "veh": "Falcon 9", "utc": "2026-12-22T09:00:00Z", "tz": "America/New_York", "pad": {"st": "FL", "n": "SLC 40"}, "st": "tbd"},
]}
NOW = datetime(2026, 12, 12, tzinfo=timezone.utc)


try:
    import qrcode  # noqa: F401
    HAVE_QR = True
except ImportError:
    HAVE_QR = False


class Flyer(unittest.TestCase):
    def test_pdf_is_one_small_letter_page(self):
        b = PDF.read_bytes()
        self.assertTrue(b.startswith(b"%PDF"))
        self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", b)), 1)
        self.assertLess(len(b), 150_000)
        self.assertRegex(b.decode("latin-1"), r"/MediaBox\s*\[\s*0\s+0\s+612\s+792\s*\]")

    def test_only_future_florida_launches_with_the_pads_own_time(self):
        rows = make_flyer.next_florida(FEED, NOW)
        self.assertEqual([r[0] for r in rows], ["Starlink 10-1", "Globalstar"])
        self.assertIn("EST", rows[0][2])
        self.assertNotIn("UTC", rows[0][2])
        self.assertTrue(rows[1][3], "a time to be confirmed says so")

    @unittest.skipUnless(HAVE_QR, "needs qrcode (only to make the flyer)")
    def test_page_has_the_address_and_the_honest_lines(self):
        h = make_flyer.page(FEED, NOW)
        self.assertIn("astroradar.io", h)
        self.assertIn("not affiliated", h)
        self.assertIn("never a promise", h)
        self.assertIn("As of December 12, 2026", h)
        self.assertNotRegex(re.sub(r"<style>.*?</style>|<svg.*?</svg>", "", h, flags=re.S).replace("<!doctype html>", ""), r"\w - \w")

    @unittest.skipUnless(HAVE_QR, "needs qrcode (only to make the flyer)")
    def test_qr_is_the_ksc_address(self):
        self.assertEqual(make_flyer.URL, "https://astroradar.io/ksc/")
        self.assertIn("<path", make_flyer.qr_svg())

    @unittest.skipUnless((DIST / "spacecoast/index.html").exists(), "needs a build")
    def test_linked_and_published(self):
        self.assertIn("/flyer/astro-radar-space-coast.pdf", (DIST / "spacecoast/index.html").read_text(encoding="utf-8"))
        self.assertTrue((DIST / "flyer/astro-radar-space-coast.pdf").exists())


if __name__ == "__main__":
    unittest.main()
