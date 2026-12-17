"""Feeds (Phase 17 D2, /feed/, tests/test_feeds.py): the upcoming launches and the results of the last 7 days as an Atom feed and as a JSON Feed, written at build
time from the launch feed alone, in English and Spanish (the Spanish files carry Spanish title lines; the launch names stay as they are). Nothing personal:
no ZIP, no zone of a reader (an entry's time is the pad's own, with its zone, for a US pad, else the day there), no tracking address, only links back to the
launch pages. Entries are dated by the launch's own last update (`lu`) so a reader only shows what changed.

Phase 18 G2: the same feeds for one provider (/feed/provider/<key>.xml and .json, every provider in data/providers.json, its upcoming
launches; a provider with none gets a valid empty feed) and one region (/feed/region/<florida|vandenberg|starbase>.xml and .json, by
gowatch.region_of), each with its Spanish twin beside it (.es.xml, .es.json). The provider pages, the region guides and the Go watch hub
link them (`follow_line`, `head_links`); the /feed/ page lists them. Like the site feeds, the files are not in the sitemap."""
import html
import json
import pathlib
from datetime import datetime, timezone

SITE = "https://astroradar.io/"
e = html.escape
LANG = {
    "en": {"up": "Astro Radar: upcoming launches", "re": "Astro Radar: launch results", "upd": "Every rocket launch in the next 30 days, from Launch Library 2.",
           "red": "Launches of the last 7 days with their results, from Launch Library 2.", "when": "Liftoff", "res": {"success": "Success", "failure": "Failure", "partial": "Partial failure"},
           "nores": "Result not listed", "by": "by", "from": "from", "watch": "Replay"},
    "es": {"up": "Astro Radar: próximos lanzamientos", "re": "Astro Radar: resultados de lanzamientos", "upd": "Todos los lanzamientos de cohetes de los próximos 30 días, de Launch Library 2.",
           "red": "Lanzamientos de los últimos 7 días con su resultado, de Launch Library 2.", "when": "Despegue", "res": {"success": "Éxito", "failure": "Fallo", "partial": "Fallo parcial"},
           "nores": "Resultado no indicado", "by": "de", "from": "desde", "watch": "Repetición"},
}
FILES = (("up", "launches"), ("re", "results"))
ROOT = pathlib.Path(__file__).resolve().parent
# the region feeds: the file name, gowatch.region_of's key, the name in English and Spanish, the guide's path
REGIONS = (("florida", "cape", "the Space Coast, Florida", "la Space Coast, Florida", "spacecoast/"),
           ("vandenberg", "vandenberg", "Vandenberg, California", "Vandenberg, California", "vandenberg/"),
           ("starbase", "starbase", "Starbase, Texas", "Starbase, Texas", "starbase/"))
SCOPED = {
    "en": {"pt": "Astro Radar: {n} launches", "ps": "Every {n} launch in the next 30 days, from Launch Library 2.",
           "rt": "Astro Radar: launches from {n}", "rs": "Every launch from {n} in the next 30 days, from Launch Library 2."},
    "es": {"pt": "Astro Radar: lanzamientos de {n}", "ps": "Todos los lanzamientos de {n} de los próximos 30 días, de Launch Library 2.",
           "rt": "Astro Radar: lanzamientos desde {n}", "rs": "Todos los lanzamientos desde {n} en los próximos 30 días, de Launch Library 2."},
}


def providers():
    """[(key, name)] of every provider in data/providers.json, as provider_pages writes a page for"""
    d = json.loads((ROOT / "data" / "providers.json").read_text(encoding="utf-8"))
    ps = d.get("providers") if isinstance(d, dict) else d
    ps = ps.values() if isinstance(ps, dict) else ps
    return [(p["key"], p["n"]) for p in ps or [] if isinstance(p, dict) and p.get("key") and p.get("n")]


def region_key(r):
    """gowatch's region key (cape, vandenberg, starbase) to the feed's file name (florida, vandenberg, starbase)"""
    return {x[1]: x[0] for x in REGIONS}.get(r)


