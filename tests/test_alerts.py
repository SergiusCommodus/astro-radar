"""Launch alerts on the site's side (alerts.py, src/alerts.js, the Privacy page): the switch, the bell, and that the Privacy page says what
the code keeps and sends. The Worker's side is tested in worker/test/alerts.test.mjs, the browser in tests/alerts.cjs.
Run: python3 -m unittest tests.test_alerts"""
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import alerts  # noqa: E402
import info_pages  # noqa: E402

JS = (ROOT / "src/alerts.js").read_text(encoding="utf-8")
STATE = (ROOT / "worker/src/alertstate.js").read_text(encoding="utf-8")


def privacy_text(on, email=True):
    alerts.ON = {"url": "https://alerts.example", "origin": "https://alerts.example", "email": email} if on else None
    captured = {}
    real = info_pages.page
    info_pages.page = lambda slug, title, desc, body, ctx, **kw: captured.setdefault("body", body)
    try:
        info_pages.privacy({})
    finally:
        info_pages.page = real
        alerts.ON = None
    return re.sub(r"<[^>]+>", "", captured["body"])


class Switch(unittest.TestCase):
    def test_off_by_default_and_off_writes_nothing(self):
        import json
        cfg = json.loads((ROOT / "data/config.json").read_text(encoding="utf-8"))
        self.assertIsNone(alerts.load({}, env={}), "no config means alerts off")
        self.assertIsNone(alerts.load({"alerts": {"on": False, "url": ""}}, env={}))
        # December 2026: George turned push alerts on (the Worker has the push keys; email is not set up, so "email" is not in the config)
        got = alerts.load(cfg, env={})
        self.assertEqual(got and got["origin"], "https://astro-radar-feed.astro-radar-feed.workers.dev")
        self.assertFalse(got["email"], "email wording on the Privacy page waits until the Worker has a sending key")
        self.assertTrue(alerts.load({"alerts": {"on": True, "url": "https://a.example", "email": True}}, env={})["email"])
        self.assertTrue(alerts.load(cfg, env={"ALERTS_EMAIL": "on"})["email"])
        self.assertFalse(alerts.load(cfg, env={"ALERTS": "on", "ALERTS_URL": "https://a.example"})["email"])
        alerts.ON = None
        self.assertEqual(alerts.bell(launch=("a", "A")), "")
        self.assertEqual(alerts.page_bits("<body>x</body>"), "<body>x</body>")

    def test_on_needs_an_https_origin(self):
        self.assertEqual(alerts.load({}, env={"ALERTS": "on", "ALERTS_URL": "https://radar-alerts.example.workers.dev/"})["url"],
                         "https://radar-alerts.example.workers.dev")
        self.assertEqual(alerts.load({}, env={"ALERTS": "on", "ALERTS_URL": "http://127.0.0.1:8303"})["url"], "http://127.0.0.1:8303")
        for bad in ("", "http://example.com", "https://x.example/path", "javascript:alert(1)"):
            with self.assertRaises(alerts.AlertsConfigError, msg=bad):
                alerts.load({}, env={"ALERTS": "on", "ALERTS_URL": bad})

    def test_bell_escapes_and_skips_other(self):
        alerts.ON = {"url": "https://a.example", "origin": "https://a.example"}
        try:
            b = alerts.bell(launch=("x1", 'A "quoted" <name>'), pad=("pad80", "SLC 40"), provider=("other", "Someone"))
            self.assertIn('data-al-ln="A &quot;quoted&quot; &lt;name&gt;"', b)
            self.assertIn('data-al-p="pad80"', b)
            self.assertNotIn("data-al-v", b, "a provider outside providers.json cannot be followed")
            page = alerts.page_bits('<meta content="default-src \'self\'; connect-src \'self\' https://api.weather.gov; img-src x"><body>' + b + "</body>")
            self.assertIn("connect-src 'self' https://api.weather.gov https://a.example;", page)
            self.assertEqual(page.count('src="/alerts.js"'), 1)
        finally:
            alerts.ON = None


