"""Satellites tonight (Phase 15 M6, /satellites/, src/satellites.js, tests/sats.test.mjs, tests/satellites.cjs, tests/test_sats_page.py): the next passes of the
International Space Station and Tiangong that can be seen from the visitor's saved ZIP code in the next three days. The orbital elements are CelesTrak's stations group,
fetched at build time with the launches (scripts/fetch_launches.py `sats`, a failed fetch keeps the last good copy marked stale) and written into this page, so the browser
fetches nothing and sends nothing: the passes are worked out on the visitor's own device with satellite.js and ORB.issPasses (src/model.js), the same rule as the ISS
pass card: the object sunlit, the sky dark (the sun 6 degrees or more below the horizon) and above 10 degrees for at least a minute. Elements over ten days old show
nothing. No ZIP shows the ZIP box and nothing is assumed. The Hubble Space Telescope is in CelesTrak's science group, not the stations group, so it is not listed. No hyphens in copy."""
import html
import json
from datetime import datetime, timezone


def _when(at):
    """the time the elements were fetched, as a time element the visitor's own zone is put into (the day alone when there is none)"""
    import gowatch
    d = _d(at)
    return gowatch.tmark_local(d, gowatch.utc_text(d, "dt"), "dt") if d else "the last update"


def _d(s):
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None


def page(feed, ctx, info_page, now):
    e = html.escape
    sats = (feed or {}).get("sats") or {}
    lst = [o for o in sats.get("list") or [] if isinstance(o, dict) and isinstance(o.get("tle"), list) and len(o["tle"]) == 2 and _d(o.get("epoch"))]
    if not lst:
        return info_page("satellites", "Satellites tonight", "The next passes of the space station and Tiangong over your ZIP code, and whether you can see them.",
                         '<p class="sub">The orbit data for the space stations is not in this build, so there are no passes to show.</p>', ctx, here="satellites")
    def when(o):
        d = _d(o["epoch"])
        return f"{d:%B} {d.day}"
    items = "".join(f'<li><b>{e(o["name"])}</b><span>orbit data from {e(when(o))}</span></li>' for o in lst)
    data = json.dumps({"list": [{"id": o["id"], "name": o["name"], "tle": o["tle"], "epoch": o["epoch"]} for o in lst], "at": sats.get("at"), "stale": bool(sats.get("stale"))},
                      separators=(",", ":")).replace("</", "<\\/")
    stale = '<p class="note">These orbit numbers are the last good copy; the newest could not be fetched.</p>\n' if sats.get("stale") else ""
    body = ('<p class="sub">When the space station and China\'s Tiangong pass over your ZIP code in the next three days, and which passes you can see.</p>\n'
            '<form class="st-f" id="stForm"><label for="stZip">Your ZIP code</label><input id="stZip" name="zip" inputmode="numeric" autocomplete="off" maxlength="10" pattern="\\s*[0-9]{5}([ \\-]?[0-9]{4})?\\s*">'
            '<button class="btn pri" type="submit">Show passes</button></form>\n'
            '<p class="note" id="stKeep">Kept only in this browser. Nothing is sent: the passes are worked out on your own device.</p>\n'
            '<div id="stOut" class="st-out" aria-live="polite"><p>Enter a ZIP code to see the passes.</p></div>\n'
            + stale +
            '<h2>How a pass is counted</h2>\n<p>A pass is when the object climbs above 10 degrees over your horizon. You can see it when it is lit by the Sun while your sky is dark, '
            'the Sun at least 6 degrees below your horizon, and it stays up for at least a minute. That is why good passes come near dawn and dusk. '
            'Orbit data more than ten days old is not used.</p>\n'
            f'<h2>Objects listed</h2>\n<ul class="st-l">{items}</ul>\n'
            + __import__("checked").line("CelesTrak", _when(sats.get("at"))) +
            '<p class="muted">Orbit data is from the stations group. Astro Radar is independent. '
            'See also <a href="/">Your sky on the main page</a>, the ISS card in <a href="/live/">Space now</a> and the '
            '<a href="/academy/course/skywatch/">Watching the sky course</a>.</p>\n'
            f'<script type="application/json" id="satData">{data}</script>')
    head = '<script src="/satellites.js" defer></script>\n'
    return info_page("satellites", "Satellites tonight", "The next passes of the space station and Tiangong over your ZIP code, and whether you can see them, worked out on your own device.",
                     body, ctx, head=head, here="satellites")


CSS = """
.st-f{display:flex;gap:12px;flex-wrap:wrap;align-items:end;margin:16px 0 8px}
.st-f label{flex:1 0 100%;font-size:var(--t-s,16px);color:var(--fg-2)}
.st-f input{min-height:44px;width:9em;padding:0 12px;border-radius:12px;border:0;background:var(--surface-2);color:var(--fg);font:inherit;font-size:16px}
.st-out{margin:8px 0 16px}
.st-pass{list-style:none;margin:0;padding:0}
.st-pass li{display:grid;gap:2px;padding:12px 0;border-top:1px solid var(--line)}
.st-pass b{font-weight:600;color:var(--fg)}
.st-pass span{color:var(--fg-2);font-size:var(--t-s,16px)}
.st-l{list-style:none;margin:0 0 16px;padding:0}
.st-l li{display:grid;gap:2px;padding:10px 0;border-top:1px solid var(--line)}
.st-l span{color:var(--fg-2);font-size:var(--t-s,16px)}
"""
