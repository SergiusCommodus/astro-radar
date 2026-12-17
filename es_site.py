"""The Spanish site (/es/): every page of the English build gets a Spanish twin, written after the English build from its HTML.

How it works (docs/ESPANOL.md):
- The words are in data/es/*.json: "exact" (a whole text, English to Spanish), "patterns" (a regular expression over a whole text with
  named parts, and its Spanish with those parts; a part named dir, month, day, ... goes through the "words" table of that name) and
  "words". The same file drives the build (static text, here) and the browser (src/es.js, for the text the scripts write).
- Text is translated whole, one text node at a time, never word by word. A text that matches nothing stays as it is; the test
  (tests/test_espanol.py, and tests/espanol.cjs in a browser) fails on any visible text left in English on an /es/ page, except names
  (rocket, mission, pad, provider and place names, marked translate="no" or found in the feed) and text the site shows as it came from
  its source in English (Launch Library's mission descriptions, the news headlines), which carry lang="en".
- Links inside the site go to the Spanish twin; each page links its twin both ways with hreflang (en, es, x-default English), and the
  sitemap lists both. The quiet EN/ES switch is in the More menu and the footer.
"""
import json
import re
import shutil
from pathlib import Path

HERE = Path(__file__).parent
SITE = "https://astroradar.io/"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
TOKEN = re.compile(r"(<!--.*?-->|<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|<[^>]+>)", re.S | re.I)
ATTRS = ("title", "alt", "aria-label", "placeholder", "data-label")
META = ("description", "og:title", "og:description", "og:image:alt", "twitter:title", "twitter:description", "twitter:image:alt")


class Dict:
    def __init__(self, path=HERE / "data" / "es"):
        # data/es/*.json, merged in name order (one file per part of the site, so each stays readable)
        d = {"exact": {}, "patterns": [], "words": {}}
        static = {}
        for f in sorted(Path(path).glob("*.json")):
            x = json.loads(f.read_text(encoding="utf-8"))
            d["exact"].update(x.get("exact", {}))
            static.update(x.get("static", {}))  # page text the build translates but no script writes: left out of es.js
            d["patterns"] += x.get("patterns", [])
            for k, v in x.get("words", {}).items():
                d["words"].setdefault(k, {}).update(v)
        self.exact = {norm(k): v for k, v in {**d.get("exact", {}), **static}.items()}
        self.words = {k: {norm(a): b for a, b in v.items()} for k, v in d.get("words", {}).items()}
        self.pats = [(re.compile("^" + p + "$", re.S), t) for p, t in d.get("patterns", [])]
        self.raw = d
        self.missing = {}

    def part(self, name, val):
        base = re.sub(r"\d+$", "", name)
        if base in self.words:
            return self.words[base].get(norm(val), val)
        if base == "t":                       # a nested text: translated whole
            return self.tr(val, note=False) or val
        if base == "time":                    # 6:08 AM: the Spanish clock
            return ampm(val)
        return val

    def tr(self, s, note=True):
        """the Spanish for a whole text, or None"""
        k = norm(s)
        if not k:
            return None
        if k in self.exact:
            return self.exact[k]
        for rx, t in self.pats:
            m = rx.match(k)
            if m:
                g = {n: self.part(n, v) for n, v in m.groupdict().items() if v is not None}
                return re.sub(r"\{(\w+)\}", lambda x: g.get(x.group(1), ""), t)
        if note:
            self.missing[k] = self.missing.get(k, 0) + 1
        return None


def ampm(s):
    return re.sub(r"\s*\b(AM|PM|a\.m\.|p\.m\.)", lambda m: " a. m." if m.group(1)[0] in "Aa" else " p. m.", s)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def keep_ws(src, new):
    a = re.match(r"^\s*", src).group(0)
    b = re.search(r"\s*$", src).group(0)
    return a + new + b


def unesc(s):
    return s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&#39;", "'").replace("&#x27;", "'").replace("&nbsp;", " ").replace("&rsquo;", "’").replace("&middot;", "·")


def esc(s, attr=False):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return s.replace('"', "&quot;") if attr else s


def needs(s):
    """text worth translating: has letters, is not only a number, a time or a code"""
    return bool(re.search(r"[A-Za-z]{2}", s))


# ------------------------------------------------------------------------------------------------ the pages
SKIP = {"artifact.html", "404.html", "offline.html"}


def pages_of(dist):
    """every page the English build wrote, as its path under the site root ('' for the main page, 'about/', 'launch/x/')"""
    out = []
    for f in sorted(dist.rglob("index.html")):
        rel = f.parent.relative_to(dist).as_posix()
        if rel == "es" or rel.startswith("es/") or rel in ("embed", "review"):   # the embedded countdown chooses its language by ?lang=es; /review/ is George's private list (review_page.py)
            continue
        out.append("" if rel == "." else rel + "/")
    return out


