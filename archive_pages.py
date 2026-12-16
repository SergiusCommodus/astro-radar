"""The archive (/archive/, /archive/<year>-<month>/ and /archive/<date>-<name>/): every flown launch of the last 12 months from Launch Library 2's own
record (data/history/stats.json, the year so far, and data/history/ll2_flown.json for the months before it), one small page each with its result,
rocket, provider and pad, and a month index. A replay link and the launch's own page are shown only when the launch is still in the feed (its
last 7 days of flights), because the record keeps no webcast link; the pages say so. Nothing is estimated and no text is made up: the
fields shown are Launch Library's. Written by launch_pages.build_pages on launch.css with no inline script. No hyphens in copy."""
import html
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

SITE = "https://astroradar.io/"
HERE = Path(__file__).resolve().parent
e = html.escape
MONTHS = "January February March April May June July August September October November December".split()
RESULT = {"Success": "Success", "Failure": "Failure", "Partial Failure": "Partial failure"}


def _dt(s):
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def load(stats_path, now):
    """the flown launches of the last 12 months, newest first, each {id, name, mis, veh, when, res, prov, rocket, pad, loc, orbit}; and the day the record was fetched"""
    recs, fetched = {}, None
    files = []
    if stats_path and Path(stats_path).exists():
        files.append(Path(stats_path))
    older = HERE / "data/history/ll2_flown.json"
    if older.exists():
        files.append(older)
    for p in files:
        d = json.loads(p.read_text(encoding="utf-8"))
        if p.name == "stats.json":
            fetched = (d.get("fetched") or "")[:10]
        for l in d.get("launches") or []:
            if l.get("status") in RESULT and l.get("id") and l.get("name") and l["id"] not in recs:
                recs[l["id"]] = l
    start = now - timedelta(days=366)
    out = []
    for l in recs.values():
        when = _dt(l.get("net"))
        if when is None or when < start or when > now:
            continue
        name = l["name"]
        veh, _, mis = name.partition(" | ")
        if not mis:
            veh, mis = l.get("rocket") or "", name
        out.append({"id": l["id"], "name": name, "veh": veh.strip(), "mis": mis.strip(), "when": when, "res": l["status"], "prov": l.get("provider") or "",
                    "rocket": l.get("rocket") or veh.strip(), "pad": l.get("pad") or "", "loc": l.get("location") or "", "orbit": l.get("orbit") or ""})
    out.sort(key=lambda x: (x["when"], x["id"]), reverse=True)
    return out, fetched


def _slug(s):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")[:40]


def assign(rows, lp):
    """the short name and a unique slug for each launch"""
    seen = set()
    for r in rows:
        r["short"] = lp.short_name(r["name"], r["veh"])
        s = f'{r["when"].strftime("%Y-%m-%d")}-{_slug(r["short"]) or "launch"}'
        if s in seen:
            s += "-" + r["id"][:4]
        seen.add(s)
        r["slug"] = s


def _time(r, mode="d"):
    iso = r["when"].strftime("%Y-%m-%dT%H:%M:%SZ")
    txt = f'{MONTHS[r["when"].month - 1]} {r["when"].day}, {r["when"].year}' + ("" if mode == "d" else f', {r["when"]:%H:%M} UTC')
    return f'<time datetime="{iso}" data-local="{mode}">{e(txt)}</time>'


def _line(r):
    return (f'<li><span class="t"><a href="/archive/{r["slug"]}/">{e(r["short"])}</a>'
            f'<span>{e(r["rocket"])} · {e(RESULT[r["res"]])}</span><span>{_time(r)}</span></span></li>')


def _prov(name, providers):
    n = (name or "").lower()
    for p in providers:
        if isinstance(p, dict) and any(m and m in n for m in p.get("match") or []):
            return p
    return None


def launch_page(r, ctx, page, providers, rp, feed_by_id, built):
    prov = _prov(r["prov"], providers)
    rk = (rp.find(r["rocket"]) or rp.find(r["veh"])) if rp else None
    rows = [("Result", e(RESULT[r["res"]])), ("Date", _time(r, "dt"))]
    rows.append(("Rocket", f'<a href="/rocket/{rk["slug"]}/">{e(r["rocket"])}</a>' if rk else e(r["rocket"])))
    if r["prov"]:
        rows.append(("Provider", f'<a href="/provider/{e(prov["key"])}/">{e(r["prov"])}</a>' if prov else e(r["prov"])))
    if r["pad"]:
        rows.append(("Pad", e(r["pad"])))
    if r["loc"]:
        rows.append(("Location", e(r["loc"])))
    if r["orbit"]:
        rows.append(("Orbit", e(r["orbit"])))
    f = feed_by_id.get(r["id"])
    links = []
    if f and f.get("vid") and __import__("launch_pages").safe(f["vid"]):   # https only, as everywhere else (Phase 17 C1)
        links.append(f'<a class="btn pri" href="{e(f["vid"])}" target="_blank" rel="noopener">Watch the replay<small>{e(f.get("vsrc") or "")}</small></a>')
    if r["id"] in built:
        links.append(f'<a class="q" href="/launch/{e(r["id"])}/">Launch page</a>')
    body = (f'<p class="sub">{e(r["rocket"])} · {e(RESULT[r["res"]])} · {_time(r)}</p>\n'
            + '<dl class="facts">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows) + "</dl>\n"
            + (f'<div class="acts">{"".join(links)}</div>\n' if links else "")
            + ('<p class="muted">No replay link is kept for this launch: Astro Radar keeps webcast links only for the last 7 days of flights.</p>\n' if not (f and f.get("vid")) else "")
            + f'<p class="muted">Result, rocket, provider and pad are from Launch Library 2 (The Space Devs). <a href="/archive/{r["when"]:%Y-%m}/">All of {MONTHS[r["when"].month - 1]} {r["when"].year}</a> · <a href="/archive/">Archive</a>.</p>\n')
    d = f'{r["short"]}: {r["rocket"]} launch on {MONTHS[r["when"].month - 1]} {r["when"].day}, {r["when"].year}. Result: {RESULT[r["res"]].lower()}.'
    return page("archive/" + r["slug"], f'{r["short"]} · {MONTHS[r["when"].month - 1]} {r["when"].day}, {r["when"].year}', d, body, ctx, script=True, here="launches")


