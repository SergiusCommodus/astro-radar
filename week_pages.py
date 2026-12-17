"""This week in launches (/week/): what flew in the last 7 days with each result and replay link, and what launches in the next 7 days, from the
feed alone (its `recent` and its upcoming launches), rebuilt with every deploy. The sentences are made only from counts and names in the feed:
nothing is written by hand and nothing is estimated. Written by launch_pages.build_pages on launch.css with no inline script. No hyphens in copy."""
import html
from collections import Counter
from datetime import timedelta

import provider_pages as pp

SITE = "https://astroradar.io/"
e = html.escape


def _plural(n, one, many):
    return f"{n} {one if n == 1 else many}"


def _prov_counts(items, providers):
    names = {p["key"]: p.get("n") for p in providers if isinstance(p, dict) and p.get("key")}
    c = Counter(f.get("prov") for f, _ in items if f.get("prov"))
    return [(names.get(k) or k, n) for k, n in sorted(c.items(), key=lambda x: (-x[1], str(names.get(x[0]) or x[0])))]


def _provider_line(items, providers, verb):
    pc = _prov_counts(items, providers)
    if not pc:
        return ""
    return f"<p>{verb} " + ", ".join(f"{e(n)} {c}" for n, c in pc[:6]) + ".</p>\n"


def write_all(dist, feed, ctx, page, providers):
    """Writes /week/ and returns its URL for the sitemap"""
    now = ctx["now"]
    past, up = [], []
    for f in feed.get("recent") or []:
        w = pp._when(f) if isinstance(f, dict) and f.get("id") and f.get("mis") and f.get("veh") else None
        if w is not None and timedelta(0) <= now - w <= timedelta(days=7):
            past.append((f, w))
    for f in feed.get("launches") or []:
        w = pp._when(f) if isinstance(f, dict) and f.get("id") and f.get("mis") and f.get("veh") else None
        if w is not None and w - now <= timedelta(days=7) and now - w <= timedelta(hours=1):
            up.append((f, w))
    past.sort(key=lambda x: x[1], reverse=True)
    up.sort(key=lambda x: x[1])
    res = Counter(f.get("res") for f, _ in past)
    body = ""
    if past:
        parts = [_plural(len(past), "launch flew", "launches flew") + " in the last 7 days"]
        done = [f"{res[k]} {w}" for k, w in (("success", "succeeded"), ("partial", "partly failed"), ("failure", "failed")) if res.get(k)]
        body += f'<h2>Flown in the last 7 days</h2>\n<p class="sub">{e(parts[0])}' + (": " + e(", ".join(done)) if done else "") + ".</p>\n"
        body += pp._rows(past, ctx, "past") + "\n" + _provider_line(past, providers, "By provider:")
        rep = [(f, w) for f, w in past if f.get("vid") and __import__("launch_pages").safe(f["vid"])]
        if rep:
            body += ('<h2>Replays</h2><ul class="ul">' + "".join(
                f'<li><span class="t"><a href="{e(f["vid"])}" target="_blank" rel="noopener">{e(ctx["short_name"](f.get("mis"), f.get("veh")))}</a>'
                f'<span>{e(f.get("vsrc") or "Webcast")}</span></span></li>' for f, _ in rep) + "</ul>\n")
    else:
        body += "<h2>Flown in the last 7 days</h2>\n<p>No launch in the feed flew in the last 7 days.</p>\n"
    body += "<h2>Next 7 days</h2>\n"
    if up:
        body += (f'<p class="sub">{e(_plural(len(up), "launch is", "launches are"))} listed in the next 7 days.</p>\n' + pp._rows(up, ctx, "up") + "\n"
                 + _provider_line(up, providers, "By provider:"))
    else:
        body += "<p>No launch is listed in the next 7 days.</p>\n"
    body += ('<p><a href="/#launches">All upcoming launches</a> · <a href="/replays/">Launch replays</a> · '
             '<a href="/stats/">Statistics</a></p>\n'
             + __import__("checked").line("Launch Library 2 (The Space Devs)", ctx["generated_html"])
             + '<p class="muted">The page is rebuilt with every update of the feed and counts only what the feed lists.</p>\n')
    desc = (f"{_plural(len(past), 'rocket launch', 'rocket launches')} in the last 7 days and {_plural(len(up), 'launch', 'launches')} "
            "in the next 7, with results, replays and times.")
    out = dist / "week"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page("week", "This week in launches", desc, body, ctx, script=True, here="launches"), encoding="utf-8")
    return [SITE + "week/"]