def attr_get(tag, name):
    m = re.search(r'\s' + re.escape(name) + r'(?:="([^"]*)"|(?=[\s/>]))', tag)
    return (m.group(1) or "") if m else None


def attr_set(tag, name, val):
    if attr_get(tag, name) is None or not re.search(r'\s' + re.escape(name) + '="', tag):
        if attr_get(tag, name) is not None:          # a bare attribute: give it the value
            return re.sub(r'(\s' + re.escape(name) + r')(?=[\s/>])', lambda m: f'{m.group(1)}="{val}"', tag, count=1)
        return re.sub(r"\s*(/?>)$", lambda m: f' {name}="{val}"' + m.group(1), tag, count=1)
    return re.sub(r'(\s' + re.escape(name) + r'=")[^"]*(")', lambda m: m.group(1) + val + m.group(2), tag, count=1)


def link_es(href, rel, pages, main):
    """a link on a Spanish page: to the Spanish twin when it goes to a page of the site, else to the shared file"""
    if not href or href.startswith(("#", "http:", "https:", "mailto:", "webcal:", "data:", "javascript:", "blob:")):
        return href
    path, sep, frag = href.partition("#")
    path, q, query = path.partition("?")
    if path.startswith("/"):
        p = path[1:]
        if p in pages or (p + "/") in pages:
            return "/es/" + p + (q + query) + (sep + frag)
        return href
    # relative: only the main page has them (it works from a sub path); pages stay relative (/es/about/), files go up to the root
    if main:
        p = "" if path in ("./", ".") else path
        if p in pages or (p + "/") in pages:
            return href
        return "../" + href
    # a file beside an English page (launch.ics, share.jpg): the one file, from its English place
    return "/" + rel + href


def alt_links(rel):
    en, es = SITE + rel, SITE + "es/" + rel
    return (f'<link rel="alternate" hreflang="en" href="{en}">\n<link rel="alternate" hreflang="es" href="{es}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{en}">\n')


