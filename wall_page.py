"""Printable launch calendar (Phase 17 D3, /wall/, src/wall.js, tests/wall.cjs, tests/test_wall_page.py): a month grid of launches to print and pin up, for Florida,
California, Texas or the world, in the visitor's own time zone or one chosen on the page (a pad's zone, or UTC). The launches (the feed's next 30 days and its flights of
the last 7) are in the page as data, a month is drawn by the script, and without the script a plain list in the pad's own time shows instead (so the page is never empty).
Print: landscape, one month to a sheet, black on white, no controls. Every word the script writes comes from the page's own markup (so Spanish is translated once, here);
month and weekday names come from Intl. Nothing is stored or sent; the zone chosen is not kept."""
import html
import json
from datetime import datetime, timezone

SITE = "https://astroradar.io/"
e = html.escape
REGIONS = (("all", "The world"), ("FL", "Florida"), ("CA", "California"), ("TX", "Texas"))


def items(feed, now, ctx):
    import launch_pages as lp
    out = []
    for kind, key in (("up", "launches"), ("re", "recent")):
        for f in (feed or {}).get(key) or []:
            if not isinstance(f, dict) or not f.get("id") or not f.get("utc"):
                continue
            pad = f.get("pad") or {}
            out.append({"id": f["id"], "n": lp.short_name(f.get("mis"), f.get("veh")), "v": str(f.get("veh") or ""), "u": f["utc"], "r": (pad.get("st") or "")[:2] if (pad.get("st") or "")[:2] in ("FL", "CA", "TX") else "x",
                        "k": kind, "tz": f.get("tz") or "UTC", "pd": pad.get("n") or "", "tbc": 1 if f.get("st") == "tbd" else 0})
    out.sort(key=lambda x: x["u"])
    return out


def plain_list(its, ctx):
    """the no script fallback: every launch with its day and time at the pad (the pad's own zone, said)"""
    import launch_pages as lp
    rows = []
    for i in its:
        if i["k"] != "up":
            continue
        when = datetime.fromisoformat(i["u"].replace("Z", "+00:00"))
        rows.append(f'<li><a href="/launch/{e(i["id"])}/">{e(i["n"])}</a> <span class="muted">{e(i["v"])} · {e(lp.pad_when(when, i["tz"], at=""))}</span></li>')
    return "<ul class=\"ul\">" + "".join(rows) + "</ul>" if rows else ""


def page_html(ctx, page, feed, now):
    its = items(feed, now, ctx)
    data = json.dumps({"l": its}, separators=(",", ":")).replace("</", "<\\/")
    opts = "".join(f'<option value="{k}">{e(t)}</option>' for k, t in REGIONS)
    body = (
        '<p class="sub">A month of launches to print and pin up. Pick a place and a time zone, then print.</p>\n'
        '<div class="wl-ctl"><label>Place<select id="wlR">' + opts + '</select></label>'
        '<label>Time zone<select id="wlZ"><option value="">Your time zone</option><option value="America/New_York">Eastern (Florida)</option><option value="America/Chicago">Central (Texas)</option>'
        '<option value="America/Los_Angeles">Pacific (California)</option><option value="UTC">UTC</option></select></label>'
        '<button class="btn pri" type="button" id="wlP">Print this calendar</button></div>\n'
        '<p class="muted" id="wlNote"></p>\n'
        '<div id="wall" class="wl" aria-live="polite"></div>\n'
        '<template id="wlT"><span data-k="none">No launches listed this month.</span><span data-k="in">Times in</span><span data-k="rule">Launch times can move. Check astroradar.io before you go.</span>'
        '<span data-k="more">more</span><span data-k="flown">Flown</span></template>\n'
        '<noscript><h2>Upcoming launches</h2>' + (plain_list(its, ctx) or '<p>No launches are listed in the next 30 days.</p>') + '<p class="muted">Times are at the pad. Turn on scripts for a printable month.</p></noscript>\n'
        f'<script type="application/json" id="wlD">{data}</script>\n'
        '<p class="muted">Launch data from Launch Library 2, as of the last update of this site. Independent of every launch provider.</p>\n')
    return page("wall", "Printable launch calendar", "A month of rocket launches to print and pin up, for Florida, California, Texas or the world, in your time zone.", body, ctx, head='<script src="/wall.js" defer></script>\n')


CSS = """.wl-ctl{display:flex;flex-wrap:wrap;gap:var(--s3);align-items:end;margin:var(--s3) 0}.wl-ctl label{display:grid;gap:4px;color:var(--fg-2);font-size:var(--t-s)}.wl-ctl select{min-height:44px;font:inherit;color:var(--fg);background:var(--surface-2);border:0;border-radius:12px;padding:0 12px}
.wl-m{margin:0 0 var(--s4)}.wl-m h2{margin:var(--s3) 0 var(--s2)}.wl-g{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));border-top:1px solid var(--line-c);border-left:1px solid var(--line-c)}
.wl-h,.wl-c{border-right:1px solid var(--line-c);border-bottom:1px solid var(--line-c);padding:4px 5px;min-width:0}.wl-h{font-size:var(--t-xs);color:var(--fg-2);text-align:center}.wl-c{min-height:84px;font-size:var(--t-xs);line-height:1.25}.wl-c.o{opacity:.45}
.wl-d{display:block;color:var(--fg-2);margin-bottom:2px}.wl-l{display:block;margin:0 0 3px;overflow-wrap:anywhere}.wl-l time{color:var(--fg-2);margin-right:4px}.wl-l.f{opacity:.7}.wl-l a{color:var(--fg);display:inline-block;min-height:24px;line-height:24px}
@media (max-width:700px){.wl-g{display:block;border:0}.wl-h,.wl-c.e,.wl-c.z{display:none}.wl-c{min-height:0;border:0;border-bottom:1px solid var(--line-c);padding:8px 0}.wl-c .wl-d{display:inline-block;margin-right:8px}.wl-l{display:inline-block;margin-right:12px}.wl-l a{min-height:44px;line-height:44px}}
@media print{@page{size:landscape;margin:10mm}.wl-ctl,#wlNote,.wl-ctl+p{display:none}.wl-m{break-after:page;margin:0}.wl-m:last-of-type{break-after:auto}.wl-g{display:grid!important;border-top:1px solid #000;border-left:1px solid #000}.wl-h,.wl-c{border:0;border-right:1px solid #000!important;border-bottom:1px solid #000!important;display:block!important}.wl-c{min-height:27mm;font-size:8pt}.wl-c.e{display:block!important}.wl-h{font-size:8pt}.wl-m h2{font-size:16pt;margin:0 0 4pt}.wl-l{display:block!important}.wl-foot{display:block!important;margin-top:4pt;font-size:8pt}}
"""


def write_all(dist, ctx, page, feed, now):
    (dist / "wall").mkdir(parents=True, exist_ok=True)
    (dist / "wall" / "index.html").write_text(page_html(ctx, page, feed, now), encoding="utf-8")
    from pathlib import Path
    (dist / "wall.js").write_text((Path(__file__).resolve().parent / "src" / "wall.js").read_text(encoding="utf-8"), encoding="utf-8")
    return [SITE + "wall/"]
