"""Launch sites map (Phase 13 M3, /map/, src/map.js, tests/test_map_page.py): every pad with a launch in the feed on the world map the Live page uses
(assets/live/world-960.webp, NASA Blue Marble through GIBS, latitudes 75 N to 60 S), at the pad's real coordinates from the feed. Pads within half a
degree share one marker; its ring grows with how many launches the feed lists there. The markers are for the pointer (src/map.js shows a card with the site's pads on a tap) and are hidden from
assistive tools; the list is the equivalent for the keyboard and screen readers, so no script is needed to use the page. Under the map a plain list of the same pads, soonest launch first, for the keyboard and screen
readers: each pad's page and guide when it has them, its next launch with the time in the visitor's zone. No outside tiles, SVG attributes only (the
page policy allows no inline style). Nothing here is written by hand: every name, place, count and time is from the feed."""
import html
import math
import re
from datetime import datetime, timezone

GUIDES = {"cape": ("/spacecoast/", "Space Coast guide"), "vandenberg": ("/vandenberg/", "Vandenberg guide"), "starbase": ("/starbase/", "Starbase guide")}


def _dt(s):
    try:
        d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def pads(feed, slug_of, now):
    """{slug: {pad, launches: [feed launches soonest first]}} for every pad with coordinates and a launch in the feed"""
    by = {}
    for f in feed.get("launches") or []:
        pad = (f or {}).get("pad") or {}
        d = _dt(f.get("utc"))
        if not (pad.get("n") and d and isinstance(pad.get("lat"), (int, float)) and isinstance(pad.get("lon"), (int, float)) and re.fullmatch(r"[A-Za-z0-9_-]{1,80}", str(f.get("id") or ""))):
            continue
        by.setdefault(slug_of(pad), {"pad": pad, "launches": []})["launches"].append(f)
    for v in by.values():
        v["launches"].sort(key=lambda f: _dt(f["utc"]))
    return by


def clusters(by):
    """pads within 0.5 degrees of each other share a marker: [[slug, ...], ...], the cluster with the soonest launch first"""
    out = []
    for slug, v in sorted(by.items(), key=lambda kv: _dt(kv[1]["launches"][0]["utc"])):
        p = v["pad"]
        for c in out:
            q = by[c[0]]["pad"]
            if abs(q["lat"] - p["lat"]) <= 0.5 and abs(q["lon"] - p["lon"]) <= 0.5:
                c.append(slug)
                break
        else:
            out.append([slug])
    return out


def xy(pad):
    lat = max(-60.0, min(75.0, pad["lat"]))
    return round((pad["lon"] + 180) / 360 * 960, 1), round((75 - lat) / 135 * 360, 1)


def place(pad):
    full = pad.get("full") or ""
    n = pad.get("n") or ""
    rest = full[len(n):].lstrip(", ") if n and full.startswith(n) else full
    return rest or n


def svg(by, cl):
    e = html.escape
    parts = []
    for c in cl:
        n = sum(len(by[s]["launches"]) for s in c)
        names = ", ".join(by[s]["pad"]["n"] for s in c)
        x, y = xy(by[c[0]]["pad"])
        r = round(min(18.0, 6 + 2.2 * math.sqrt(n)), 1)
        label = f"{names}, {n} launch{'es' if n != 1 else ''} in the feed"
        parts.append(f'<g class="mp-pad" id="mpa-{e(c[0])}" data-pads="{e(" ".join(c))}"><circle class="mp-hit" cx="{x}" cy="{y}" r="20"/>'
                     f'<circle class="mp-ring" cx="{x}" cy="{y}" r="{r}"/><circle class="mp-dot" cx="{x}" cy="{y}" r="3"/></g>')
    return ('<svg class="mp-svg" viewBox="0 0 960 360" width="960" height="360" aria-hidden="true">'
            '<image href="/live/world-960.webp" width="960" height="360" preserveAspectRatio="none"/>' + "".join(parts) + "</svg>")