def to_es(html, rel, D, pages):
    """the Spanish twin of one English page"""
    main = rel == ""
    out, stack, tabs = [], [], []   # tabs: beside stack, true for the phone tab bar (short words, the "tab" table); stack: (tag, skip) for open elements; skip is true under lang="en" or translate="no"

    def skipping():
        return any(s for _, s in stack)
    for part in TOKEN.split(html):
        if not part:
            continue
        if part.startswith("<!--"):
            out.append(part)
            continue
        if part.startswith("<"):
            low = part[:9].lower()
            if low.startswith("<script"):
                if 'type="application/ld+json"' in part:
                    part = ld_es(part, D)
                elif main and attr_get(part.split(">")[0] + ">", "src"):
                    v = attr_get(part.split(">")[0] + ">", "src")
                    if not v.startswith(("/", "http")):
                        part = part.replace(f'src="{v}"', f'src="../{v}"', 1)
                out.append(part)
                continue
            if low.startswith("<style"):
                out.append(re.sub(r"url\((fonts|icons)/", r"url(../\1/", part) if main else part)
                continue
            if part.startswith("</"):
                m = re.match(r"</\s*([a-zA-Z0-9]+)", part)
                name = m.group(1).lower() if m else ""
                for i in range(len(stack) - 1, -1, -1):
                    if stack[i][0] == name:
                        del stack[i:]
                        del tabs[i:]
                        break
                out.append(part)
                continue
            m = re.match(r"<\s*([a-zA-Z0-9]+)", part)
            name = m.group(1).lower() if m else ""
            tag = part
            if name == "html":
                tag = attr_set(tag, "lang", "es")
                if main:
                    tag = attr_set(tag, "data-root", "../")
            if not skipping() and attr_get(tag, "translate") != "no" and attr_get(tag, "lang") != "en":
                for a in ATTRS:
                    v = attr_get(tag, a)
                    if v and needs(v):
                        t = D.tr(unesc(v))
                        if t is not None:
                            tag = attr_set(tag, a, esc(t, True))
            if name == "meta":
                k = attr_get(tag, "name") or attr_get(tag, "property")
                if k in META:
                    t = D.tr(unesc(attr_get(tag, "content") or ""))
                    if t is not None:
                        tag = attr_set(tag, "content", esc(t, True))
                if k == "og:url":
                    tag = attr_set(tag, "content", SITE + "es/" + rel)
                if (attr_get(tag, "http-equiv") or "").lower() == "refresh":     # a moved page: to the Spanish twin of where it moved
                    tag = re.sub(r'url=/(?!es/)', 'url=/es/', tag, count=1)
            if name == "link" and attr_get(tag, "rel") == "canonical":
                h = attr_get(tag, "href") or ""
                tag = attr_set(tag, "href", SITE + "es/" + (h[len(SITE):] if h.startswith(SITE) else rel))
            elif name == "link" and attr_get(tag, "hreflang"):
                pass
            elif name in ("a", "link", "area"):
                h = attr_get(tag, "href")
                if h is not None:
                    tag = attr_set(tag, "href", link_es(h, rel, pages, main))
            if name in ("img", "source") and main:
                for a in ("src", "srcset"):
                    v = attr_get(tag, a)
                    if v and not v.startswith(("/", "http", "data:", "blob:")):
                        tag = attr_set(tag, a, ", ".join("../" + x.strip() for x in v.split(",")) if a == "srcset" else "../" + v)
            if name == "a" and attr_get(tag, "data-lang") is not None:
                tag = attr_set(attr_set(attr_set(tag, "href", "/" + rel), "hreflang", "en"), "lang", "en")
            if name not in VOID and not part.endswith("/>"):
                stack.append((name, attr_get(tag, "lang") == "en" or attr_get(tag, "translate") == "no"))
                tabs.append("tabbar" in (attr_get(tag, "class") or "").split() or (bool(tabs) and tabs[-1]))
            out.append(tag)
            continue
        # text
        if out and out[-1].startswith("<a ") and "data-lang" in out[-1]:
            out.append(part.replace("Español", "English"))
            continue
        if not skipping() and needs(part):
            t = D.words.get("tab", {}).get(norm(unesc(part))) if tabs and tabs[-1] else None
            t = t if t is not None else D.tr(unesc(part))
            if t is not None:
                part = keep_ws(part, esc(t))
        out.append(part)
    h = "".join(out)
    # the head: the twins both ways, and the script that translates what the page's scripts write (deferred, before theirs, so it runs first)
    if 'hreflang="es"' not in h.split("</head>")[0]:
        h = h.replace("</title>\n", "</title>\n" + alt_links(rel), 1) if "</title>\n" in h else h.replace("</head>", alt_links(rel) + "</head>", 1)
    first = h.find("<script src=")
    tag = '<script src="' + ("../" if main else "/") + 'es.js" defer></script>\n'
    hd = h.find("</head>")
    return h[:hd] + tag + h[hd:]


