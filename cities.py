"""Find and share (Part C, docs/GROWTH.md): pages people land on from a search right after a launch, or before one.

- /see/ and /see/<city>/: "See launches from Miami" (Orlando, Tampa, Jacksonville, Los Angeles, San Diego; data/cities.json): the next
  launches with the Look Up verdict from that city, worked out by the site's own model (src/model.js through scripts/city_view.cjs, the
  same answer the radar gives for the city's ZIP code), clouds not counted.
- /sky/<id>/: "What was that in the sky?" for each launch that has flown: the time, the direction and height it was seen at from each
  city and for how long, the launch's own card, and the way to its launch page. A launch that left the feed's upcoming list keeps what the
  model needs (its pad, rocket profile and heading) in views.json, read back from the last build (this folder, else the live site), so its
  page still has the directions once the feed lists it only as recent.
Only data the feed has; every page says the views are a modeled estimate. Event and ItemList markup on each page."""
import html
import json
import shutil
import subprocess
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
SITE = "https://astroradar.io/"
e = html.escape
RANK = {"Yes": 0, "Likely": 1, "Maybe": 2, "Unlikely": 3, "Below horizon": 4}
# a past view in words: the model's level for a launch that has flown
PAST = {"Yes": "Should have been easy to see", "Likely": "Likely seen", "Maybe": "Maybe seen", "Unlikely": "Unlikely to have been seen",
        "Below horizon": "Below the horizon"}
DIRW = {"N": "north", "NNE": "north northeast", "NE": "northeast", "ENE": "east northeast", "E": "east", "ESE": "east southeast", "SE": "southeast",
        "SSE": "south southeast", "S": "south", "SSW": "south southwest", "SW": "southwest", "WSW": "west southwest", "W": "west",
        "WNW": "west northwest", "NW": "northwest", "NNW": "north northwest"}
KEEP = timedelta(days=8)   # what views.json keeps: the feed's recent list covers 7 days


def _dt(s):
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