def month_page(ym, rows, ctx, page, months):
    y, m = int(ym[:4]), int(ym[5:])
    ok = sum(1 for r in rows if r["res"] == "Success")
    nav = []
    i = months.index(ym)
    if i + 1 < len(months):
        nav.append(f'<a href="/archive/{months[i + 1]}/">Earlier</a>')
    if i > 0:
        nav.append(f'<a href="/archive/{months[i - 1]}/">Later</a>')
    body = (f'<p class="sub">{len(rows)} flown {"launch" if len(rows) == 1 else "launches"}, {ok} successful.</p>\n<ul class="ul">'
            + "".join(_line(r) for r in rows) + "</ul>\n"
            + f'<p class="muted">From Launch Library 2 (The Space Devs). <a href="/archive/">Archive</a>' + ("".join(" · " + n for n in nav)) + ".</p>\n")
    return page("archive/" + ym, f"Launches in {MONTHS[m - 1]} {y}", f"Every rocket launch that flew in {MONTHS[m - 1]} {y}: {len(rows)} launches, {ok} successful, with rocket, provider and result.",
                body, ctx, here="launches")


def index_page(by_month, fetched, ctx, page):
    items = []
    for ym, rows in by_month.items():
        ok = sum(1 for r in rows if r["res"] == "Success")
        items.append(f'<li><span class="t"><a href="/archive/{ym}/">{MONTHS[int(ym[5:]) - 1]} {ym[:4]}</a><span>{len(rows)} launches · {ok} successful</span></span></li>')
    n = sum(len(v) for v in by_month.values())
    body = (f'<p class="sub">The last 12 months of rocket launches: {n:,} flights, one page each.</p>\n<ul class="ul">' + "".join(items) + "</ul>\n"
            f'<p class="muted">From Launch Library 2 (The Space Devs), the record fetched {e(fetched or "")}; launches after that day appear on the next refresh. '
            'The <a href="/stats/">statistics</a> count the same record.</p>\n')
    return page("archive", "Launch archive", f"Every rocket launch of the last 12 months, {n:,} flights, by month, with the result, rocket, provider and pad.",
                body, ctx, here="launches")


def write_all(dist, feed, ctx, page, providers, stats_path):
    """Writes /archive/ and its pages; returns their URLs for the sitemap (none when there is no record)"""
    import shutil
    import launch_pages as lp
    try:  # the rocket pages (rocket_pages.py) link the Rocket fact when they exist
        import rocket_pages as rp
    except ImportError:
        rp = None
    rows, fetched = load(stats_path, ctx["now"])
    base = dist / "archive"
    if base.exists():
        shutil.rmtree(base)
    if not rows:
        return []
    assign(rows, lp)
    by_month = {}
    for r in rows:
        by_month.setdefault(r["when"].strftime("%Y-%m"), []).append(r)
    months = list(by_month)
    feed_by_id = {f["id"]: f for f in (feed.get("recent") or []) if isinstance(f, dict) and f.get("id")}
    built = {p.parent.name for p in (dist / "launch").glob("*/index.html")} if (dist / "launch").exists() else set()
    base.mkdir()
    out = [SITE + "archive/"]
    (base / "index.html").write_text(index_page(by_month, fetched, ctx, page), encoding="utf-8")
    for ym, rs in by_month.items():
        (base / ym).mkdir()
        (base / ym / "index.html").write_text(month_page(ym, rs, ctx, page, months), encoding="utf-8")
        out.append(f"{SITE}archive/{ym}/")
    for r in rows:
        (base / r["slug"]).mkdir()
        (base / r["slug"] / "index.html").write_text(launch_page(r, ctx, page, providers, rp, feed_by_id, built), encoding="utf-8")
        out.append(f'{SITE}archive/{r["slug"]}/')
    return out
