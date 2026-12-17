"""Replays (Phase 18 E3): /replays/, every launch of the feed's last 7 days (its `recent`) that has the provider's own webcast link
(`vid`, the feed script keeps only official streams and skips fan restreams), newest first, with a provider filter. The filter buttons are
in the markup but hidden until src/replays.js shows them, so with no script every replay is listed. Nothing here is not in the feed or
providers.json. Spanish: python replays_page.py --es writes data/es/87-replays.json."""
import html
import json
import pathlib
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent
SITE = "https://astroradar.io/"
e = html.escape
RES = {"success": "Success", "failure": "Failure", "partial": "Partial failure"}


def items(feed, providers):
    import launch_pages as lp
    out = []
    for f in feed.get("recent") or []:
        if not isinstance(f, dict) or not f.get("vid") or not lp.safe(f["vid"]) or not f.get("veh") or not f.get("id"):
            continue
        try:
            when = datetime.fromisoformat(str(f["utc"]).replace("Z", "+00:00"))
        except (KeyError, ValueError):
            continue
        # providers.json entries are keyed by "key" and named by "n" (the same as week_pages); a provider not in it keeps the feed's key
        p = next((x for x in (providers.values() if isinstance(providers, dict) else providers)
                  if isinstance(x, dict) and x.get("key") == f.get("prov")), None)
        pname = (p or {}).get("n") or (p or {}).get("name") or (f.get("pv") or {}).get("n") or "Launch provider"
        out.append((f, when, f.get("prov") or "other", pname))
    return sorted(out, key=lambda x: x[1], reverse=True)


def body(rows, ctx, pages):
    import launch_pages as lp
    if not rows:
        return ('<p class="sub">Official replays of the last 7 days of launches.</p>\n'
                "<p>No launch of the last 7 days has an official replay link in the feed right now.</p>\n"
                '<p><a href="/#launches">All launches</a></p>\n')
    provs = []
    for _f, _w, k, n in rows:
        if (k, n) not in provs:
            provs.append((k, n))
    filt = ('<div class="rp-f" id="rpFilter" role="group" aria-label="Show replays from" hidden><button class="btn" type="button" aria-pressed="true" data-prov="">All</button>'
            + "".join(f'<button class="btn" type="button" aria-pressed="false" data-prov="{e(k)}">{e(n)}</button>' for k, n in provs) + "</div>\n")
    lis = []
    for f, w, k, n in rows:
        name = e(lp.short_name(f.get("mis"), f.get("veh")))
        head = f'<a href="/launch/{e(f["id"])}/">{name}</a>' if f["id"] in pages else name
        lis.append(f'<li data-prov="{e(k)}"><span class="t">{head}<span>{e(f.get("veh") or "")} · {e(n)} · {lp.tloc(w, w.strftime("%B %d"), "d")}{(" · " + RES[f.get("res")]) if f.get("res") in RES else ""}</span></span>'
                   f'<a class="q" href="{e(f["vid"])}" target="_blank" rel="noopener">Watch the replay <span class="src">{e(f.get("vsrc") or "Webcast")}</span></a></li>')
    return (f'<p class="sub">Official replays of the last 7 days of launches, newest first.</p>\n{filt}<ul class="ul rp-l" id="rpList">{"".join(lis)}</ul>\n'
            '<p class="muted">Each link is the provider\'s own webcast as Launch Library 2 lists it; fan streams are left out. Older replays are on each provider\'s own channel.</p>\n'
            '<p><a href="/week/">This week in launches</a> · <a href="/#launches">All launches</a></p>\n')


def write_all(dist, feed, ctx, page, providers, pages=()):
    rows = items(feed, providers)
    out = dist / "replays"
    out.mkdir(parents=True, exist_ok=True)
    desc = "Official webcast replays of the last 7 days of rocket launches, newest first, with a filter by provider."
    (out / "index.html").write_text(page("replays", "Launch replays", desc, body(rows, ctx, set(pages)), ctx, here="launches", script=True,
                                         head='<script src="/replays.js" defer></script>\n'), encoding="utf-8")
    return [SITE + "replays/"]


CSS = """
/* Launch replays (replays_page.py, Phase 18 E3) */
.rp-f{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.rp-f .btn[aria-pressed=true]{background:var(--btn);color:var(--fg)}
.rp-l li{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px 16px;align-items:center}
.rp-l .q .src{color:var(--fg-3);font-weight:400;margin-left:.4em}
"""

ES = {
    "Launch replays": "Repeticiones de lanzamientos",
    "Official webcast replays of the last 7 days of rocket launches, newest first, with a filter by provider.":
        "Repeticiones oficiales de las transmisiones de los lanzamientos de los últimos 7 días, de la más nueva a la más antigua, con un filtro por proveedor.",
    "Official replays of the last 7 days of launches, newest first.": "Repeticiones oficiales de los lanzamientos de los últimos 7 días, de la más nueva a la más antigua.",
    "Official replays of the last 7 days of launches.": "Repeticiones oficiales de los lanzamientos de los últimos 7 días.",
    "No launch of the last 7 days has an official replay link in the feed right now.": "Ningún lanzamiento de los últimos 7 días tiene ahora un enlace oficial de repetición.",
    "Each link is the provider's own webcast as Launch Library 2 lists it; fan streams are left out. Older replays are on each provider's own channel.":
        "Cada enlace es la transmisión del propio proveedor tal como la lista Launch Library 2; se omiten las transmisiones de aficionados. Las repeticiones más antiguas están en el canal de cada proveedor.",
    "All": "Todos", "Show replays from": "Mostrar repeticiones de", "This week in launches": "Lanzamientos de esta semana", "Watch the replay": "Ver la repetición", "Webcast": "Transmisión", "All launches": "Todos los lanzamientos",
    "Success": "Éxito", "Failure": "Falla", "Partial failure": "Falla parcial", "Launch replays: the last 7 days": "Repeticiones: los últimos 7 días",
}

if __name__ == "__main__":
    import sys
    if "--es" in sys.argv:
        (ROOT / "data/es/87-replays.json").write_text(json.dumps({
            "_note": "Launch replays (Phase 18 E3, replays_page.py --es makes this file).", "static": ES, "exact": {},
            "patterns": []}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
