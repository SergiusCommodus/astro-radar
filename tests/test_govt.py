"""The government badge: a launch Launch Library lists as Government/Top Secret, or whose name starts with NROL, USSF, SDA or NRO, gets one
quiet word, Government, on the hero, the list row and the launch page (never a claim beyond the feed's own words). The Python rule
(launch_pages.govt) must agree with the page's (ORB.govt in src/model.js). Run after a build with a feed: python3 -m unittest tests.test_govt"""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import launch_pages  # noqa: E402

YES = [("Government/Top Secret", "Falcon 9 Block 5 | Starlink Group 6-1"), ("government/top secret", ""), (" Government ", "x"),
       (None, "Falcon 9 Block 5 | NROL-136"), ("", "Vulcan VC4S | USSF-87"), (None, "Falcon 9 Block 5 | SDA Tranche 1 Tracking Layer D"),
       ("Communications", "Minotaur IV | NROL-174"), (None, "NROL-195"), ("Unknown", "Falcon 9 | USSF-432")]
NO = [(None, "Falcon 9 Block 5 | Starlink Group 12-7"), ("Communications", "Atlas V | Amazon Kuiper KA-03"), ("Human Exploration", "SLS | Artemis II"),
      ("Earth Science", "Falcon 9 | SDAsat"), (None, "Falcon 9 | Transporter-15"), ("Unknown", ""), (None, None), ("Test Flight", "Starship | Flight 15"),
      ("Communications", "Falcon 9 | GPS III SV09 (not a name rule)")]


class Rule(unittest.TestCase):
    def test_python(self):
        for mt, n in YES:
            self.assertTrue(launch_pages.govt(mt, n), (mt, n))
        for mt, n in NO:
            self.assertFalse(launch_pages.govt(mt, n), (mt, n))

    def test_python_and_page_agree(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("no node")
        cases = YES + NO
        js = "const O=require('./src/model.js');process.stdout.write(JSON.stringify(" + json.dumps(cases) + ".map(c=>O.govt(c[0],c[1]))))"
        out = json.loads(subprocess.run([node, "-e", js], cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8").stdout)
        self.assertEqual(out, [launch_pages.govt(mt, n) for mt, n in cases])


@unittest.skipUnless((DIST / "launches.json").exists(), "build with a feed first")
class Pages(unittest.TestCase):
    def test_launch_pages(self):
        feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
        seen = {True: 0, False: 0}
        for f in feed["launches"] + feed.get("recent", []):
            page = DIST / "launch" / f["id"] / "index.html"
            if not page.exists():
                continue
            want = launch_pages.govt(f.get("mt"), f.get("mis"))
            has = bool(re.search(r'<span class="gov"[^>]*>Government</span>', page.read_text(encoding="utf-8")))
            self.assertEqual(has, want, f["id"] + " " + str(f.get("mis")))
            seen[want] += 1
        self.assertGreater(seen[False], 0)
        self.assertGreater(seen[True], 0, "the feed has no government launch to check; use the mock feed")

    def test_main_page_hero_is_hidden_unless_the_first_launch_is_government(self):
        html = (DIST / "index.html").read_text(encoding="utf-8")
        m = re.search(r'<span class="gov" id="heroGov"[^>]*>', html)
        self.assertTrue(m, "the hero's badge is in the markup")
        feed = json.loads((DIST / "launches.json").read_text(encoding="utf-8"))
        first = re.search(r'id="heroPage" href="launch/([^/"]+)/"', html)
        if first:
            f = next(x for x in feed["launches"] if x["id"] == first.group(1))
            self.assertEqual(" hidden" not in m.group(0), launch_pages.govt(f.get("mt"), f.get("mis")))


if __name__ == "__main__":
    unittest.main()