def item(slug, v, ctx, region_of, short_name, tloc):
    e = html.escape
    pad, L = v["pad"], v["launches"]
    n = len(L)
    f = L[0]
    name = e(pad["n"])
    if slug in (ctx.get("padpages") or ()):
        name = f'<a href="/pad/{e(slug)}/">{name}</a>'
    g = GUIDES.get(region_of(f))
    guide = f'<span class="mp-g"><a href="{g[0]}">{g[1]}</a></span>' if g else ""
    nxt = f'<span class="mp-x">Next: <a href="/launch/{e(f["id"])}/">{e(short_name(f.get("mis"), f.get("veh")))}</a>, ' + tloc(_dt(f["utc"]), f"{_dt(f['utc']):%b} {_dt(f['utc']).day}", "dt") + "</span>"
    return (f'<li class="mp-item" id="mp-{e(slug)}"><b>{name}</b><span class="mp-loc">{e(place(pad))}</span>'
            f'<span class="mp-n">{n} launch{"es" if n != 1 else ""} in the feed</span>{nxt}{guide}</li>')


def page(feed, ctx, info_page, now, helpers):
    """helpers: slug_of, region_of, short_name, tloc"""
    e = html.escape
    by = pads(feed, helpers["slug_of"], now)
    cl = clusters(by)
    if not by:
        body = '<p class="sub">No launch sites with a known position are in the feed right now.</p>'
    else:
        order = [s for c in cl for s in c]
        order.sort(key=lambda s: _dt(by[s]["launches"][0]["utc"]))
        total = sum(len(v["launches"]) for v in by.values())
        body = (f'<p class="sub">{len(by)} launch sites with {total} launches in the feed. A bigger ring means more launches. Tap a site on the map, or use the list below.</p>\n'
                f'<div class="mp-wrap">{svg(by, cl)}</div>\n<div id="mpCard" class="mp-card" aria-live="polite" tabindex="-1"></div>\n'
                '<h2>All sites, soonest launch first</h2>\n<ol class="mp-list">\n'
                + "\n".join(item(s, by[s], ctx, helpers["region_of"], helpers["short_name"], helpers["tloc"]) for s in order)
                + '\n</ol>\n<p class="note">Positions are each pad\'s own coordinates from the launch feed, on NASA Blue Marble imagery (latitudes 75 north to 60 south). '
                  'Launch data from Launch Library 2.</p>\n')
    head = '<script src="/map.js" defer></script>\n'
    return info_page("map", "Launch sites map", "Every launch site with a launch in the next 30 days on a world map, with its next launch, its pad page and its guide.", body, ctx,
                     script=True, head=head, here="map")


CSS = """
.mp-wrap{margin:16px 0 8px;border-radius:16px;overflow:hidden;background:var(--bg-2)}
.mp-svg{display:block;width:100%;height:auto}
.mp-ring{fill:none;stroke:var(--ac-watch);stroke-width:2;opacity:.9}
.mp-dot{fill:var(--accent)}
.mp-hit{fill:transparent}
.mp-pad{cursor:pointer;outline:none}
.mp-pad:hover .mp-ring,.mp-pad.on .mp-ring{stroke:var(--star);stroke-width:3}
.mp-card{min-height:0;margin:0 0 8px}
.mp-card:empty{display:none}
.mp-cardlist{list-style:none;margin:8px 0;padding:12px 16px;border-radius:16px;background:var(--surface-2)}
.mp-list{list-style:none;margin:0;padding:0}
.mp-item{display:grid;gap:2px;padding:12px 0;border-top:1px solid var(--line)}
.mp-cardlist .mp-item:first-child{border-top:0}
.mp-item b{font-weight:600;color:var(--fg)}
.mp-loc{color:var(--fg-2);font-size:var(--t-s,16px)}
.mp-n,.mp-x,.mp-g{color:var(--fg-2);font-size:var(--t-s,16px)}
.mp-item a{min-height:44px;display:inline-flex;align-items:center}
.mp-x a{min-height:0;display:inline}
"""