def cities():
    """data/cities.json, each with the center of its ZIP code from the site's own ZIP table (hundredths of a degree)"""
    c = json.loads((HERE / "data" / "cities.json").read_text(encoding="utf-8"))["cities"]
    z = json.loads((HERE / "data" / "zipdata.json").read_text(encoding="utf-8"))
    at = {z["z"][i * 5:i * 5 + 5]: i for i in range(len(z["z"]) // 5)}
    for x in c:
        i = at[x["zip"]]
        x["lat"], x["lon"] = z["a"][i] / 100, z["o"][i] / 100
    return c


def modeled(f):
    """what the model needs from a feed launch (views.json keeps this for launches that have flown)"""
    pad = f.get("pad") or {}
    if not (isinstance(pad.get("lat"), (int, float)) and isinstance(pad.get("lon"), (int, float)) and f.get("v") and _dt(f.get("utc"))):
        return None
    return {k: f.get(k) for k in ("id", "v", "az", "azq", "utc", "st", "veh", "mis", "prov", "tz", "site")} | {"pad": {k: pad.get(k) for k in ("n", "full", "lat", "lon", "st")}}


def memory(dist, feed, now, fetch=True):
    """views.json: every launch the model could run on, from this feed and the last build's copy (this folder, else the live site), for
    the launches that flew in the last eight days; a recent launch takes its actual liftoff time from the feed"""
    old = {}
    p = Path(dist) / "views.json"
    try:
        old = json.loads(p.read_text(encoding="utf-8")).get("launches") or {}
    except (OSError, ValueError):
        if fetch:
            try:
                with urllib.request.urlopen(SITE + "views.json", timeout=8) as r:
                    old = json.loads(r.read().decode("utf-8")).get("launches") or {}
            except Exception:
                old = {}
    keep = {}
    for k, f in old.items():
        t = _dt((f or {}).get("utc"))
        if isinstance(f, dict) and t and now - t <= KEEP and modeled(f):
            keep[k] = f
    for f in feed.get("launches") or []:
        m = isinstance(f, dict) and modeled(f)
        if m:
            keep[m["id"]] = m
    for f in feed.get("recent") or []:
        if isinstance(f, dict) and f.get("id") in keep and _dt(f.get("utc")):
            keep[f["id"]] = dict(keep[f["id"]], utc=f["utc"], st="flight", res=f.get("res"))
    return keep


def views(launches, cs):
    """the model's verdict for each launch from each city (scripts/city_view.cjs); {} when node is missing, and the pages say less"""
    node = shutil.which("node")
    if not node or not launches:
        return {}
    inp = json.dumps({"cities": [{"key": c["key"], "lat": c["lat"], "lon": c["lon"]} for c in cs], "launches": list(launches)})
    try:
        r = subprocess.run([node, str(HERE / "scripts" / "city_view.cjs")], input=inp, capture_output=True, text=True, timeout=120, encoding="utf-8")
        return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else {}
    except (OSError, ValueError, subprocess.SubprocessError):
        return {}


def look(v):
    """where to look, in words: "look east northeast, 20 degrees up" """
    if not v or not v.get("dir") or v.get("el") is None:
        return ""
    return f'look {DIRW.get(v["dir"], v["dir"])}, {int(v["el"])} degrees up'


def an(w):
    """a or an before a rocket's name (an Electron, an Atlas V, a Falcon 9)"""
    return ("an " if (w or "r")[:1].upper() in "AEIO" else "a ") + w


def tmark(dt, mode="dt"):
    t = f"{dt.hour % 12 or 12}:{dt.minute:02d} {'AM' if dt.hour < 12 else 'PM'} UTC"
    text = t if mode == "t" else f"{dt:%a, %b} {dt.day} · {t}"
    return f'<time datetime="{dt.astimezone(timezone.utc):%Y-%m-%dT%H:%M:%SZ}" data-local="{mode}">{e(text)}</time>'


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"


def event(f, ctx, lp, url=None, image=None):
    """the Event a launch is: the same name, place and status rule as its launch page (launch_pages.event_status)"""
    st, prev = lp.event_status((ctx.get("changes") or {}).get(f["id"]))
    pad = f.get("pad") or {}
    ev = {"@type": "Event", "name": lp.page_title(f), "startDate": f["utc"], **({"previousStartDate": prev} if prev else {}),
          "eventStatus": st, "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
          "location": {"@type": "Place", "name": pad.get("full") or pad.get("n") or "Launch site", "address": pad.get("full") or pad.get("n") or ""},
          "url": url or f"{SITE}launch/{f['id']}/"}
    if image:
        ev["image"] = image
    return ev


def city_page(c, up, vs, ctx, page, lp, cs):
    """See launches from <city>: the next launches with the verdict from there, the ones it can see first"""
    rows, gone, evs, best = [], [], [], None
    for f in up[:14]:
        v = (vs.get(f["id"]) or {}).get(c["key"])
        t = _dt(f["utc"])
        lvl = v["level"] if v else None
        if lvl in ("Yes", "Likely", "Maybe") and not best:
            best = (f, v)
        verdict = (f'<b class="lvl l{RANK[lvl]}">{e(lvl)}</b> {"<span>" + e(look(v).capitalize()) + ".</span> " if lvl != "Below horizon" and look(v) else ""}<span>{e(v["reason"])}</span>'
                   if v else '<span class="muted">Open it on the radar for the view.</span>')
        if lvl == "Below horizon":  # out of sight from here: named in a fold, so the list is the launches worth a look
            gone.append(f'<li><a href="/launch/{e(f["id"])}/">{e(lp.page_title(f))}</a> {tmark(t)}</li>')
        else:
            rows.append(f'<li><a href="/launch/{e(f["id"])}/">{e(lp.page_title(f))}</a> {tmark(t)}<p>{verdict}</p></li>')
        evs.append(event(f, ctx, lp))
    other = " · ".join(f'<a href="/see/{x["key"]}/">{e(x["name"])}</a>' for x in cs if x["key"] != c["key"] and x["region"] == c["region"])
    if best:
        f, v = best
        lead = (f'<p class="big">Next one you may see from {e(c["name"])}: <a href="/launch/{e(f["id"])}/">{e(lp.page_title(f))}</a>, '
                f'{tmark(_dt(f["utc"]))}.</p><p class="big">{e(look(v).capitalize())}.</p>')
    elif up:
        lead = f'<p class="big">None of the next launches looks easy to see from {e(c["name"])}. The list says why for each.</p>'
    else:
        lead = "<p class=\"big\">No launches are listed for the next 30 days.</p>"
    region = {"spacecoast": ("/spacecoast/", "Watch from the Space Coast"), "vandenberg": ("/vandenberg/", "Watch from near Vandenberg"),
              "starbase": ("/starbase/", "Watch from Starbase")}.get(c["region"])
    n_all = len(up[:14])
    n_see = sum(1 for f in up[:14] if ((vs.get(f["id"]) or {}).get(c["key"]) or {}).get("level") in ("Yes", "Likely", "Maybe"))
    first = (f'Can you see a rocket launch from {e(c["name"])}? Of the next {n_all} launches listed, {n_see} may be visible from here (Yes, Likely or Maybe) by this site\'s model'
             if n_all and n_see else
             (f'Can you see a rocket launch from {e(c["name"])}? None of the next {n_all} launches listed looks easy to see from here by this site\'s model' if n_all else
              f'Can you see a rocket launch from {e(c["name"])}? No launches are listed for the next 30 days'))
    body = (f'<p class="sub">{first}; clouds are not counted. {e(c["name"])}, {e(c["st"])} is ZIP {e(c["zip"])}.</p>\n'
            + __import__("checked").line("Launch Library 2", ctx.get("generated_html") or e(ctx["generated"])) + lead
            + ('<h2>Coming up</h2><ul class="fl see">' + "".join(rows) + "</ul>" if rows else "")
            + (f'<details class="fold"><summary><h2>Below the horizon from {e(c["name"])}</h2></summary><p>These rise too far away to be seen from '
               f'{e(c["name"])}; you can still watch them live.</p><ul class="fl">' + "".join(gone) + "</ul></details>" if gone else "")
            + '<p class="muted">A modeled estimate from the flight path and the sun, never a promise; clouds are not counted here. '
            f'<a href="/">Set your own ZIP code</a> for your spot and the forecast.</p>'
            + (f'<p><a href="{region[0]}">{region[1]}</a> · <a href="/guide/#first">First launch guide</a></p>' if region else "")
            + (f'<p>Other cities near the same coast: {other}</p>' if other else "") + '<p><a href="/see/">Every city</a></p>')
    head = ld({"@context": "https://schema.org", "@type": "ItemList", "name": f"Rocket launches seen from {c['name']}",
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": ev} for i, ev in enumerate(evs)]}) if evs else ""
    nxt = f" Next: {lp.page_title(best[0])}." if best else ""
    return page("see/" + c["key"], f"See rocket launches from {c['name']}",
                f"Can you see a rocket launch from {c['name']}, {c['st']}? Which of the next launches you may see, which way to look and how high.{nxt}",
                body, ctx, here="see", script=True, head=head)


def index_page(cs, up, vs, ctx, page, lp):
    groups, evs = {}, []
    for c in cs:
        f = next((x for x in up if ((vs.get(x["id"]) or {}).get(c["key"]) or {}).get("level") in ("Yes", "Likely", "Maybe")), None)
        nx = (f'<a href="/launch/{e(f["id"])}/">{e(lp.page_title(f))}</a> {tmark(_dt(f["utc"]))}' if f else '<span class="muted">nothing easy to see soon</span>')
        groups.setdefault(c["region"], []).append(f'<li><a href="/see/{c["key"]}/">{e(c["name"])}, {e(c["st"])}</a><p>Next you may see: {nx}</p></li>')
        if f:
            evs.append(event(f, ctx, lp))
    titles = {"spacecoast": "Florida, Georgia and the Carolinas", "vandenberg": "California and Arizona", "starbase": "Texas"}
    sections = "".join(f'<h2>{titles.get(r, r)}</h2><ul class="fl see">{"".join(items)}</ul>' for r, items in groups.items())
    body = ('<p class="sub">Cities near the three busiest launch coasts, each with the launches it can see and which way to look.</p>'
            + sections +
            '<p class="muted">A modeled estimate from the flight path and the sun, never a promise; clouds are not counted. '
            '<a href="/">Set your own ZIP code</a> for your spot.</p>')
    head = ld({"@context": "https://schema.org", "@type": "ItemList", "name": "See rocket launches from your city",
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}see/{c['key']}/", "name": f"See rocket launches from {c['name']}"}
                                   for i, c in enumerate(cs)]})
    if evs:
        head += ld({"@context": "https://schema.org", "@type": "ItemList", "name": "The next launch each city may see",
                    "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": ev} for i, ev in enumerate(evs)]})
    return page("see", "See rocket launches from your city", "Which rocket launches you can see from cities in Florida, Georgia, the Carolinas, California, Arizona and Texas, "
                "and which way to look.", body, ctx, here="see", script=True, head=head)