def head_links(scope, key, name):
    """the head links of a provider page or region guide to its own feeds (English; the Spanish twins are listed on /feed/)"""
    n = e(name)
    t = f"Astro Radar: {n} launches" if scope == "provider" else f"Astro Radar: launches from {n}"
    return (f'<link rel="alternate" type="application/atom+xml" title="{t}" href="/feed/{scope}/{e(key)}.xml">\n'
            f'<link rel="alternate" type="application/feed+json" title="{t} (JSON Feed)" href="/feed/{scope}/{e(key)}.json">\n')


def follow_line(scope, key, name):
    """the quiet line on a provider page or region guide: Follow ... in a feed reader: Atom · JSON"""
    lead = f"Follow {e(name)} launches in a feed reader:" if scope == "provider" else f"Follow launches from {e(name)} in a feed reader:"
    return (f'<p class="pcal fdl">{lead} <a class="q" href="/feed/{scope}/{e(key)}.xml">Atom</a> · '
            f'<a class="q" href="/feed/{scope}/{e(key)}.json">JSON</a></p>\n')


def _dt(s):
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(timezone.utc)
    except Exception:
        return None


def _iso(d):
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def entries(feed, kind, lang, ctx, keep=None):
    """[(id, title, url, updated, published, text)] for one kind; keep(launch) narrows it to one provider or region"""
    import launch_pages as lp
    T = LANG[lang]
    gen = _dt((feed or {}).get("generated")) or datetime.now(timezone.utc)
    out = []
    for f in (feed or {}).get("launches" if kind == "up" else "recent") or []:
        if not lp.has_page(f) or not _dt(f.get("utc")) or (keep and not keep(f)):
            continue
        when = _dt(f["utc"])
        pad = f.get("pad") or {}
        title = lp.page_title(f) if f.get("mis") or f.get("veh") else str(f["id"])
        upd = _dt(f.get("lu")) or gen
        bits = [lp.pad_when(when, f.get("tz"), at="")]
        if pad.get("n"):
            bits.append(f'{T["from"]} {pad["n"]}')
        if kind == "re":
            bits.insert(0, T["res"].get(f.get("res"), T["nores"]))
        text = f'{T["when"]}: ' + ", ".join(bits) + "."
        out.append((f["id"], title, f'{SITE}launch/{f["id"]}/' if lang == "en" else f'{SITE}es/launch/{f["id"]}/', upd, when, text, f.get("vid") if kind == "re" and lp.safe(f.get("vid")) else None))
    out.sort(key=lambda x: x[4], reverse=(kind == "re"))
    return out, gen


def _atom(items, gen, lang, kind, fn, name, title, sub, home):
    T = LANG[lang]
    x = ['<?xml version="1.0" encoding="utf-8"?>', f'<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="{lang}">',
         f'<title>{e(title)}</title>', f'<subtitle>{e(sub)}</subtitle>',
         f'<id>tag:astroradar.io,2026:feed:{name}:{lang}</id>', f'<updated>{_iso(max([i[3] for i in items] + [gen]) if items else gen)}</updated>',
         f'<link rel="self" type="application/atom+xml" href="{SITE}{fn}"/>', f'<link rel="alternate" type="text/html" href="{SITE}{home}"/>',
         '<author><name>Astro Radar</name><uri>https://astroradar.io/</uri></author>', '<rights>Launch data from Launch Library 2 (thespacedevs.com)</rights>']
    for i, title, url, upd, pub, text, vid in items:
        x.append(f'<entry><title>{e(title)}</title><id>tag:astroradar.io,2026:launch:{e(i)}:{lang}:{kind}</id><link rel="alternate" type="text/html" href="{e(url)}"/>'
                 + (f'<link rel="related" type="text/html" title="{e(T["watch"])}" href="{e(vid)}"/>' if vid else "")
                 + f'<updated>{_iso(upd)}</updated><published>{_iso(pub)}</published><summary type="text">{e(text)}</summary></entry>')
    x.append("</feed>")
    return "\n".join(x) + "\n"


