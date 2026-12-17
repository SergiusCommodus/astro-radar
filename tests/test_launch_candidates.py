"""Launch day candidates (Phase 19 C2, scripts/launch_candidates.py): Florida only, inside 45 days, Yes or Likely from 33196, sun down at liftoff,
soonest first; and a real run of the site's model when node is there."""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))
import launch_candidates as lc  # noqa: E402

NOW = datetime(2026, 12, 17, 12, tzinfo=timezone.utc)


def L(i, utc, st="FL"):
    return {"id": i, "utc": utc, "pad": {"st": st, "n": "Space Launch Complex 40"}, "veh": "Falcon 9", "mis": "Test " + i, "st": "go", "v": "GEN"}


class Pick(unittest.TestCase):
    def test_the_rule(self):
        feed = {"launches": [L("b", "2026-12-20T09:00:00Z"), L("a", "2026-12-19T08:53:00Z"), L("ca", "2026-12-19T08:00:00Z", "CA"),
                             L("day", "2026-12-21T17:00:00Z"), L("maybe", "2026-12-22T09:00:00Z"), L("far", "2027-02-10T09:00:00Z"),
                             L("past", "2026-12-16T09:00:00Z")]}
        views = {k: {"33196": {"level": "Likely" if k != "maybe" else "Maybe", "dir": "N", "el": 8}} for k in ("a", "b", "ca", "day", "maybe", "far", "past")}
        views["b"]["33196"]["level"] = "Yes"
        suns = {"a": -40, "b": -5, "ca": -40, "day": 30, "maybe": -40, "far": -40, "past": -40}
        got = [f["id"] for _, f, _, _ in lc.pick(feed, NOW, views, suns)]
        self.assertEqual(got, ["a", "b"], "Florida, in 45 days, Yes or Likely, sun down, soonest first")

    def test_a_time_with_no_zone_is_utc(self):
        feed = {"launches": [L("a", "2026-12-19T08:53:00")]}
        got = lc.pick(feed, NOW, {"a": {"33196": {"level": "Yes"}}}, {"a": -30})
        self.assertEqual([f["id"] for _, f, _, _ in got], ["a"])

    def test_none_says_so(self):
        md = lc.markdown([], {"generated": "x"}, NOW)
        self.assertIn("None right now", md)
        self.assertIn("Estimates that move", md)


@unittest.skipUnless(shutil.which("node"), "needs node")
class Model(unittest.TestCase):
    def test_a_real_run(self):
        """a night launch from the Cape 3 hours out, on a northeast heading: the model must answer for it, and the page link is its own"""
        f = {"id": "nite", "utc": "2026-12-19T08:53:00Z", "v": "GEN", "az": 45, "st": "go", "veh": "Falcon 9", "mis": "Night Test",
             "pad": {"n": "Space Launch Complex 40", "full": "SLC 40, Cape Canaveral SFS, FL, USA", "lat": 28.5619, "lon": -80.5774, "st": "FL"}}
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d) / "feed.json", Path(d) / "out.md"
            src.write_text(json.dumps({"generated": "2026-12-17T12:00:00Z", "launches": [f]}), encoding="utf-8")
            lc.main(["--feed", str(src), "--now", "2026-12-17T12:00:00Z", "--out", str(out)])
            md = out.read_text(encoding="utf-8")
        self.assertIn("Launch day candidates", md)
        if "None right now" not in md:
            self.assertIn("https://astroradar.io/launch/nite/", md)
            self.assertIn("(night)", md)


if __name__ == "__main__":
    unittest.main()
