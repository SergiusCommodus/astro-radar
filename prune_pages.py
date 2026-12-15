"""Thin page prune (Phase 16 A1, docs/PAGE_AUDIT.md): the pages a build writes that hold nothing the site's other pages do not hold stay on the site
(a link someone shared must keep working) but ask search engines not to index them, and leave the sitemap and the hreflang pairs.

Run by build.py after the Spanish twins are written and before the search index is made. It reads only the built pages, so the same rules hold for a
mock feed and the live one:

  archive launch   archive/<date>-<name>/   six facts the month page lists too                       -> noindex
  rocket           rocket/<slug>/           no flight in the feed, no Launch Library description    -> noindex
  pad              pad/<slug>/              under two launches and no places to watch               -> noindex
  flashcards       academy/flashcards/      a script that plays the glossary; its words are hidden  -> noindex
  teachers sheet   teachers/<course>/       a printable copy of the lessons, which are on their own pages -> noindex
  calendar files   calendar/*.ics           not pages: left out of the sitemap
  Spanish twin     es/<page>/               noindex when its English page is, or when over 40 percent of its text is
                                            English the source wrote (lang="en"): a twin that is mostly English is not a translation

A page that is noindex is not listed in hreflang pairs (its own, its twin's, and the sitemap's). The pages stay in the site's own search (data-thin).
"""
import html as _html
import re
from pathlib import Path

SITE = "https://astroradar.io/"
EN_SHARE = 0.4  # a Spanish twin whose text is more than this share English the source wrote is not indexed
THIN = '<meta name="robots" content="noindex,follow" data-thin>\n'
HREFLANG = re.compile(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?')


def english_reason(rel, t):
    """why an English page is thin (None when it is kept); rel is its path under dist, ending with /"""
    if re.fullmatch(r"archive/(?!\d{4}-\d{2}/)[^/]+/", rel):
        return "archive launch: its facts are on the month page"
    if re.fullmatch(r"rocket/[^/]+/", rel):
        if not any(x in t for x in ("<h2>About ", "<h2>Flown in the last 7 days</h2>")) and "launches are listed in the next 30 days right now" in t:
            return "rocket with no flight in the feed and no description"
        return None
    if re.fullmatch(r"pad/[^/]+/", rel):
        rows = re.search(r'<ul class="fl">(.*?)</ul>', t, re.S)
        if (len(re.findall(r"<li>", rows.group(1))) if rows else 0) < 2 and "<h2>Where to watch</h2>" not in t:
            return "pad with one launch and no places to watch"
        return None
    if re.fullmatch(r"teachers/[^/]+/", rel):
        return "a printable copy of the course's lessons, which have their own pages"
    if rel == "academy/flashcards/":
        return "a script page: its words are hidden"
    return None


def english_share(t):
    """the share of a page's main text that sits in an element marked lang="en" (text a source wrote in English)"""
    m = re.search(r"<main.*?</main>", t, re.S)
    body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", m.group(0) if m else t, flags=re.S)
    whole = len(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip())
    en = 0
    for mm in re.finditer(r'<(p|li|span|a|div|h\d|summary|td)\b[^>]*\blang="en"[^>]*>(.*?)</\1>', body, re.S):
        en += len(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", _html.unescape(mm.group(2)))).strip())
    return (en / whole) if whole else 0.0


def _mark(path):
    t = path.read_text(encoding="utf-8")
    if "data-thin" in t:
        return
    t = HREFLANG.sub("", t)
    t = t.replace("</head>", THIN + "</head>", 1)
    path.write_text(t, encoding="utf-8")


def _unpair(path):
    t = path.read_text(encoding="utf-8")
    u = HREFLANG.sub("", t)
    if u != t:
        path.write_text(u, encoding="utf-8")


def apply(dist):
    """mark the thin pages and take them (and the calendar files) out of the sitemap; returns {"en": {rel: reason}, "es": {rel: reason}, "ics": n}"""
    dist = Path(dist)
    en, es = {}, {}
    for p in sorted(dist.rglob("index.html")):
        rel = p.parent.relative_to(dist).as_posix() + "/"
        if rel.startswith("es/") or rel == "./":
            continue
        t = p.read_text(encoding="utf-8")
        if re.search(r'<meta name="robots" content="[^"]*noindex', t):
            continue
        why = english_reason(rel, t)
        if why:
            en[rel] = why
        twin = dist / "es" / rel / "index.html"
        if twin.exists() and not why:
            sh = english_share(twin.read_text(encoding="utf-8"))
            if sh > EN_SHARE:
                es[rel] = f"Spanish twin with {round(sh * 100)} percent of its text in English"
    for rel in en:
        _mark(dist / rel / "index.html")
        tw = dist / "es" / rel / "index.html"
        if tw.exists():
            _mark(tw)
    for rel in es:
        _mark(dist / "es" / rel / "index.html")
        _unpair(dist / rel / "index.html")
    # the sitemap: no thin page, no pair that names one, no calendar file
    sm = dist / "sitemap.xml"
    ics = 0
    if sm.exists():
        x = sm.read_text(encoding="utf-8")
        gone = {SITE + r for r in en} | {SITE + "es/" + r for r in en} | {SITE + "es/" + r for r in es}
        out = []
        for b in re.findall(r"<url>.*?</url>", x, re.S):
            loc = re.search(r"<loc>(.*?)</loc>", b).group(1)
            if loc in gone:
                continue
            if loc.endswith(".ics"):
                ics += 1
                continue
            if any(f'href="{g}"' in b for g in gone):
                b = re.sub(r"<xhtml:link [^>]*/>", "", b)
            out.append(b)
        head = x.split("<url>", 1)[0]
        sm.write_text(head + "\n".join(out) + "\n</urlset>\n", encoding="utf-8")
    return {"en": en, "es": es, "ics": ics}


if __name__ == "__main__":
    import sys
    r = apply(sys.argv[1] if len(sys.argv) > 1 else "dist")
    print(f"prune: {len(r['en'])} English pages and {len(r['es'])} Spanish twins noindex, {r['ics']} calendar files out of the sitemap")