def atom(feed, kind, lang, ctx):
    T = LANG[lang]
    items, gen = entries(feed, kind, lang, ctx)
    name = "launches" if kind == "up" else "results"
    fn = f"feed/{name}.xml" if lang == "en" else f"feed/{name}.es.xml"
    return fn, _atom(items, gen, lang, kind, fn, name, T[kind], T["upd" if kind == "up" else "red"], "" if lang == "en" else "es/")


def _item(i, title, url, upd, pub, text, vid, lang, kind):
    it = {"id": f"tag:astroradar.io,2026:launch:{i}:{lang}:{kind}", "url": url, "title": title, "content_text": text, "date_published": _iso(pub), "date_modified": _iso(upd),
          "tags": ["upcoming" if kind == "up" else "result"]}
    if vid:
        it["external_url"] = vid
    return it


def scoped(feed, lang, ctx, scope, key, name, keep, home):
    """the Atom and JSON Feed files of one provider or region: [(file name, text)], upcoming launches only"""
    S = SCOPED[lang]
    items, gen = entries(feed, "up", lang, ctx, keep)
    title = S["pt" if scope == "provider" else "rt"].format(n=name)
    sub = S["ps" if scope == "provider" else "rs"].format(n=name)
    home = home if lang == "en" else "es/" + home
    sfx = "" if lang == "en" else ".es"
    xfn, jfn = f"feed/{scope}/{key}{sfx}.xml", f"feed/{scope}/{key}{sfx}.json"
    js = json.dumps({"version": "https://jsonfeed.org/version/1.1", "title": title, "home_page_url": SITE + home, "feed_url": SITE + jfn, "language": lang,
                     "description": sub, "items": [_item(*it, lang, "up") for it in items]}, ensure_ascii=False, indent=1) + "\n"
    return [(xfn, _atom(items, gen, lang, "up", xfn, f"{scope}:{key}", title, sub, home)), (jfn, js)]


def scoped_all(feed, ctx):
    """every provider and region feed, English and Spanish: [(file name, text)]"""
    import gowatch
    out = []
    for lang in ("en", "es"):
        for key, name in providers():
            out += scoped(feed, lang, ctx, "provider", key, name, lambda f, k=key: f.get("prov") == k, f"provider/{key}/")
        for fk, rk, en, es, guide in REGIONS:
            out += scoped(feed, lang, ctx, "region", fk, en if lang == "en" else es, lambda f, r=rk: gowatch.region_of(f) == r, guide)
    return out


def jsonfeed(feed, lang, ctx):
    T = LANG[lang]
    items = []
    for kind in ("up", "re"):
        for it in entries(feed, kind, lang, ctx)[0]:
            items.append(_item(*it, lang, kind))
    fn = "feed/launches.json" if lang == "en" else "feed/launches.es.json"
    return fn, json.dumps({"version": "https://jsonfeed.org/version/1.1", "title": T["up"].replace("upcoming launches", "launches").replace("próximos lanzamientos", "lanzamientos"),
                           "home_page_url": SITE + ("" if lang == "en" else "es/"), "feed_url": SITE + fn, "language": lang,
                           "description": T["upd"], "items": items}, ensure_ascii=False, indent=1) + "\n"


def feeds_head():
    """the head links of the main page and every info page; the launch pages carry only the footer link (they are held to a size, tests/test_budget.py)"""
    return ('<link rel="alternate" type="application/atom+xml" title="Astro Radar: upcoming launches" href="/feed/launches.xml">\n'
            '<link rel="alternate" type="application/feed+json" title="Astro Radar: launches (JSON Feed)" href="/feed/launches.json">\n')


