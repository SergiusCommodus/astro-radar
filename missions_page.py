"""Missions now (Phase 10 M2): /missions/, where NASA's active missions are today.

Everything on the page comes from data/missions.json, made by scripts/fetch_missions.py: each mission's distance from Earth from NASA JPL's
Horizons system, with the time it was worked out, and one NASA picture per mission, pinned by hand, with its own title, date and credit. The
build asks Horizons again (refresh below) in the deploy; a mission that fails keeps its last entry, marked as of its own time. The page moves each
distance on from its range rate while it is open (src/missions.js), for a few hours after the time it was worked out. Nothing is guessed: a mission
with no picture shows none. No hyphens in copy.
"""
import html
import json
import os
import pathlib
import shutil
import sys
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent
SITE = "https://astroradar.io/"
e = html.escape
LIVE_HOURS = 6   # the page moves a distance on from its time for this long, then stops (the straight line gets less exact)
SOURCE = "https://ssd.jpl.nasa.gov/horizons/"


def mi(km):
    """the same rule as launch_pages.mi (tests/test_missions.py checks they agree)"""
    return f"{int(km * 0.621371 + 0.5):,} mi ({int(km + 0.5):,} km)"


def lt_text(s):
    s = int(s + 0.5)
    if s < 60:
        return f"{s} s"
    if s < 3600:
        return f"{s // 60} min {s % 60} s" if s < 600 else f"{s // 60} min"
    h, m = divmod(s // 60, 60)
    return f"{h} h {m} min"


def load(path=None):
    p = pathlib.Path(path) if path else ROOT / "data/missions.json"
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return d if isinstance(d.get("missions"), list) and d["missions"] else None
    except (OSError, ValueError):
        return None


def _t(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def km_at(m, when):
    """the distance at `when`: the worked out range moved on at the range rate (the page's script does the same)"""
    dt = (when - _t(m["asof"])).total_seconds()
    return m["km"] + m["rr"] * dt


def refresh(now, committed=None):
    """a fresh record in the deploy (GitHub Actions, not in the checks, which set STATS_FETCH=0; or MISSIONS_FETCH=1): one Horizons request per mission, a failure
    keeps that mission's last entry. Locally and in tests the committed record is used as it is."""
    old = load(committed)
    on = os.environ.get("MISSIONS_FETCH") == "1" or (os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("STATS_FETCH") != "0" and os.environ.get("MISSIONS_FETCH") != "0")
    if not on or not old:
        return old
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        import fetch_missions
        rec = fetch_missions.build(now, old)
        for m in rec["missions"]:
            m["photo"] = next((o.get("photo") for o in old["missions"] if o["key"] == m["key"]), None)
        return rec if rec["missions"] else old
    except Exception as ex:
        print(f"::warning title=Missions::the refresh failed, the saved record is used: {str(ex)[:200]}")
        return old


def day_text(iso):
    t = datetime.fromisoformat(iso[:10])
    return f"{t:%B} {t.day}, {t.year}"


def time_tag(iso):
    t = _t(iso)
    return f'<time datetime="{t:%Y-%m-%dT%H:%MZ}" data-local="dt">{t:%B} {t.day}, {t:%H:%M} UTC</time>'


def card(m, now, with_photo):
    when = now if now > _t(m["asof"]) else _t(m["asof"])
    fresh = (now - _t(m["asof"])) <= timedelta(hours=LIVE_HOURS)
    km = km_at(m, when) if fresh else m["km"]
    asof = _t(m["asof"])
    ph = m.get("photo") if with_photo else None
    pic = ""
    if ph:
        pic = (f'<figure class="msn-pic"><img src="/missions/{e(ph["file"])}" width="{ph["w"]}" height="{ph["h"]}" alt="{e(ph["title"])}" loading="lazy" lang="en">'
               f'<figcaption><span lang="en">{e(ph["title"])}</span>. <span>Credit:</span> <span lang="en">{e(ph["credit"])}</span>, <span>{day_text(ph["date"])}</span>. '
               f'<a href="{e(ph["url"], quote=True)}" rel="noopener">NASA Image and Video Library</a></figcaption></figure>')
    live = f' data-km="{m["km"]:.1f}" data-rr="{m["rr"]:.6f}" data-t="{int(asof.timestamp())}"' if fresh else ""
    return (f'<li class="msn"><div class="msn-main"><h2>{e(m["name"])}</h2><p>{e(m["line"])}</p>'
            f'<p class="msn-d"><span class="msn-km"{live}>{mi(km)}</span> from Earth</p>'
            f'<p class="msn-s">One way light time: {lt_text(m["lt"])}.</p>'
            f'<p class="muted msn-src"><span>{"Worked out" if fresh else "As of"}</span> {time_tag(m["asof"])}'
            f'{"<span> and updated on this page while it is open</span>" if fresh else ""}. <span>Source:</span> <a href="{SOURCE}" rel="noopener">NASA JPL Horizons System</a>. '
            f'<a href="{e(m["page"], quote=True)}" rel="noopener">NASA\'s page for it</a>.</p></div>{pic}</li>')


def body(d, now):
    cards = "".join(card(m, now, True) for m in d["missions"])
    return ("<p class=\"sub\">Where some of NASA's active missions are right now, how far from Earth, with a NASA picture of each when we have one.</p>\n"
            f'<ul class="msnl">{cards}</ul>\n'
            f'<p class="muted">Distances are straight line from the center of the Earth, worked out by NASA\'s Horizons system for the time shown. '
            f'The list is a sample, not every mission. A mission with no picture has none we could check by hand.</p>\n')


def write_all(dist, ctx, page, now, d):
    if not d:
        return []
    out = dist / "missions"
    out.mkdir(parents=True, exist_ok=True)
    for m in d["missions"]:
        ph = m.get("photo")
        if ph and (ROOT / "data/missions" / ph["file"]).exists():
            shutil.copyfile(ROOT / "data/missions" / ph["file"], out / ph["file"])
        else:
            m["photo"] = None
    shutil.copyfile(ROOT / "src/missions.js", dist / "missions.js")
    desc = "Where NASA's active missions are today: James Webb, Voyager, New Horizons, Parker Solar Probe, Europa Clipper, Lucy and Mars, with their distance from Earth."
    (out / "index.html").write_text(page("missions", "Missions now", desc, body(d, now), ctx, here="missions", head='<script src="/missions.js" defer></script>\n'), encoding="utf-8")
    return [SITE + "missions/"]


CSS = """
/* the Missions now page (missions_page.py): plain rows on hairlines, a picture beside each on a wide screen */
.msnl{list-style:none;margin:18px 0;padding:0;max-width:900px}
.msn{display:grid;gap:12px;padding:20px 0;border-top:1px solid var(--line)}.msn h2{margin:0 0 4px;font-size:22px}.msn p{margin:6px 0}
.msn-d{font-size:20px;font-weight:600}.msn-pic{margin:0}.msn-pic img{display:block;width:100%;height:auto;max-width:420px;border-radius:12px}
.msn-pic figcaption{margin-top:6px;font-size:14px;color:var(--fg-2)}
@media(min-width:900px){.msn{grid-template-columns:minmax(0,1fr) 300px;gap:24px}.msn-pic img{max-width:300px}}
"""

ES_STATIC = {
    "Missions now": "Misiones ahora",
    "Where NASA's active missions are today: James Webb, Voyager, New Horizons, Parker Solar Probe, Europa Clipper, Lucy and Mars, with their distance from Earth.":
        "Dónde están hoy las misiones activas de la NASA: James Webb, Voyager, New Horizons, Parker Solar Probe, Europa Clipper, Lucy y Marte, con su distancia a la Tierra.",
    "Where some of NASA's active missions are right now, how far from Earth, with a NASA picture of each when we have one.":
        "Dónde están ahora algunas de las misiones activas de la NASA, a qué distancia de la Tierra, con una imagen de la NASA de cada una cuando la tenemos.",
    "from Earth": "de la Tierra",
    "Distances are straight line from the center of the Earth, worked out by NASA's Horizons system for the time shown. The list is a sample, not every mission. A mission with no picture has none we could check by hand.":
        "Las distancias son en línea recta desde el centro de la Tierra, calculadas por el sistema Horizons de la NASA para la hora indicada. La lista es una muestra, no todas las misiones. Una misión sin imagen no tiene ninguna que hayamos podido comprobar a mano.",
    "NASA JPL Horizons System": "Sistema Horizons del JPL de la NASA", "NASA's page for it": "La página de la NASA sobre la misión",
    "NASA Image and Video Library": "Biblioteca de imágenes y videos de la NASA", "Credit:": "Crédito:", "Source:": "Fuente:",
    "Worked out": "Calculado", "As of": "A las", " and updated on this page while it is open": " y actualizado en esta página mientras está abierta",
    "NASA's infrared space telescope, working about 1.5 million km from Earth on the side away from the Sun.":
        "El telescopio espacial infrarrojo de la NASA, que trabaja a unos 1.5 millones de km de la Tierra, del lado opuesto al Sol.",
    "Launched in 1977 and now in interstellar space, the farthest spacecraft from Earth.":
        "Lanzada en 1977 y ahora en el espacio interestelar, es la nave más lejana de la Tierra.",
    "Launched in 1977, it passed Jupiter, Saturn, Uranus and Neptune and is now in interstellar space.":
        "Lanzada en 1977, pasó por Júpiter, Saturno, Urano y Neptuno y ahora está en el espacio interestelar.",
    "Flew past Pluto in 2015 and a small icy body, Arrokoth, in 2019, and is still sending data from the Kuiper Belt.":
        "Pasó junto a Plutón en 2015 y junto a un pequeño cuerpo helado, Arrokoth, en 2019, y sigue enviando datos desde el cinturón de Kuiper.",
    "Flies through the Sun's outer atmosphere, closer to the Sun than any other spacecraft.":
        "Vuela por la atmósfera exterior del Sol, más cerca de él que cualquier otra nave.",
    "On its way to Jupiter to study the moon Europa, with arrival planned for 2030.":
        "En camino a Júpiter para estudiar la luna Europa; su llegada está prevista para 2030.",
    "Visiting asteroids that share Jupiter's orbit, the first mission to go to the Trojan asteroids.":
        "Visita asteroides que comparten la órbita de Júpiter; es la primera misión a los asteroides troyanos.",
    "Curiosity and Perseverance work on Mars; this is the distance to Mars itself.":
        "Curiosity y Perseverance trabajan en Marte; esta es la distancia a Marte mismo.",
    "Mars rovers": "Róvers en Marte",
}
ES_PATTERNS = [
    ["^One way light time: (?P<t>.+)\\.$", "Tiempo de la luz, en un sentido: {t}."],
]


MONTHS_ES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()


def es_table(d=None):
    st = dict(ES_STATIC)
    for m in (d or load() or {"missions": []})["missions"]:
        st[m["name"]] = m["name"] if m["name"] != "Mars rovers" else "Róvers en Marte"
        t = _t(m["asof"])
        st[f"{t:%B} {t.day}, {t:%H:%M} UTC"] = f"{t.day} de {MONTHS_ES[t.month - 1]}, {t:%H:%M} UTC"
        if m.get("photo"):
            q = datetime.fromisoformat(m["photo"]["date"])
            st[day_text(m["photo"]["date"])] = f"{q.day} de {MONTHS_ES[q.month - 1]} de {q.year}"
    return {"_note": "Missions now (missions_page.py --es makes this file). Static: text the build translates and no script writes.", "static": st,
            "exact": {}, "patterns": ES_PATTERNS}


if __name__ == "__main__":
    if "--es" in sys.argv:
        (ROOT / "data/es/81-missions.json").write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
