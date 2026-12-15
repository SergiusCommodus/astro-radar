"""Corrections (/corrections/, Phase 16 A6): what Astro Radar got wrong and fixed, and how often launch times move. Two parts, both honest and small:
the launches whose time moved, counted from our own change log (changes.json, written by scripts/changelog.py from Launch Library), and a hand kept list
of corrections to our own estimates (data/corrections.json, rules in docs/CORRECTIONS.md; Spanish made by scripts/make_es_corrections.py). Nothing here
is estimated: a count is a count of change log entries. In More once the page exists (always, since the hand kept list is part of the repository).
No script except launch.js for the visitor's own times; no hyphens in copy."""
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = "https://astroradar.io/"
e = html.escape


def entries():
    return json.loads((HERE / "data/corrections.json").read_text(encoding="utf-8"))["entries"]


def apply(launch_pages):
    """add the page to More (the top bar, the phone's sheet and the footer all read MORE), before About"""
    if not any(k == "corrections" for k, _, _ in launch_pages.MORE):
        m = list(launch_pages.MORE)
        i = next((n for n, x in enumerate(m) if x[0] == "about"), len(m))
        m.insert(i, ("corrections", "/corrections/", "Corrections"))
        launch_pages.MORE = tuple(m)


def _moves(ctx, lp):
    """(launches that moved, moves, scrubs, rows newest first) from the change log; rows only for launches the feed still names"""
    ch = ctx.get("changes") or {}
    names = {}
    for f in (ctx.get("feed_launches") or []):
        if isinstance(f, dict) and f.get("id"):
            names[f["id"]] = f
    n_l = n_m = n_s = 0
    rows = []
    for lid, cs in ch.items():
        mv = [c for c in cs if c.get("k") in ("slip", "scrub")]
        if not mv:
            continue
        n_l += 1
        n_m += len(mv)
        n_s += sum(1 for c in mv if c.get("k") == "scrub")
        f = names.get(lid)
        if not f:
            continue
        for c in mv:
            at = lp._iso(c.get("at"))
            line = lp.change_line(c, ctx["when_text"], True)
            if at and line:
                rows.append((at, f, line))
    rows.sort(key=lambda r: r[0], reverse=True)
    return n_l, n_m, n_s, rows


def write(dist, feed, ctx, page, lp):
    ctx = dict(ctx)
    ctx["feed_launches"] = list(feed.get("launches") or []) + list(feed.get("recent") or [])
    n_l, n_m, n_s, rows = _moves(ctx, lp)
    body = ('<p class="sub">When Astro Radar was wrong and changed, and how often launch times move. Nothing here is hidden: a fix is added, never removed.</p>\n')
    body += "<h2>Launch times that moved</h2>\n"
    if ctx.get("changes") is None:
        body += "<p>This build has no change log, so no count is shown.</p>\n"
    elif not n_m:
        body += "<p>Astro Radar saw no launch time move in the last 45 days of its change log.</p>\n"
    else:
        body += (f"<p>In the last 45 days Astro Radar saw {n_m} {'move' if n_m == 1 else 'moves'} of a launch time ({n_s} of them "
                 f"{'a scrub' if n_s == 1 else 'scrubs'}), across {n_l} {'launch' if n_l == 1 else 'launches'}. The newest are below, each with the launch's own page.</p>\n")
        if rows:
            items = []
            for at, f, line in rows[:12]:
                items.append(f'<li><a href="/launch/{e(f["id"])}/">{e(lp.page_title(f))}</a><span>{lp.live_times(e(line))}</span></li>')
            body += '<ul class="fl">' + "".join(items) + "</ul>\n"
    body += ('<p class="muted">Astro Radar checks Launch Library every 30 minutes, so a move that came and went between two checks is not counted, and a move is '
             "only as exact as the minute it was seen. Times are in your time zone.</p>\n")
    body += "<h2>Corrections to our estimates</h2>\n"
    body += ("<p>The Look Up verdict is a modeled estimate from the flight path and the sun, and it can be wrong. When a sighting or a review shows it was, we change "
             "the model, its test and this list together. Newest first.</p>\n")
    items = []
    for c in entries():
        items.append(f'<li><b>{e(c["title"])}</b> <span class="muted">{e(c["date"])}</span>'
                     f'<p><b>What was wrong.</b> {e(c["was"])}</p><p><b>What it says now.</b> {e(c["now"])}</p></li>')
    body += '<ul class="fl cor">' + "".join(items) + "</ul>\n"
    body += ('<p><a href="/about/#view">How the view is estimated</a> · <a href="https://github.com/SergiusCommodus/astro-radar/issues" target="_blank" rel="noopener">Report a mistake</a></p>\n'
             + __import__("checked").line("Launch Library 2", ctx["generated_html"]))
    desc = "Launch times that moved in the last 45 days, and the corrections Astro Radar made to its own visibility estimates, with what was wrong and what it says now."
    out = dist / "corrections"
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page("corrections", "Corrections", desc, body, ctx, script=True, here="corrections"), encoding="utf-8")
    return [SITE + "corrections/"]
