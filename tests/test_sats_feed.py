"""The stations in the feed (scripts/fetch_launches.py, Phase 15 M6): python3 -m unittest tests.test_sats_feed
CelesTrak's stations group is parsed into one entry for the ISS and one for Tiangong (the group's modules and visiting ships share their station's orbit and are left
out), anything wrong is refused, --sats-file puts them in the feed, and a failed fetch keeps the last good copy, marked stale."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import fetch_launches as fl  # noqa: E402

TXT = (ROOT / "tests/sats/stations.txt").read_text(encoding="utf-8")
NOW = datetime(2026, 12, 14, 12, tzinfo=timezone.utc)


class Stations(unittest.TestCase):
    def test_parses_the_group(self):
        v = fl.sats_from(TXT, NOW)
        self.assertEqual([o["id"] for o in v["list"]], [25544, 48274])
        self.assertEqual([o["name"] for o in v["list"]], ["International Space Station", "Tiangong"])
        for o in v["list"]:
            self.assertEqual(len(o["tle"]), 2)
            self.assertTrue(o["epoch"].startswith("2026-12-14"), o["epoch"])

    def test_the_iss_is_required_and_junk_refused(self):
        self.assertIsNone(fl.sats_from("", NOW))
        self.assertIsNone(fl.sats_from("<html>No GP data found</html>", NOW))
        no_iss = "\n".join(TXT.splitlines()[3:])
        self.assertIsNone(fl.sats_from(no_iss, NOW))
        only_iss = fl.sats_from("\n".join(TXT.splitlines()[:3]), NOW)
        self.assertEqual([o["id"] for o in only_iss["list"]], [25544])

    def test_sats_file_goes_into_the_feed(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d) / "launches.json"
            subprocess.run([sys.executable, str(ROOT / "scripts/fetch_launches.py"), str(out), "--from-file", str(ROOT / "tests/raw_ll2.json"),
                            "--now", "2026-10-26T00:00:00Z", "--sats-file", str(ROOT / "tests/sats/stations.txt")], check=True, capture_output=True)
            self.assertEqual(len(json.loads(out.read_text(encoding="utf-8"))["sats"]["list"]), 2)

    def test_last_good_copy_is_kept_and_marked_stale(self):
        with tempfile.TemporaryDirectory() as d:
            out = pathlib.Path(d) / "launches.json"
            out.write_text(json.dumps({"launches": [], "sats": fl.sats_from(TXT, NOW)}), encoding="utf-8")
            v = fl.sats_last_good(out)
            self.assertTrue(v["stale"])
            self.assertEqual(len(v["list"]), 2)


if __name__ == "__main__":
    unittest.main()
