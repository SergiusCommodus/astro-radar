"""The Spanish site (es_site.py, docs/ESPANOL.md), after a build with a feed:
every page has its Spanish twin, the two link each other with hreflang both ways, the sitemap lists both,
and no visible text on an /es/ page is left in English (names aside, and text marked lang="en": what a source wrote in English)."""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import os
DIST = Path(os.environ["DIST"]) if os.environ.get("DIST") else ROOT / "dist"
SITE = "https://astroradar.io/"

# English words that are not also Spanish words: one of them outside a name means a text was missed
EN = set("""the and of to from with your you is are this that will for at by its an be can when where what how which who
launch launches launched watch before after about only more here there see look looks set show shows hide get open close
liftoff time times today tonight tomorrow yesterday next last first all any every each other than then into over under
near far away up down out off live data updated minutes hours days seconds weather clouds sky sun moon night day
clear page pages link links share copy calendar reminder rocket rockets provider providers pad pads place places parking
fees hours restrooms closures source sources checked dated stated not would could should has have had was were been
our we us it they their them he she his her why because while until since also just very much many most some few""".split())
# words that are names or the same in both languages, even when they look English
SAME = set("""astro radar nasa noaa spacex starlink falcon heavy starship dragon crew blue origin new shepard glenn rocket lab electron
neutron ula vulcan atlas delta firefly alpha relativity terran stoke nova isro gslv pslv lvm3 jaxa h3 arianespace ariane vega
roscosmos soyuz angara proton cnsa long march kuiper kosmos epic celestrak swpc eonet jpl apod iss usa fl ca tx space coast cape
canaveral kennedy vandenberg starbase boca chica launch library thespacedevs devs spaceflight news api github supabase google
apple ios android iphone safari chrome firefox webkit youtube x twitter utc est edt pst pdt cst cdt mst mdt am pm km mi kp
openstreetmap osm wikimedia commons gibs blue marble terran planet shinyman cgtrader pillow satellite js mit sil barlow""".split())

# agencies and services named in English on every page
FIXED = ["National Weather Service", "Space Weather Prediction Center", "Spaceflight News API", "Center for Near Earth Object Studies",
         "The Space Devs", "Launch Library 2", "Image and Video Library", "Blue Marble", "Year in Launches"]

PAGES = None


def pages():
    global PAGES
    if PAGES is None:
        import sys
        sys.path.insert(0, str(ROOT))
        import es_site
        PAGES = sorted(es_site.pages_of(DIST))
    return PAGES


def names():
    """every name the pages may show: from the feed, the providers, the viewing places and the history"""
    out = set()

    def add(v):
        if isinstance(v, str) and v.strip():
            out.add(v.strip())

    for f in ("launches.json",):
        p = DIST / f
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            for L in (d.get("launches") or []) + (d.get("recent") or []):
                for k in ("mis", "veh", "vsrc", "mt", "orbit"):
                    add(L.get(k))
                pad = L.get("pad") or {}
                add(pad.get("n"))
                add(pad.get("full"))
                for part in (pad.get("full") or "").split(","):
                    add(part)
                b = L.get("bst") or {}
                add(b.get("sn"))
    pv = json.loads((ROOT / "data" / "providers.json").read_text(encoding="utf-8"))
    for p in pv["providers"]:
        add(p.get("n"))
        add(p.get("liveSrc"))
        for m in p.get("match") or []:
            add(m)
    for o in pv.get("others") or []:
        add(o.get("n"))
    vs = json.loads((ROOT / "data" / "viewing_spots.json").read_text(encoding="utf-8"))
    for p in vs.get("places") or []:
        for k in ("name", "n", "area", "town"):
            add(p.get(k))
        for s in p.get("sources") or []:
            if isinstance(s, dict):
                add(s.get("title"))
                add(s.get("name"))
    import sys
    sys.path.insert(0, str(ROOT))
    import archive_pages  # the archive's launch names, rockets, pads and places (Launch Library's own words)
    import launch_pages
    from datetime import datetime, timezone
    rows, _ = archive_pages.load(ROOT / "data" / "history" / "stats.json", datetime.now(timezone.utc))
    archive_pages.assign(rows, launch_pages)
    for r in rows:
        for k in ("mis", "short", "veh", "rocket", "prov", "pad", "loc", "orbit"):
            add(r.get(k))
        for part in (r.get("loc") or "").split(","):
            add(part)
    for n in FIXED:
        add(n)
    return sorted(out | {n.replace("-", " ") for n in out}, key=len, reverse=True)


