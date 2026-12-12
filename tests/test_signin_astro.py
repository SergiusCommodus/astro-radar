"""Sign in with Astro (auth.py mode "astro", signin_page.page_astro, src/account_oidc.js, src/signin_oidc.js, docs/SIGNIN-ASTRO.md):
python3 -m unittest tests.test_signin_astro
The mode's config checks (a public client: no secret, an https issuer), that the Privacy text names every key the two scripts keep and no
outside host, and, for a build made in this mode (AUTH=on AUTH_MODE=astro AUTH_ISSUER=... AUTH_CLIENT_ID=...), that the built site has the
page, no supabase.js, the issuer in the policies and no secret anywhere. tests/signin_astro.cjs runs the flow against tests/mock_astro_oidc.mjs."""
import json
import pathlib
import re
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))
import auth  # noqa: E402
import info_pages  # noqa: E402

ASTRO_CFG = {"auth": {"on": True, "mode": "astro", "issuer": "https://auth.astrosocial.io", "client_id": "astro-radar"}}


class Config(unittest.TestCase):
    def test_astro_mode_loads(self):
        a = auth.load(ASTRO_CFG, env={})
        self.assertEqual((a["mode"], a["issuer"], a["client_id"], a["origin"]), ("astro", "https://auth.astrosocial.io", "astro-radar", "https://auth.astrosocial.io"))
        self.assertEqual(a["key"], "", "no key of any kind in this mode")

    def test_off_unless_asked(self):
        cfg = json.loads((ROOT / "data/config.json").read_text(encoding="utf-8"))
        self.assertIsNone(auth.load({"auth": {**ASTRO_CFG["auth"], "on": False}}, env={}))
        self.assertIsNone(auth.load(cfg, env={}), "sign in stays off in the repository")

    def test_env_switches(self):
        a = auth.load({}, env={"AUTH": "on", "AUTH_MODE": "astro", "AUTH_ISSUER": "http://127.0.0.1:8304", "AUTH_CLIENT_ID": "astro-radar"})
        self.assertEqual(a["origin"], "http://127.0.0.1:8304")

    def test_a_public_client_keeps_no_secret(self):
        for k in ("client_secret", "secret", "clientSecret"):
            with self.assertRaises(auth.AuthConfigError):
                auth.load({"auth": {**ASTRO_CFG["auth"], k: "x"}}, env={})
        with self.assertRaises(auth.AuthConfigError):
            auth.load(ASTRO_CFG, env={"AUTH_CLIENT_SECRET": "x"})

    def test_issuer_checks(self):
        for good in ("https://auth.astrosocial.io", "https://auth.astrosocial.io/oidc/", "http://127.0.0.1:8304"):
            auth.check_issuer(good)
        for bad in ("http://auth.astrosocial.io", "https://user@auth.astrosocial.io", "https://auth.astrosocial.io?x=1", "https://auth.astrosocial.io#x", "https://localhost", "", "ftp://x.example"):
            with self.assertRaises(auth.AuthConfigError, msg=bad):
                auth.check_issuer(bad)
        for bad in ("", "a", "x" * 65, "has space", "semi;colon"):
            with self.assertRaises(auth.AuthConfigError, msg=bad):
                auth.check_client_id(bad)

    def test_unknown_mode(self):
        with self.assertRaises(auth.AuthConfigError):
            auth.load({"auth": {"on": True, "mode": "oauth2"}}, env={})

    def test_the_header_slot(self):
        s = auth.slot(auth.load(ASTRO_CFG, env={}))
        self.assertIn('data-iss="https://auth.astrosocial.io"', s)
        self.assertIn('data-cid="astro-radar"', s)
        self.assertNotIn("data-key", s)


class Code(unittest.TestCase):
    ACC = (ROOT / "src/account_oidc.js").read_text(encoding="utf-8")
    SIG = (ROOT / "src/signin_oidc.js").read_text(encoding="utf-8")

    def test_the_privacy_text_names_every_key_and_no_other_host(self):
        keys = set(re.findall(r"radar\.[a-z][a-z.\-]*", self.ACC + self.SIG))
        keys = {k.rstrip(".-") for k in keys}
        # radar.rem is the reminders the page lists (the Privacy page's own words), the rest are the sign in's
        self.assertTrue(keys <= {"radar.auth", "radar.authflow", "radar.next", "radar.rem"}, f"the sign in keeps a new key: {sorted(keys)}")
        t = re.sub(r"<[^>]+>", "", info_pages.ACCOUNT_ASTRO)
        for k in ("radar.auth", "radar.authflow", "radar.next"):
            self.assertIn(k, t, k)
        for words in ("never sees your Astro password", "whether you have Astro Plus", "18 or older", "no email, no friends, no chats or plans",
                      "asks Astro to end the access token", "does not sign you out of Astro itself"):
            self.assertIn(words, t, words)
        hosts = set(re.findall(r"https?://[A-Za-z0-9.\-]+", self.ACC + self.SIG))
        self.assertEqual(hosts, {"https://astrosocial.io"}, "the scripts talk to the issuer from the page's config and name no other host")

    def test_no_secret_and_no_unsafe_calls(self):
        for src in (self.ACC, self.SIG):
            self.assertNotRegex(src, r"client_secret|service_role|sb_secret|innerHTML|eval\(|document\.write")
        self.assertIn("code_challenge_method", self.SIG)
        self.assertIn("'S256'", self.SIG)
        for need in ("claims.nonce", "claims.iss", "claims.aud", "claims.exp", "crypto.subtle.verify"):
            self.assertIn(need, self.SIG)


@unittest.skipUnless((DIST / "signin" / "index.html").exists() and 'data-iss="' in (DIST / "signin" / "index.html").read_text(encoding="utf-8"),
                     "dist is not built in Sign in with Astro mode")
class Built(unittest.TestCase):
    def test_the_site(self):
        page = (DIST / "signin" / "index.html").read_text(encoding="utf-8")
        self.assertNotRegex(page, r'type="password"|siGoogle|supabase', "one button, no password box, no Google, no Supabase")
        self.assertFalse((DIST / "vendor" / "supabase.js").exists(), "supabase.js is not published in this mode")
        self.assertIn("Sign in with Astro", page)
        iss = re.search(r'data-iss="([^"]+)"', page).group(1)
        self.assertIn("connect-src 'self' " + re.match(r"(https?://[^/]+)", iss).group(1), page)
        self.assertNotIn("client_secret", (DIST / "account.js").read_text(encoding="utf-8") + (DIST / "signin.js").read_text(encoding="utf-8"))
        self.assertNotIn("supabase", (DIST / "account.js").read_text(encoding="utf-8"))
        priv = (DIST / "privacy" / "index.html").read_text(encoding="utf-8")
        self.assertIn("never sees your Astro password", priv)
        self.assertNotIn("Supabase", priv.split('id="account"', 1)[1].split("</details>", 1)[0])
        for h in (DIST / "index.html", DIST / "about" / "index.html"):
            self.assertIn('id="acct"', h.read_text(encoding="utf-8"), f"{h.name}: the account control")


if __name__ == "__main__":
    unittest.main()
