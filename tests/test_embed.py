"""Embeddable countdown (Phase 17 D1): the framed page has the strictest policy it can (no connection, no form, no inline script, only its own files), carries no
tracker, cookie or storage call, is noindex and out of the Spanish twins; the help page is in the sitemap and search with a Spanish twin. Needs a build."""
import json
import re
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT))


class Texts(HTMLParser):
    """the text nodes of a fragment, skipping script and style"""
    def __init__(self):
        super().__init__()
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, a):
        self.skip += tag in ("script", "style", "textarea")

    def handle_endtag(self, tag):
        self.skip -= tag in ("script", "style", "textarea")

    def handle_data(self, d):
        if not self.skip and d.strip():
            self.out.append(" ".join(d.split()))


def help_html():
    import embed_page
    feed = json.loads((ROOT / "tests" / "launches.json").read_text(encoding="utf-8"))
    provs = {p["key"]: p for p in json.loads((ROOT / "data" / "providers.json").read_text(encoding="utf-8"))["providers"]}
    return embed_page.help_page({"providers": provs}, lambda path, title, desc, body, ctx, **k: f"<h1>{title}</h1><p>{desc}</p>{body}", feed, None), feed


class HelpControls(unittest.TestCase):
    """Phase 18 G1, no build needed: the help page's kind, provider, pad, theme and size controls, labelled, and every word of them in Spanish"""
    def test_controls(self):
        h, feed = help_html()
        for v in ("provider", "pad", "launch", "ticker"):
            self.assertIn(f'<option value="{v}">', h)
        for i, label in (("ehW", "Which launch"), ("ehP", "Provider"), ("ehD", "Pad"), ("ehT", "Look"), ("ehZ", "Size"), ("ehG", "Language")):
            self.assertRegex(h, r'<label[^>]*>' + label + r'<select id="' + i + '"', f"{i} has a visible label")
        for v in ("s", "l"):
            self.assertIn(f'<option value="{v}">', re.search(r'<select id="ehZ">.*?</select>', h).group(0))
        import calendar_feeds
        slugs = {calendar_feeds.pad_slug(f["pad"]) for f in feed["launches"] if (f.get("pad") or {}).get("n")}
        got = set(re.findall(r'<option value="([^"]+)"', re.search(r'<select id="ehD">.*?</select>', h).group(0)))
        self.assertEqual(got, slugs, "one pad option per pad slug, the same slug as its /pad/ page")
        import embed_page
        self.assertIn(".eh select{min-height:44px", embed_page.CSS, "every control at least 44 px tall")
        self.assertNotRegex(re.sub(r"<[^>]+>", " ", h), r"[A-Za-z]-[A-Za-z]{2,}(?![^<]*</option>)", "no hyphens in copy")

    def test_spanish(self):
        import es_site
        h, feed = help_html()
        D = es_site.Dict()
        names = {"English", "Español", "Astro Radar", "Launch Library 2"}
        names |= {re.sub(r"<[^>]+>", "", o) for o in re.findall(r'<option value="[^"]+">([^<]+)</option>', re.search(r'<select id="ehP">.*?</select>', h).group(0))}
        names |= {o for o in re.findall(r'<option value="[^"]+">([^<]+)</option>', re.search(r'<select id="ehD">.*?</select>', h).group(0))}
        t = Texts()
        t.feed(h)
        miss = [x for x in t.out if x not in names and x.strip(" .:") and re.search(r"[A-Za-z]{2}", x) and D.tr(x, note=False) is None and D.tr(x.strip(), note=False) is None]
        self.assertEqual(miss, [], "every word of the help page has its Spanish")
        for k in ("Copied", "Press Ctrl+C or Cmd+C to copy"):
            self.assertIsNotNone(D.tr(k, note=False), k)
        js = (ROOT / "src" / "embed.js").read_text(encoding="utf-8")
        self.assertIn("Próximos lanzamientos", js, "the ticker's own Spanish")

    def test_widget_data_has_pad_slugs(self):
        import embed_page
        import calendar_feeds
        feed = json.loads((ROOT / "tests" / "launches.json").read_text(encoding="utf-8"))
        d = embed_page.data(feed, None, {})
        self.assertTrue(d)
        for x in d:
            f = next(f for f in feed["launches"] if f["id"] == x["id"])
            self.assertEqual(x["pk"], calendar_feeds.pad_slug(f["pad"]) if (f.get("pad") or {}).get("n") else "")

    def test_far_provider_and_pad_kept(self):
        import embed_page
        base = {"pad": {"n": "Pad A", "full": "Pad A, Here, FL, USA"}, "prov": "spacex", "veh": "Falcon 9", "mis": "X"}
        ls = [dict(base, id=f"a{i}", utc=f"2030-01-{1 + i // 24:02d}T{i % 24:02d}:00:00Z") for i in range(45)]
        ls.append(dict(base, id="far", utc="2030-02-01T00:00:00Z", prov="rocketlab", pad={"n": "Pad B", "full": "Pad B, There"}))
        d = embed_page.data({"launches": ls}, None, {})
        self.assertEqual(len(d), 41)
        self.assertEqual(d[-1]["id"], "far", "the next launch of a provider or pad past the first 40 is kept")
        self.assertEqual(d[-1]["pk"], "pad-b-there")