def ld_es(part, D):
    """structured data: descriptions in Spanish, names as they are, the page's own address the Spanish one"""
    m = re.match(r"(<script[^>]*>)(.*)(</script>)$", part, re.S)
    try:
        j = json.loads(m.group(2))
    except Exception:
        return part

    def walk(o):
        if isinstance(o, dict):
            for k, v in list(o.items()):
                if k == "description" and isinstance(v, str):
                    t = D.tr(v)
                    if t is not None:
                        o[k] = t
                elif k in ("url", "item") and isinstance(v, str) and v.startswith(SITE) and not v.startswith(SITE + "es/") and not re.search(r"\.(jpg|png|ics|json)$", v):
                    o[k] = SITE + "es/" + v[len(SITE):]
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(j)
    return m.group(1) + json.dumps(j, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + m.group(3)


def en_alts(html, rel):
    """the English page links its Spanish twin (hreflang), and its switch points there"""
    if 'hreflang="es"' not in html.split("</head>")[0]:
        html = html.replace("</title>\n", "</title>\n" + alt_links(rel), 1) if "</title>\n" in html else html.replace("</head>", alt_links(rel) + "</head>", 1)
    return re.sub(r'(<a class="lang" data-lang href=")[^"]*(")', lambda m: m.group(1) + "/es/" + rel + m.group(2), html)


def build(dist, D=None, log=print):
    """writes dist/es/ from the English pages, links the English pages to theirs, adds both to the sitemap; returns the missing texts"""
    D = D or Dict()
    pages = set(pages_of(dist))
    shutil.rmtree(dist / "es", ignore_errors=True)  # a page the English site no longer has loses its twin too
    for rel in sorted(pages):
        src = dist / rel / "index.html" if rel else dist / "index.html"
        h = src.read_text(encoding="utf-8")
        dst = dist / "es" / rel / "index.html"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(to_es(h, rel, D, pages), encoding="utf-8")
        src.write_text(en_alts(h, rel), encoding="utf-8")
    sitemap(dist, pages)
    write_js(dist, D)
    log(f"es: {len(pages)} pages, {len(D.missing)} texts with no Spanish")
    return D.missing


def sitemap(dist, pages):
    sm = dist / "sitemap.xml"
    if not sm.exists():
        return
    x = sm.read_text(encoding="utf-8")
    if "xmlns:xhtml" not in x:
        x = x.replace('xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"', 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml"', 1)

    def alts(rel):
        return (f'<xhtml:link rel="alternate" hreflang="en" href="{SITE}{rel}"/><xhtml:link rel="alternate" hreflang="es" href="{SITE}es/{rel}"/>'
                f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{rel}"/>')
    head = x.split("<url>", 1)[0]
    new = []
    for b in re.findall(r"<url>.*?</url>", x, re.S):
        loc = re.search(r"<loc>(.*?)</loc>", b).group(1)
        rel = loc[len(SITE):] if loc.startswith(SITE) else None
        if rel is None or rel not in pages or "xhtml:link" in b:
            new.append(b)
            continue
        new.append(b.replace("</loc>", "</loc>" + alts(rel), 1))
        new.append(b.replace(f"<loc>{loc}</loc>", f"<loc>{SITE}es/{rel}</loc>" + alts(rel), 1))
    sm.write_text(head + "\n".join(new) + "\n</urlset>\n", encoding="utf-8")


def run_time(exact):
    """the whole texts a page script may write: the build has already put every page's own text into Spanish, so the browser needs only
    the texts written in the scripts (src/*.js) and the short labels they put together; the long static prose stays out of es.js"""
    src = "\n".join(f.read_text(encoding="utf-8") for f in sorted((HERE / "src").glob("*.js")) if f.name != "es.js")
    src = norm(src.replace("\\'", "'").replace('\\"', '"'))
    return {k: v for k, v in exact.items() if k != v and (len(k) <= 40 or norm(k) in src)}  # a name that stays as it is needs no entry in the browser


def run_time_patterns(pats):
    """the patterns a page script may need: those whose longest fixed words appear in a script (the rest only matched the build's text)"""
    src = "\n".join(f.read_text(encoding="utf-8") for f in sorted((HERE / "src").glob("*.js")) if f.name != "es.js")
    src = norm(src.replace("\\'", "'").replace('\\"', '"'))
    out = []
    for p, t in pats:
        lit = re.sub(r"\(\?P<\w+>|\\[dswbDSWB]|\\.|[()\[\]{}*+?^$]", "|", p)
        runs = sorted((r.strip() for r in re.split(r"[|\d]", lit)), key=len, reverse=True)
        if not runs or len(runs[0]) < 8 or any(r in src for r in runs if len(r) >= 6):
            out.append([p, t])
    return out


def write_js(dist, D):
    """src/es.js with the words in it: the browser side of the same table"""
    js = (HERE / "src" / "es.js").read_text(encoding="utf-8")
    data = json.dumps({"exact": run_time(D.raw.get("exact", {})), "patterns": run_time_patterns(D.raw.get("patterns", [])), "words": D.raw.get("words", {})},
                      ensure_ascii=False, separators=(",", ":"))
    js = js.replace("__PAGES__", json.dumps(sorted({p.split("/")[0] for p in pages_of(dist) if p})))
    (dist / "es.js").write_text(js.replace("__ES__", data.replace("</", "<\\/")), encoding="utf-8")


def check(dist, D=None, only=None):
    """the missing texts without writing anything (several people can run it at once): only, a list of page prefixes"""
    D = D or Dict()
    pages = set(pages_of(dist))
    for rel in sorted(pages):
        if only and not any(rel.startswith(o) or (o in ("/", "home") and rel == "") for o in only):
            continue
        src = dist / rel / "index.html" if rel else dist / "index.html"
        to_es(src.read_text(encoding="utf-8"), rel, D, pages)
    return D.missing


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    if "--tr" in a:                       # python es_site.py --tr "Some text": its Spanish, or None
        print(Dict().tr(a[a.index("--tr") + 1], note=False))
        sys.exit(0)
    if "--check" in a:                    # python es_site.py dist --check [--pages launch/,guide/,home]: read only
        only = a[a.index("--pages") + 1].split(",") if "--pages" in a else None
        miss = check(Path(a[0]), only=only)
        for k, n in sorted(miss.items(), key=lambda x: -x[1]):
            print(n, k)
        print(f"{len(miss)} texts with no Spanish", file=sys.stderr)
        sys.exit(0)
    miss = build(Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "dist"))
    if "--missing" in sys.argv:
        for k, n in sorted(miss.items(), key=lambda x: -x[1]):
            print(n, k)
