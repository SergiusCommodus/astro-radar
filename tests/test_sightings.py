"""Opt in sightings (sightings.py, src/logbook.js, worker/src/sightings.js): python3 -m unittest tests.test_sightings
The switch, what the code sends (the launch, a five digit ZIP, what was seen; never the note), and the built site in whichever state it was built:
off (the repository's state): no data-sight, no new origin, nothing on the Privacy page; on (SIGHTINGS=on SIGHTINGS_URL=...): the hook on every
launch page's I saw it, its policy, the Privacy section."""
import json, pathlib, re, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import sightings  # noqa: E402


class Switch(unittest.TestCase):
    def test_off_unless_asked(self):
        cfg = json.loads((ROOT / "data/config.json").read_text(encoding="utf-8"))
        self.assertFalse(cfg["sightings"]["on"], "sightings stay off in the repository until docs/SIGHTINGS-SETUP.md is done")
        self.assertIsNone(sightings.load(cfg, env={}))
        self.assertIsNone(sightings.load({}, env={}))

    def test_on_needs_a_clean_origin(self):
        ok = sightings.load({"sightings": {"on": True, "url": "https://w.example.workers.dev/"}}, env={})
        self.assertEqual(ok, {"url": "https://w.example.workers.dev", "origin": "https://w.example.workers.dev"})
        self.assertEqual(sightings.load({}, env={"SIGHTINGS": "on", "SIGHTINGS_URL": "http://127.0.0.1:8304"})["origin"], "http://127.0.0.1:8304")
        for bad in ("", "http://evil.example", "https://w.example/path", "ftp://x"):
            with self.assertRaises(sightings.SightingsConfigError):
                sightings.load({"sightings": {"on": True, "url": bad}}, env={})

    def test_what_is_sent_is_only_the_three_things(self):
        js = (ROOT / "src/logbook.js").read_text(encoding="utf-8")
        body = re.search(r"JSON\.stringify\(\{ launch: lj\.id, zip: from, seen: how \}\)", js)
        self.assertTrue(body, "the opt in request carries the launch, the ZIP and what was seen, nothing else")
        i = js.index("SIGHT + '/sightings'")
        self.assertNotIn("note", js[i - 100:i + 400].lower().replace("never your note", ""))
        self.assertIn("credentials: 'omit'", js)

    def test_the_box_is_never_ticked_for_you(self):
        js = (ROOT / "src/logbook.js").read_text(encoding="utf-8")
        self.assertNotRegex(js, r'id="sawSend"[^>]*checked')
        self.assertIn("$('sawSend').checked = false", js)


@unittest.skipUnless((DIST / "privacy/index.html").exists(), "needs a build")
class Built(unittest.TestCase):
    def pages(self):
        for f in (DIST / "launch").glob("*/index.html"):
            h = f.read_text(encoding="utf-8")
            if 'id="saw"' in h:
                yield f, h

    def test_state_of_the_build(self):
        priv = (DIST / "privacy/index.html").read_text(encoding="utf-8")
        on = "Sending a sighting" in priv
        n = 0
        for f, h in self.pages():
            n += 1
            m = re.search(r'<section class="saw" id="saw" hidden( data-sight="([^"]*)")?>', h)
            self.assertTrue(m, f)
            csp = re.search(r'connect-src [^;"]*', h).group(0)
            if on:
                self.assertTrue(m.group(2), f"{f}: the Worker's address rides on the section")
                self.assertIn(m.group(2), csp, f"{f}: its policy may reach the Worker")
            else:
                self.assertIsNone(m.group(1), f"{f}: sightings are off, so nothing of them")
                # alerts (a bell on the page) may add their own Worker's origin; sightings must add nothing
                al = re.sub(r"https://astro-radar-feed\.astro-radar-feed\.workers\.dev|http://127\.0\.0\.1:8303", "", csp)
                self.assertEqual(" ".join(al.split()), "connect-src 'self' https://api.weather.gov")
        self.assertGreater(n, 0)
        if on:
            # with alerts also on (the config since December 2026) the ZIP sentence names both: "or choose to send a sighting"
            self.assertTrue("unless you choose to send a sighting" in priv or "or choose to send a sighting" in priv)
            self.assertIn("your note", priv)
        else:
            self.assertNotIn("Send this sighting", priv)


if __name__ == "__main__":
    unittest.main()