def sky_page(f, cs, v, ctx, page, lp, dist):
    """What was that in the sky? one launch that has flown: when, which way from each city, its card"""
    t = _dt(f["utc"])
    pad = f.get("pad") or {}
    name = lp.page_title(f)
    seen = sorted(cs, key=lambda c: (RANK.get((v.get(c["key"]) or {}).get("level"), 9), c["name"]))
    rows, lst = [], []
    for c in seen:
        x = v.get(c["key"]) or {}
        lvl = x.get("level")
        if not lvl:
            continue
        span = ""
        if lvl != "Below horizon" and x.get("from") is not None and x.get("to") is not None:
            a, b = t + timedelta(seconds=x["from"]), t + timedelta(seconds=x["to"])
            span = f' <span>from</span> {tmark(a, "t")} <span>to</span> {tmark(b, "t")}'
        how = (f'<span>{e(look(x).capitalize())}</span>{span}.' if lvl != "Below horizon" and look(x) else e(x.get("reason") or ""))
        rows.append(f'<li><a href="/see/{c["key"]}/">{e(c["name"])}</a><p><b class="lvl l{RANK[lvl]}">{e(PAST[lvl])}</b> <span>{how}</span></p></li>')
        lst.append(c)
    card = (Path(dist) / "launch" / f["id"] / "share.jpg").exists()
    res = lp.RESULT.get(f.get("res") or "") if f.get("res") else None
    img = f"{SITE}launch/{f['id']}/share.jpg" if card else None
    body = (f'<p class="big"><a href="/launch/{e(f["id"])}/">{e(name)}</a>, {e(an(f.get("veh") or "rocket"))} from {e(pad.get("full") or pad.get("n") or "")}, '
            f'lifted off {tmark(t)}{"" if not res else ". Result: " + e(res)}.</p>'
            + (f'<figure class="card"><img src="/launch/{e(f["id"])}/share.jpg" width="1200" height="630" alt="{e(name)}: the launch card" loading="lazy" decoding="async"></figure>' if card else "")
            + ('<h2>Which way it was, from each city</h2><ul class="fl see">' + "".join(rows) + "</ul>" if rows else "")
            + '<p class="muted">A modeled estimate from the flight path and the sun, not a sighting report; clouds are not counted.</p>'
            + f'<p><a href="/launch/{e(f["id"])}/#saw">Did you see it? Log it on its launch page</a> · <a href="/tonight/">What was that in the sky tonight?</a></p>')
    head = ld({"@context": "https://schema.org", **event(f, ctx, lp, image=img)})
    if lst:
        head += ld({"@context": "https://schema.org", "@type": "ItemList", "name": f"Where {name} was seen from",
                    "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}see/{c['key']}/", "name": c["name"]} for i, c in enumerate(lst)]})
    day = lp.pad_when(t, f.get("tz"), at="").split(" · ")[0]
    best = next((c for c in lst if (v.get(c["key"]) or {}).get("level") in ("Yes", "Likely")), None)
    seenline = f" Seen from {best['name']} and more: which way to look, from each city." if best else " Which way it went, from each city."
    return page("sky/" + f["id"], f"What was that in the sky? {name}, {day}",
                f"The light in the sky on {day} was {name}, {an(f.get('veh') or 'rocket')} launch from {pad.get('n') or 'its pad'}.{seenline}",
                body, ctx, here="tonight", script=True, head=head, image=img)