def page_html(ctx, page):
    body = (
        '<p class="sub">Follow the launches in a feed reader, with no account.</p>\n'
        "<ul class=\"fd\">"
        '<li><a href="/feed/launches.xml">Upcoming launches</a><small>Atom. Every launch in the next 30 days.</small></li>'
        '<li><a href="/feed/results.xml">Launch results</a><small>Atom. Launches of the last 7 days and how they ended.</small></li>'
        '<li><a href="/feed/launches.json">Launches and results</a><small>JSON Feed. The same entries in one file for apps.</small></li>'
        '<li class="fe"><span lang="es">Español:</span><a href="/feed/launches.es.xml" lang="es">Próximos lanzamientos</a><a href="/feed/results.es.xml" lang="es">Resultados</a><a href="/feed/launches.es.json" lang="es">JSON Feed</a></li></ul>\n'
        "<h2>How to use one</h2><p>Copy a feed's address into your reader (NetNewsWire, Feedly, Inoreader and most others take it as it is). "
        "Each entry links to the launch's page; a launch that moves or changes shows up again with its new time.</p>\n"
        "<h2>What is in them</h2><p>A launch's name and rocket, its liftoff time at the pad (with its zone for a US pad), the pad, and for results how it ended. "
        "Nothing about you: no ZIP code, no tracking address, no account. The data is Launch Library 2's, rebuilt with every deploy of the site; times may move before a launch.</p>\n"
        '<p>For a calendar instead, <a href="/launches.ics">subscribe to the launch calendar</a>.</p>\n'
        + scoped_list())
    return page("feed", "Feeds", "Atom and JSON feeds of every upcoming launch and the results of the last week, with no account and nothing about you.", body, ctx)


def _row(scope, key, name):
    b = f"/feed/{scope}/{e(key)}"
    return (f'<li class="fe"><b{' translate="no"' if scope == "provider" else ""}>{e(name)}</b><a href="{b}.xml">Atom</a><a href="{b}.json">JSON Feed</a>'
            f'<a href="{b}.es.xml" lang="es">Atom en español</a><a href="{b}.es.json" lang="es">JSON en español</a></li>')


def scoped_list():
    """the /feed/ page's lists of the provider and region feeds"""
    return ('<h2 id="places">By place</h2><p>Upcoming launches from one place people drive to.</p><ul class="fd">'
            + "".join(_row("region", fk, en[0].upper() + en[1:]) for fk, _, en, _, _ in REGIONS) + "</ul>\n"
            + '<details class="fold" id="providers"><summary><h2>By launch provider</h2></summary><p>Upcoming launches of one provider. A provider with nothing listed has an empty feed until it does.</p><ul class="fd">'
            + "".join(_row("provider", k, n) for k, n in providers()) + "</ul></details>\n")


CSS = ".fd{list-style:none;margin:0 0 var(--s3);padding:0}.fd li{padding:var(--s2) 0;display:grid;gap:2px}.fd small{color:var(--fg-2);font-size:var(--t-xs)}.fd a{display:inline-flex;align-items:center;min-height:44px;justify-self:start}.fd .fe{display:flex;flex-wrap:wrap;gap:0 var(--s3);align-items:center}\n"


def write_all(dist, ctx, page, feed):
    (dist / "feed").mkdir(parents=True, exist_ok=True)
    (dist / "feed" / "index.html").write_text(page_html(ctx, page), encoding="utf-8")
    urls = [SITE + "feed/"]
    for lang in ("en", "es"):
        for kind, _ in FILES:
            fn, txt = atom(feed, kind, lang, ctx)
            (dist / fn).write_text(txt, encoding="utf-8")
        fn, txt = jsonfeed(feed, lang, ctx)
        (dist / fn).write_text(txt, encoding="utf-8")
    for d in ("provider", "region"):   # Phase 18 G2: one provider's or region's launches; files, so not in the sitemap (as the site feeds)
        (dist / "feed" / d).mkdir(parents=True, exist_ok=True)
    for fn, txt in scoped_all(feed, ctx):
        (dist / fn).write_text(txt, encoding="utf-8")
    return urls
