"""Rocket pages: /rocket/ (every active rocket in data/rockets.json, those flying in the next 30 days first) and /rocket/<slug>/ (one rocket: its
specs, its flight record, Launch Library's description, its next launches and recent flights in the feed). Written by launch_pages.build_pages
on launch.css with no inline script. The specs and counts come only from Launch Library 2's own record (data/rockets.json, made by
scripts/fetch_rockets.py, with its date said on the page); the launches come from the feed. Nothing is estimated or added: a spec Launch Library
does not give is left out. Launch pages link their rocket (`vehicle_html`) and provider pages list theirs (`by_provider`). No hyphens in copy."""
import html
import json
import re
from datetime import datetime
from pathlib import Path

SITE = "https://astroradar.io/"
HERE = Path(__file__).resolve().parent
_DATA = None


def data():
    """data/rockets.json as {"fetched", "rockets": [...]} with one record per rocket name (the one with the most flights when a name repeats)
    and its slug; empty when the file is missing, so a build without it simply writes no rocket pages."""
    global _DATA
    if _DATA is not None:
        return _DATA
    p = HERE / "data" / "rockets.json"
    if not p.exists():
        _DATA = {"fetched": None, "rockets": [], "by_key": {}}
        return _DATA
    raw = json.loads(p.read_text(encoding="utf-8"))
    best = {}
    for r in raw.get("rockets") or []:
        k = key(r["name"])
        o = best.get(k)
        if o is None or (r.get("total") or 0, r.get("pending") or 0, -(r.get("id") or 0)) > (o.get("total") or 0, o.get("pending") or 0, -(o.get("id") or 0)):
            best[k] = r
    rockets, used = [], set()
    for r in sorted(best.values(), key=lambda r: (-(r.get("total") or 0), r["name"])):
        s = slug_of(r["name"])
        if not s or s in used:
            s = f"{s or 'rocket'}-{r.get('id')}"
        used.add(s)
        rockets.append({**r, "slug": s})
    _DATA = {"fetched": raw.get("fetched"), "rockets": rockets, "by_key": {key(r["name"]): r for r in rockets}}
    return _DATA


def key(name):
    """how a rocket's name is compared: the feed's vehicle names have no hyphens (Proton M), Launch Library's do (Proton-M)"""
    return re.sub(r"\s+", " ", re.sub(r"\s*-\s*", " ", name or "")).strip().lower()


def slug_of(name):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", re.sub(r"\(([^)]*)\)", r"\1", (name or "").lower()))).strip("-")


def find(veh):
    """the rocket record for a feed vehicle name, or None"""
    return data()["by_key"].get(key(veh))


def vehicle_html(veh):
    """the Vehicle fact on a launch page: linked to its rocket page when there is one"""
    e = html.escape
    r = find(veh)
    return f'<a href="/rocket/{r["slug"]}/">{e(veh)}</a>' if r else e(veh)


LESSONS = {  # rocket page slug -> the Academy lessons that teach about it (all exist, checked by tests/test_rocket_pages.py)
    "falcon-9": ("spacex-rockets", "spacex-reuse"), "falcon-heavy": ("spacex-rockets",), "starship": ("spacex-rockets", "spacex-starship"),
    "space-launch-system-sls": ("heavy-lifters", "moon-ships", "moon-flight"), "sls": ("heavy-lifters", "moon-ships", "moon-flight"), "new-glenn": ("heavy-lifters",), "vulcan": ("heavy-lifters",),
    "electron": ("small-and-european",), "ariane-6": ("small-and-european",), "ariane-62": ("small-and-european",), "ariane-64": ("small-and-european",),
    "saturn-v": ("history-saturn",), "space-shuttle": ("history-shuttle",),
}


def add_feed_only(feed, providers):
    """Every vehicle in the feed gets a page, even one Launch Library's record has no entry for (a new rocket): such a page says only what the feed says
    (its provider, launches, pads), no specs. Called before the launch pages are written, so their Vehicle link finds it."""
    d = data()
    by_key = {p.get("key"): p for p in providers if isinstance(p, dict)}
    seen = set()
    for f in (feed.get("launches") or []) + (feed.get("recent") or []):
        v = f.get("veh") if isinstance(f, dict) else None
        if not v or find(v) or key(v) in seen:
            continue
        seen.add(key(v))
        alias = next((x for x in d["rockets"] if key(x["name"]).endswith(" " + key(v))), None)  # the feed says Rocket 4, Launch Library Astra Rocket 4
        if alias:
            d["by_key"][key(v)] = alias
            continue
        pv = by_key.get(f.get("prov")) or {}
        r = {"name": v, "slug": slug_of(v), "feed_only": True, "mf": pv.get("n") or "", "pkey": pv.get("key")}
        if any(x["slug"] == r["slug"] for x in d["rockets"]):
            continue
        d["rockets"].append(r)
        d["by_key"][key(v)] = r