class Text(HTMLParser):
    """the visible text of a page, each text node alone, skipping scripts, styles, lang="en", translate="no" and hidden templates"""
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.out, self.attrs = [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        skip = (tag in ("script", "style", "noscript", "template", "code", "svg") or a.get("lang", "").startswith("en")
                or a.get("translate") == "no")
        for k in ("title", "alt", "aria-label", "placeholder"):
            if a.get(k) and not skip and not any(s for _, s in self.stack):
                self.attrs.append(a[k])
        if tag == "meta" and a.get("name") in ("description",) and a.get("content"):
            self.attrs.append(a["content"])
        if tag not in self.VOID:
            self.stack.append((tag, skip))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID and self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if data.strip() and not any(s for _, s in self.stack):
            self.out.append(data)


def english(text, nm):
    """the English words left in a text once the names are taken out"""
    t = " " + re.sub(r"\s+", " ", text) + " "
    for n in nm:
        if n in t:
            t = t.replace(n, " ")
    t = re.sub(r"https?://\S+|\S+@\S+|\b[\w.-]+\.(?:io|com|org|gov|net|json|ics|js)\b|radar\.\w+", " ", t)
    words = re.findall(r"[A-Za-zÀ-ÿ']+", t)
    return [w for w in words if w.lower() in EN and w.lower() not in SAME]


@unittest.skipUnless((DIST / "index.html").exists(), "needs a build")
class Spanish(unittest.TestCase):
    def test_every_page_has_a_twin(self):
        miss = [r for r in pages() if not (DIST / "es" / r / "index.html").exists()]
        self.assertEqual(miss, [], "pages with no Spanish twin")
        self.assertGreater(len(pages()), 20)

    def test_hreflang_both_ways(self):
        for r in pages():
            en = (DIST / r / "index.html").read_text(encoding="utf-8")
            es = (DIST / "es" / r / "index.html").read_text(encoding="utf-8")
            if "data-thin" in en or "data-thin" in es:   # a thin page (prune_pages.py): noindex, and in no hreflang pair (its twin's either)
                for h in (en, es):
                    if "data-thin" in h:
                        self.assertNotIn('<link rel="alternate" hreflang=', h.split("</head>")[0], r)
                if "data-thin" in es:
                    self.assertNotIn('<link rel="alternate" hreflang=', en.split("</head>")[0], r)
                self.assertRegex(es, r'<html[^>]*\blang="es"', r)
                continue
            for h, lang in ((en, "en"), (es, "es")):
                head = h.split("</head>")[0]
                self.assertIn(f'<link rel="alternate" hreflang="en" href="{SITE}{r}">', head, f"{lang} {r}")
                self.assertIn(f'<link rel="alternate" hreflang="es" href="{SITE}es/{r}">', head, f"{lang} {r}")
                self.assertIn(f'<link rel="alternate" hreflang="x-default" href="{SITE}{r}">', head, f"{lang} {r}")
            self.assertRegex(es, r'<html[^>]*\blang="es"', r)
            if 'http-equiv="refresh"' in en:          # a moved page: its twin moves to the Spanish twin of the new place
                self.assertRegex(es, r'http-equiv="refresh" content="0;url=/es/', r)
                continue
            self.assertIn(f'<link rel="canonical" href="{SITE}es/{r}">', es, r)
            # the quiet switch: English links Español, Spanish links English, each to its twin
            self.assertIn(f'href="/es/{r}"', en, r)
            self.assertRegex(es, r'<a class="lang" data-lang href="/' + re.escape(r) + '"', r)

    def test_sitemap_lists_both(self):
        x = (DIST / "sitemap.xml").read_text(encoding="utf-8")
        locs = set(re.findall(r"<loc>(.*?)</loc>", x))
        for r in pages():
            thin = "data-thin" in (DIST / "es" / r / "index.html").read_text(encoding="utf-8") or "data-thin" in (DIST / r / "index.html").read_text(encoding="utf-8")
            if thin:
                self.assertNotIn(SITE + "es/" + r, locs, r)
                continue
            if SITE + r in locs:
                self.assertIn(SITE + "es/" + r, locs, r)
        self.assertIn('hreflang="es"', x)
        self.assertIn("xmlns:xhtml", x)

    def test_links_stay_in_spanish(self):
        tops = {r.split("/")[0] for r in pages() if r}
        for r in pages():
            es = (DIST / "es" / r / "index.html").read_text(encoding="utf-8")
            for href in re.findall(r'<a\b[^>]*\bhref="(/[^"]*)"', es):
                if 'data-lang' in href:
                    continue
                top = href[1:].split("/")[0].split("?")[0].split("#")[0]
                if href.startswith("/es/") or href.startswith("//") or re.search(r"\.[a-z0-9]{2,5}$", href.split("?")[0].split("#")[0]):
                    continue                     # a Spanish page, or a file the two pages share (launch.ics)
                if top in tops or href in ("/", "/#launches"):
                    # only the EN switch may point at an English page
                    self.assertRegex(es, r'<a class="lang" data-lang href="' + re.escape(href) + '"', f"{r} links {href} in English")

    def test_no_english_left(self):
        nm = names()
        bad = {}
        for r in pages():
            p = Text()
            p.feed((DIST / "es" / r / "index.html").read_text(encoding="utf-8"))
            for t in p.out + p.attrs:
                w = english(t, nm)
                if len(w) >= 2 or (w and len(t.split()) <= 3):
                    bad.setdefault(re.sub(r"\s+", " ", t).strip()[:120], r)
        lst = "\n".join(f"  {r or 'home'}: {t}" for t, r in sorted(bad.items(), key=lambda x: x[1])[:60])
        self.assertEqual(len(bad), 0, f"{len(bad)} texts left in English on /es/ pages:\n{lst}")


if __name__ == "__main__":
    unittest.main()
