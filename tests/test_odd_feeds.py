"""Phase 18 A4: odd feeds. The fast half: which entries of an odd feed get a launch page (launch_pages.has_page) and that the build keeps
only those, once each, before any page is written. The slow half (a whole build per variant) is tests/odd_feeds.py; after one of its
builds, ODD_DIST=dist ODD_VARIANT=odd runs its page checks here too.  python -m unittest tests.test_odd_feeds"""
import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
import launch_pages as lp  # noqa: E402
import odd_feeds  # noqa: E402

NOW = datetime(2026, 12, 16, 12, tzinfo=timezone.utc)


class HasPage(unittest.TestCase):
    def setUp(self):
        self.v = odd_feeds.variants(NOW)

    def test_odd_entries(self):
        got = {l["id"]: lp.has_page(l) for l in self.v["odd"]["launches"] + self.v["odd"]["recent"]}
        self.assertTrue(got["odd1"])
        self.assertTrue(got["uni1"], "a long unicode name with markup still gets a page (escaped)")
        self.assertTrue(got["zero1"], "a pad at 0,0 is a place")
        self.assertTrue(got["unk1"], "a provider not in providers.json gets a monogram")
        self.assertTrue(got["tbd1"])
        self.assertTrue(got["nomis1"], "an empty mission is named <rocket> Launch")
        self.assertTrue(got["rec1"], "a recent launch with no result")
        self.assertFalse(got["bare1"], "no rocket: no page (it stopped the build with a KeyError)")
        self.assertFalse(got["rec2"])
        self.assertFalse(got["noveh1"])
        self.assertFalse(got["../x y"], "an unsafe id is never a path")

    def test_not_dicts_and_bad_times(self):
        self.assertFalse(lp.has_page(None))
        self.assertFalse(lp.has_page("x"))
        self.assertFalse(lp.has_page({"id": "a1", "veh": "Falcon 9", "utc": "soon"}))
        self.assertFalse(lp.has_page({"id": "a1", "veh": "Falcon 9"}))

    def test_build_keeps_each_entry_once(self):
        """build.py drops what has_page refuses and the second copy of an id before any page is written (the page script reads the same file)"""
        src = (ROOT / "build.py").read_text(encoding="utf-8")
        self.assertIn("has_page", src)
        self.assertIn("feed: left out", src)

    def test_many(self):
        self.assertEqual(len(self.v["many"]["launches"]), 200)
        self.assertEqual(len({l["id"] for l in self.v["many"]["launches"]}), 200)


@unittest.skipUnless(os.environ.get("ODD_DIST"), "after python tests/odd_feeds.py <variant>: ODD_DIST=dist ODD_VARIANT=<variant>")
class Built(unittest.TestCase):
    def test_pages(self):
        name = os.environ.get("ODD_VARIANT", "odd")
        f = json.loads((ROOT / os.environ["ODD_DIST"] / "launches.json").read_text(encoding="utf-8"))
        self.assertEqual(odd_feeds.check(name, f), [])


if __name__ == "__main__":
    unittest.main()