def provider_of(r, providers):
    """the providers.json entry whose match names include this rocket's manufacturer, or None"""
    if r.get("pkey"):
        return next((p for p in providers if isinstance(p, dict) and p.get("key") == r["pkey"]), None)
    mf = (r.get("mf") or "").lower()
    if not mf:
        return None
    for p in providers:
        if isinstance(p, dict) and any(m and m in mf for m in p.get("match") or []):
            return p
    return None


def by_provider(p):
    """the rockets of one provider (providers.json entry): [(name, slug)], most flown first"""
    out = []
    for r in data()["rockets"]:
        q = provider_of(r, [p])
        if q is not None:
            out.append((r["name"], r["slug"]))
    return out


def _ft(m):
    return f"{m:g} m ({m * 3.28084:.0f} ft)" if m >= 10 else f"{m:g} m ({m * 3.28084:.1f} ft)"


def _lb(kg):
    return f"{kg:,.0f} kg ({kg * 2.20462:,.0f} lb)"


def _facts(r, prov):
    e = html.escape
    rows = []
    if r.get("mf"):
        rows.append(("Manufacturer", f'<a href="/provider/{e(prov["key"])}/" lang="en">{e(r["mf"])}</a>' if prov else f'<span lang="en">{e(r["mf"])}</span>'))
    if r.get("maiden"):
        rows.append(("First flight", e(r["maiden"][:4])))
    if r.get("length"):
        rows.append(("Height", e(_ft(r["length"]))))
    if r.get("diameter"):
        rows.append(("Diameter", e(_ft(r["diameter"]))))
    if r.get("stages"):
        rows.append(("Stages", str(int(r["stages"]))))
    if r.get("mass"):
        rows.append(("Liftoff mass", f"{r['mass']:,.0f} t"))
    if r.get("thrust"):
        rows.append(("Liftoff thrust", f"{r['thrust']:,.0f} kN"))
    if r.get("leo"):
        rows.append(("To low Earth orbit", e(_lb(r["leo"]))))
    if r.get("gto"):
        rows.append(("To geostationary transfer", e(_lb(r["gto"]))))
    if r.get("reusable") is not None:
        rows.append(("Reusable", "Yes" if r["reusable"] else "No"))
    return rows


def _record(r):
    rows = []
    if r.get("total") is not None:
        rows.append(("Launches", f"{int(r['total']):,}"))
    if r.get("ok") is not None:
        rows.append(("Successful", f"{int(r['ok']):,}"))
    if r.get("fail") is not None:
        rows.append(("Failed", f"{int(r['fail']):,}"))
    if r.get("pending") is not None:
        rows.append(("Still to come", f"{int(r['pending']):,}"))
    if r.get("land_try"):
        rows.append(("Booster landings", f"{int(r.get('land_ok') or 0):,} of {int(r['land_try']):,}"))
    return rows


def _dl(rows):
    return '<dl class="facts">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows) + "</dl>"


def _flights(feed, r):
    """(upcoming, recent) in the feed for this rocket, each (launch, time)"""
    import provider_pages as pp
    up, past = [], []
    for kind, items in (("up", feed.get("launches") or []), ("past", feed.get("recent") or [])):
        for f in items:
            if not isinstance(f, dict) or key(f.get("veh")) != key(r["name"]) or not (f.get("id") and f.get("mis")):
                continue
            when = pp._when(f)
            if when is not None:
                (up if kind == "up" else past).append((f, when))
    up.sort(key=lambda x: x[1])
    past.sort(key=lambda x: x[1], reverse=True)
    return up, past


