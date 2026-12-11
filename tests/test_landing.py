"""Phase 3 M4: where and roughly when the booster lands (from the feed's land and timeline only), and Moved N times on the change log.
python3 -m unittest tests.test_landing"""
import pathlib, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import launch_pages as lp  # noqa: E402

LAND = {"t": "ASDS", "n": "Of Course I Still Love You", "at": "OCISLY"}
RTLS = {"t": "RTLS", "n": "Landing Zone 4", "at": "LZ-4"}


class Landing(unittest.TestCase):
    def test_when_from_the_providers_timeline_only(self):
        self.assertEqual(lp.landing_when({"tl": [[-180, "Go poll"], [150, "Stage separation"], [510, "Booster landing"]]}), 510)
        self.assertEqual(lp.landing_when({"tl": [[460, "Landing burn"], [470, "Landing legs deploy"], [510, "Booster Landing"]]}), 510)
        self.assertIsNone(lp.landing_when({"tl": [[460, "Landing burn"], [100, "Max Q"]]}), "a landing burn is not the landing")
        self.assertIsNone(lp.landing_when({"tl": [[300, "Island flyover"]]}), "a word that only contains lands")
        self.assertIsNone(lp.landing_when({}))
        self.assertIsNone(lp.landing_when({"tl": "junk"}))

    def test_note_says_when_only_when_the_feed_does(self):
        h = lp.boom_note({"land": LAND, "tl": [[500, "Landing"]]})
        self.assertIn("about 8 minutes after liftoff", h)
        self.assertIn("Sonic boom", h)
        self.assertNotIn("after liftoff.</p>", lp.boom_note({"land": LAND}).replace("A landing that far out is not usually heard on land.", ""), "no timeline, no time")
        self.assertNotIn("The provider's timeline puts the landing", lp.boom_note({"land": RTLS}))
        self.assertEqual(lp.boom_note({"tl": [[500, "Landing"]]}), "", "no landing in the feed, nothing said")
        self.assertIn("about 8 minutes after liftoff", lp.boom_note({"land": RTLS, "tl": [[500, "Landing"]]}))

    def test_moved_n_times(self):
        ctx = {"when_text": lambda dt, z, mode="dt": "T"}
        mk = lambda k, d: {"k": k, "at": f"2026-12-0{d}T00:00:00Z", "from": f"2026-12-1{d}T00:00:00Z", "to": f"2026-12-1{d + 1}T00:00:00Z"}
        one = lp.change_log([mk("slip", 1)], ctx)
        self.assertIn("<h2>Moved 1 time</h2>", one)
        two = lp.change_log([mk("slip", 1), mk("scrub", 2)], ctx)
        self.assertIn("<h2>Moved 2 times</h2>", two)
        self.assertIn("<h2>Change log</h2>", lp.change_log([{"k": "status", "at": "2026-12-01T00:00:00Z", "from": "go", "to": "hold"}], ctx))


if __name__ == "__main__":
    unittest.main()