class PrivacyIsTrue(unittest.TestCase):
    def test_the_key_this_browser_keeps(self):
        keys = set(re.findall(r"'(radar\.[a-z]+)'", JS))
        self.assertEqual(keys, {"radar.alerts", "radar.zipinfo", "radar.zip"}, "alerts.js keeps or reads a new key: say so on the Privacy page")
        self.assertEqual(set(re.findall(r"K = '(radar\.[a-z]+)'", JS)), {"radar.alerts"}, "the only key alerts.js writes")
        self.assertNotIn("document.cookie", JS)

    def test_it_talks_only_to_the_alert_worker(self):
        self.assertEqual(re.findall(r"fetch\('https?://", JS), [], "alerts.js fetches an outside host other than its Worker")
        self.assertIn("fetch(API + ", JS)

    def test_what_the_worker_stores_is_what_the_page_says(self):
        # the fields of a subscription record (push and email) and of cleanPrefs
        fields = set()
        for m in re.finditer(r"rec = \{ via: '(?:push|email)', ([^}]+(?:\}[^}]*)*?)\};", STATE):
            fields |= set(re.findall(r"(\w+):", m.group(1)))
        prefs = re.search(r"return \{ follows, types, mute: [^,]+, crew: [^,]+, qh, zip, tz, scope, lang \};", STATE)
        self.assertTrue(prefs, "cleanPrefs changed: check the Privacy page")
        fields |= {"follows", "types", "mute", "crew", "qh", "zip", "tz", "scope", "lang"}
        self.assertTrue(fields <= {"via", "push", "endpoint", "keys", "p256dh", "auth", "ep", "th", "made", "seen", "email", "em", "off",
                                   "follows", "types", "mute", "crew", "qh", "tst", "zip", "tz", "scope", "lang"}, f"the Worker stores something new: {sorted(fields)}")
        t = privacy_text(True)
        for words in ("address at its push service", "two keys", "what you follow (launches, pads, providers, regions)", "whether only crewed launches count", "your quiet hours", "when you last asked for a test message", "which alerts you chose", "whether reminders are held to launches your ZIP may see",
                      "whether Starlink is muted", "your time zone", "the language of the page you signed up on", "when you signed up", "your saved ZIP code and its center's latitude and longitude",
                      "Resend", "48 hours", "30 days after nothing you followed is left", "radar.alerts", "Cloudflare", "deletes your record at once",
                      "National Weather Service", "With neither (Every launch I follow, and no Go outside) your ZIP code is never sent"):
            self.assertIn(words, t, words)
        self.assertIn("Your ZIP code stays in your browser, unless you choose alerts for launches you may see from it, or Go outside alerts", t)
        self.assertNotIn("Your ZIP code never leaves your browser", t, "with alerts on, the ZIP can leave (Go outside), so the page must not say never")

    def test_the_numbers_the_page_gives_are_the_codes(self):
        self.assertIn("PEND_MS = 48 * 3600 * 1000", STATE)
        self.assertIn("IDLE_MS = 30 * 86400 * 1000", STATE)
        self.assertIn("deletes the counts the next day", privacy_text(True))
        self.assertIn("if (r.d !== day) await st.delete(key)", STATE)

    def test_every_sign_up_form_that_counts_by_ip_is_said(self):
        # Phase 17 C2: the push form counts sign ups per hashed IP address and day (subscribePush -> limit('push', ip)) but the push only text did not say so
        self.assertIn("this.limit('push', ip, PUSH_SIGNUPS_PER_IP)", STATE)
        for email in (False, True):
            t = privacy_text(True, email=email)
            self.assertIn("scrambled form of your IP address", t[t.index("If you turn on launch alerts"):], f"email={email}")

    def test_push_only_says_nothing_about_email(self):
        t = privacy_text(True, email=False)
        a = t[t.index("If you turn on launch alerts"):]
        for words in ("Resend", "mail", "address", "unsubscribe", "Unsubscribe", "Confirm", "48 hours"):
            if words == "address":
                self.assertNotIn("your address", a)
            else:
                self.assertNotIn(words, a, words)
        for words in ("address at its push service", "two keys", "The server keeps:", "radar.alerts", "Turn off all alerts deletes your record at once",
                      "30 days after nothing you followed is left", "Cloudflare", "National Weather Service"):
            self.assertIn(words, a, words)

    def test_the_sheet_hides_email_until_the_worker_says_so(self):
        self.assertIn("ef.hidden = true;", JS)
        self.assertIn("if (c && c.email) { EM = true; ef.hidden = false; }", JS)
        self.assertNotIn("Try email instead.'\n", JS)

    def test_alerts_off_the_page_is_unchanged(self):
        t = privacy_text(False)
        self.assertIn("Your ZIP code never leaves your browser", t)
        self.assertNotIn("launch alerts", t.lower())


if __name__ == "__main__":
    unittest.main()