def rocket_page(r, feed, ctx, page, providers):
    import provider_pages as pp
    e = html.escape
    prov = provider_of(r, providers)
    up, past = _flights(feed, r)
    n = r["name"]
    body = ""
    if r.get("full") and key(r["full"]) != key(n):
        body += f'<p class="sub">{e(r["full"])}</p>\n'
    body += "<h2>Next launches</h2>\n" + (pp._rows(up, ctx, "up") if up else f"<p>No {e(n)} launches are listed in the next 30 days right now.</p>") + "\n"
    facts = _facts(r, prov)
    if facts:
        body += "<h2>At a glance</h2>\n" + _dl(facts) + "\n"
    elif prov:
        body += f'<h2>At a glance</h2>\n<p>Flown by <a href="/provider/{e(prov["key"])}/">{e(prov["n"])}</a>. Launch Library has no record of its size or payload yet, so none is shown.</p>\n'
    pads = {}
    for f, _w in up + past:
        pn = (f.get("pad") or {}).get("n")
        if pn:
            pads[pn] = pads.get(pn, 0) + 1
    if pads:
        import calendar_feeds
        body += "<h2>Where it flies</h2>\n<ul class=\"ul\">" + "".join(
            (f'<li><span class="t"><a href="/pad/{e(calendar_feeds.pad_slug(next(f["pad"] for f, _ in up + past if f["pad"].get("n") == pn)))}/">{e(pn)}</a>'
             if any((f.get("pad") or {}).get("n") == pn for f, _ in up) else f'<li><span class="t">{e(pn)}')   # a pad page exists only for a pad with a launch still to come (gowatch.pad_pages)
            + f'<span>{c} in the feed</span></span></li>' for pn, c in sorted(pads.items(), key=lambda x: -x[1])) + "</ul>\n"
    ls = [(sl, next((l for l in __import__("academy_lessons").ALL if l["slug"] == sl), None)) for sl in next((v for k, v in LESSONS.items() if r["slug"] == k or r["slug"].startswith(k + "-")), ())]
    ls = [(sl, l) for sl, l in ls if l]
    if ls:
        body += "<h2>Learn about it</h2>\n<ul class=\"ul\">" + "".join(f'<li><span class="t"><a href="/academy/{e(sl)}/">{e(l["title"])}</a><span>Astro Academy lesson</span></span></li>' for sl, l in ls) + "</ul>\n"
    rec = _record(r)
    if rec:
        body += "<h2>Flight record</h2>\n" + _dl(rec) + "\n"
    if r.get("desc"):
        body += f'<h2>About {e(n)}</h2>\n<p lang="en">{e(r["desc"])}</p>\n<p class="muted">The description is Launch Library 2\'s.</p>\n'
    if past:
        body += "<h2>Flown in the last 7 days</h2>\n" + pp._rows(past, ctx, "past") + "\n"
    links = []
    for k, label in (("info", "More about this rocket"), ("wiki", "Wikipedia")):
        if r.get(k):
            host = re.sub(r"^https://(www\.)?", "", r[k]).split("/")[0]
            links.append(f'<a class="q" href="{e(r[k])}" target="_blank" rel="noopener">{label}<small>{e(host)}</small></a>')
    if not r.get("feed_only"):
        links.append(f'<a class="q" href="/compare/?r={e(r["slug"])}">Compare with other rockets</a>')
    if links:
        body += '<p class="alt">' + "".join(links) + "</p>\n"
    fetched = (data()["fetched"] or "")[:10]
    src = ("<span>Launch times and pads here are from the launch feed (Launch Library 2); it has no specs for this rocket yet.</span> " if r.get("feed_only") else
           f"Specs and flight counts are from Launch Library 2 (The Space Devs), fetched {e(fetched)}; counts change after every launch. ")
    import checked
    body += (f'<p class="muted">{src.rstrip()}</p>\n' + checked.line("Launch Library 2", ctx["generated_html"]) +
             '<p class="muted">Astro Radar is independent and is not affiliated with or endorsed by any '
             "rocket maker or launch provider. <a href=\"/rocket/\">All rockets</a>.</p>\n")
    count = len(up)
    if r.get("feed_only"):
        desc = f"{n}: its launches and pads in the next 30 days, from the launch feed" if count else f"{n}: launches and pads from the launch feed."
        return page("rocket/" + r["slug"], n, desc, body, ctx, script=True, here="providers")
    desc = (f"{n}: height, liftoff mass, payload, flight record and its {count} " + ("launch" if count == 1 else "launches") + " in the next 30 days"
            if count else f"{n}: height, liftoff mass, payload and flight record, from Launch Library 2") + "."
    return page("rocket/" + r["slug"], n, desc, body, ctx, script=True, here="providers")


def index_page(feed, ctx, page, providers):
    import provider_pages as pp
    e = html.escape
    rows, soon = [], []
    for r in data()["rockets"]:
        up, _ = _flights(feed, r)
        up = [(f, w) for f, w in up if f.get("st") != "flight" and w > ctx["now"]]
        li = f'<li><span class="t"><a href="/rocket/{e(r["slug"])}/">{e(r["name"])}</a><span lang="en">{e(r.get("mf") or "")}</span></span></li>'
        (soon if up else rows).append((r, li, up))
    body = '<p class="sub">Flying in the next 30 days.</p>\n'
    body += '<ul class="ul">' + "".join(s[1] for s in soon) + "</ul>\n" if soon else "<p>No listed rocket has a launch in the next 30 days.</p>\n"
    rest = sorted(rows, key=lambda x: x[0]["name"].lower())
    body += (f'<details class="fold"><summary><h2>Every other rocket ({len(rest)})</h2></summary><ul class="ul">' + "".join(s[1] for s in rest) + "</ul></details>\n") if rest else ""
    body += ("<p class=\"muted\">Specs and flight counts are from Launch Library 2. <a href=\"/provider/\">Launch providers</a> have the rockets they fly.</p>\n")
    return page("rocket", "Rockets", "Every active rocket on Astro Radar with its height, payload and flight record, and the ones launching in the next 30 days.",
                body, ctx, here="providers")


def write_all(dist, feed, ctx, page, providers):
    """Writes /rocket/ and one page per rocket in data/rockets.json; returns their URLs for the sitemap (none when there is no data)."""
    import shutil
    base = dist / "rocket"
    if base.exists():
        shutil.rmtree(base)
    rockets = data()["rockets"]
    if not rockets:
        return []
    base.mkdir()
    out = [SITE + "rocket/"]
    (base / "index.html").write_text(index_page(feed, ctx, page, providers), encoding="utf-8")
    for r in rockets:
        d = base / r["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(rocket_page(r, feed, ctx, page, providers), encoding="utf-8")
        out.append(f"{SITE}rocket/{r['slug']}/")
    return out