@unittest.skipUnless((DIST / "embed" / "index.html").exists(), "needs a build")
class Embed(unittest.TestCase):
    def test_policy_and_privacy(self):
        h = (DIST / "embed" / "index.html").read_text(encoding="utf-8")
        csp = re.search(r'Content-Security-Policy" content="([^"]+)"', h).group(1)
        for d in ("default-src 'none'", "script-src 'self'", "connect-src 'none'", "form-action 'none'", "object-src 'none'"):
            self.assertIn(d, csp)
        self.assertNotIn("unsafe-inline", csp)
        self.assertIn('content="noindex"', h)
        self.assertNotRegex(re.sub(r'<script type="application/json".*?</script>', "", h, flags=re.S), r"<script(?![^>]*\bsrc=)")
        js = (DIST / "embed.js").read_text(encoding="utf-8")
        for bad in ("localStorage", "sessionStorage", "document.cookie", "fetch(", "XMLHttpRequest", "sendBeacon", "navigator.geolocation"):
            self.assertNotIn(bad, js, bad)
        self.assertFalse((DIST / "es" / "embed" / "index.html").exists(), "the widget picks its language by ?lang=es")

    def test_help_page_is_findable_and_spanish(self):
        self.assertIn("https://astroradar.io/embed/help/", (DIST / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertIn("embed/help/", (DIST / "search.json").read_text(encoding="utf-8"))
        es = (DIST / "es" / "embed" / "help" / "index.html").read_text(encoding="utf-8")
        self.assertIn("Incrusta una cuenta regresiva", es)
        self.assertNotIn("http://", (DIST / "embed" / "help" / "index.html").read_text(encoding="utf-8").replace("http://www.w3.org", ""))

    def test_help_page_new_controls_and_spanish(self):
        h = (DIST / "embed" / "help" / "index.html").read_text(encoding="utf-8")
        for i in ("ehD", "ehZ"):
            self.assertIn(f'id="{i}"', h)
        for slug in re.findall(r'<option value="([^"]+)"', re.search(r'<select id="ehD">.*?</select>', h, re.S).group(0)):
            self.assertTrue((DIST / "pad" / slug / "index.html").exists(), f"pad option {slug} has its pad page")
        self.assertIn(".eh select{min-height:44px", (DIST / "launch.css").read_text(encoding="utf-8"))
        es = (DIST / "es" / "embed" / "help" / "index.html").read_text(encoding="utf-8")
        for w in ("Tamaño", "Pequeño", "Grande", "Plataforma", "El próximo lanzamiento desde una plataforma", "Los próximos tres lanzamientos, en una línea"):
            self.assertIn(w, es)
        for w in (">Size<", ">Small<", ">Large<", "The next launch from a pad"):
            self.assertNotIn(w, es)
        w = (DIST / "embed" / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="emTk"', w)
        self.assertLess(len(w.encode("utf-8")), 16000, "the widget page stays small")

    def test_provider_names_not_keys(self):
        h = (DIST / "embed" / "help" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<option value="spacex">SpaceX</option>', h)


if __name__ == "__main__":
    unittest.main()