def prepare(dist, feed, ctx, fetch=True):
    """before the launch pages: the model's views from each city (ctx city_views) and which launches get a sky page (ctx sky_ids), so a
    launch page can link them; views.json keeps what the model needs for the next build"""
    dist = Path(dist)
    now = ctx["now"]
    cs = cities()
    mem = memory(dist, feed, now, fetch)
    vs = views(mem.values(), cs)
    listed = {f.get("id") for f in (feed.get("launches") or []) + (feed.get("recent") or []) if isinstance(f, dict)}
    ctx.update(city_list=cs, city_mem=mem, city_views=vs,
               sky_ids={m["id"] for m in mem.values() if _dt(m["utc"]) <= now and m["id"] in listed
                        and any(x.get("level") != "Below horizon" for x in (vs.get(m["id"]) or {}).values())})
    (dist / "views.json").write_text(json.dumps({"generated": ctx.get("gen_iso"), "launches": mem}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def launch_line(f, kind, ctx):
    """on a launch page: the cities near its pad and what each would see, or, once it has flown, its What was that in the sky? page"""
    v = (ctx.get("city_views") or {}).get(f.get("id"))
    if not v:
        return ""
    if f["id"] in (ctx.get("sky_ids") or ()):
        return f'<p class="cities"><a href="/sky/{e(f["id"])}/">What was that in the sky? Which way it was from each city</a></p>\n'
    if kind != "up" or f.get("st") == "flight":
        return ""
    st = (f.get("pad") or {}).get("st")
    near = [c for c in ctx.get("city_list") or [] if c["st"] == st and c["key"] in v]
    if not near:
        return ""
    near.sort(key=lambda c: (RANK.get(v[c["key"]]["level"], 9), c["name"]))
    near = near[:6]  # the best views first; a launch page stays under its 20 KB budget
    return ('<p class="cities">From nearby cities: ' + " · ".join(f'<a href="/see/{c["key"]}/">{e(c["name"])}</a> {e(v[c["key"]]["level"])}' for c in near)
            + "</p>\n")


def write_all(dist, feed, ctx, page, lp):
    """/see/, /see/<city>/ and /sky/<id>/; returns the URLs for the sitemap (prepare ran first)"""
    dist = Path(dist)
    now = ctx["now"]
    cs, mem, vs = ctx["city_list"], ctx["city_mem"], ctx["city_views"]
    up = [f for f in feed.get("launches") or [] if isinstance(f, dict) and _dt(f.get("utc")) and _dt(f["utc"]) > now and f.get("st") != "flight"
          and (dist / "launch" / str(f.get("id")) / "index.html").exists()]
    up.sort(key=lambda f: f["utc"])
    urls = []
    for old in ("see", "sky"):  # a launch that left the feed, or no longer seen from any city, loses its page (404.html sends it to the radar)
        shutil.rmtree(dist / old, ignore_errors=True)

    def put(rel, h):
        (dist / rel).mkdir(parents=True, exist_ok=True)
        (dist / rel / "index.html").write_text(h, encoding="utf-8")
        urls.append(SITE + rel + "/")

    put("see", index_page(cs, up, vs, ctx, page, lp))
    for c in cs:
        put("see/" + c["key"], city_page(c, up, vs, ctx, page, lp, cs))
    flown = [m for m in mem.values() if m["id"] in ctx["sky_ids"] and (dist / "launch" / m["id"] / "index.html").exists()]
    if (dist / "sky").exists():
        shutil.rmtree(dist / "sky")
    for m in sorted(flown, key=lambda m: m["utc"], reverse=True):
        put("sky/" + m["id"], sky_page(m, cs, vs[m["id"]], ctx, page, lp, dist))
    return urls
