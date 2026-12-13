"""Sky events (Phase 10 M1): /sky-events/ and one quiet line on Next when an event is near. Written by launch_pages.build_pages, no script on the page.

Every date comes from data/skyevents.json, copied from the International Meteor Organization's calendar (meteor showers), NASA's eclipse pages and the
US Naval Observatory's moon phase service, each event with its source and the day it was checked (research and gaps: docs/ACADEMY.md style notes in
docs/SKYEVENTS.md). Nothing is computed or guessed here. Plainly missing, and said on the page: planet line ups and conjunctions (no NASA or USNO page
with a static list was found), and eclipse times for the visitor's ZIP (NASA's pages give regions only, and the Besselian elements for a local time are
not in the data). Times are shown in the visitor's own zone by launch.js (`<time data-local>`), written in UTC. No hyphens in copy."""
import html
import json
import pathlib
import re
from datetime import datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parent
SITE = "https://astroradar.io/"
e = html.escape


def nh(t):
    """no hyphens in copy: one between letters or digits becomes a space (as elsewhere on the site)"""
    return re.sub(r"(?<=[A-Za-z0-9])-(?=[A-Za-z0-9])", " ", t)
NEAR_DAYS = 7  # an event this close shows on Next
MONTHS = "January February March April May June July August September October November December".split()
# the constellation each shower is named for (a plain fact of the names; the radiant's position is in the data)
RADIANT = {"Quadrantids": "Bootes", "Lyrids": "Lyra", "April Lyrids": "Lyra", "Eta Aquariids": "Aquarius", "Perseids": "Perseus", "Orionids": "Orion",
           "Leonids": "Leo", "Geminids": "Gemini", "Ursids": "Ursa Minor", "Draconids (October)": "Draco", "Southern Delta Aquariids": "Aquarius"}
ALLOWED = ("www.imo.net", "eclipse.gsfc.nasa.gov", "science.nasa.gov", "www.nasa.gov", "aa.usno.navy.mil", "www.amsmeteors.org")


def load(path=None):
    p = pathlib.Path(path) if path else ROOT / "data/skyevents.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _dt(day, utc=None):
    """a meteor shower's peak: the date and, when the IMO gives an hour, the time in UTC (noon when it gives none, shown as a date only)"""
    hh, mm = (int(utc[:2]), int(utc[3:5])) if utc else (12, 0)
    return datetime.fromisoformat(day).replace(hour=hh, minute=mm, tzinfo=timezone.utc)


def meteor_look(m):
    n = m["name"]
    c = RADIANT.get(n)
    where = f" They seem to come from the direction of {c}." if c else ""
    return ("Lie back, look at the open sky and give your eyes 20 minutes to adjust, away from city lights; the hours after midnight are best." + where)


def events(d):
    """every event as {when: aware UTC datetime, day: bool (no useful time), kind, title, line, look, source, stitle}, soonest first"""
    out = []
    for m in d.get("meteors", []):
        out.append(dict(when=_dt(m["peak"], m.get("utc")), kind="meteor", title=f"{m['name']} meteor shower peaks",
                        line=f"Up to about {m['rate']} an hour under a dark sky, at best.", note=nh(m.get("note", "")),
                        look=meteor_look(m), source=m["source"], stitle=m["title"], exact=bool(m.get("utc"))))
    for x in d.get("eclipses", []):
        t = x["greatest_utc"].split()[0]
        when = datetime.fromisoformat(f"{x['date']}T{t}").replace(tzinfo=timezone.utc)
        solar = "solar" in x["kind"]
        pen = "penumbral" in x["kind"]
        look = ("Never look at the Sun without proper eclipse glasses." if solar else
                ("A penumbral eclipse is a faint shading of the Moon that is hard to notice; look at the Moon and compare it with a night near it." if pen
                 else "Look at the Moon; no special equipment is needed."))
        out.append(dict(when=when, kind="eclipse", title=f"{x['kind'].capitalize()} eclipse", line="", note=nh(f"Seen from: {x['visible']}. From the US: {x['us']}"),
                        look=look, source=x["source"], stitle=x["title"], exact=True))
    for p in d.get("moon", []):
        when = datetime.fromisoformat(p["utc"]).replace(tzinfo=timezone.utc)
        new = p["phase"] == "new"
        out.append(dict(when=when, kind="moon", title="New Moon" if new else "Full Moon",
                        line="The Moon is dark all night, so faint things such as the Milky Way and meteors show best." if new
                        else "The Moon is bright and up all night: it rises near sunset in the east and sets near sunrise.",
                        look="Best night for faint sights." if new else "Look east at sunset to see it rise.", note="", source=p["source"], stitle=p["title"], exact=True))
    return sorted(out, key=lambda v: v["when"])


def upcoming(d, now, days=None):
    """events from today on (the day of an event with no time counts all day), within days when given"""
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    ev = [v for v in events(d) if v["when"] >= start]
    if days is not None:
        ev = [v for v in ev if v["when"] <= now + timedelta(days=days)]
    return ev


def next_line(d, now):
    """the one quiet line for Next: the soonest meteor shower or eclipse within NEAR_DAYS (moon phases are on the page, not worth a line); '' when none"""
    if not d:
        return ""
    ev = [v for v in upcoming(d, now, NEAR_DAYS) if v["kind"] in ("meteor", "eclipse") and v["title"] != "Penumbral lunar eclipse"]
    if not ev:
        return ""
    v = ev[0]
    day = f"{MONTHS[v['when'].month - 1]} {v['when'].day}"
    return f'<a class="skyline" href="/sky-events/">{e(v["title"])}, {e(day)}. How to watch</a>'


def time_tag(v):
    iso = v["when"].strftime("%Y-%m-%dT%H:%MZ")
    if v["exact"]:
        return f'<time datetime="{iso}" data-local="dt">{v["when"].strftime("%B")} {v["when"].day}, {v["when"].strftime("%H:%M")} UTC</time>'
    return f'<time datetime="{iso[:10]}" data-local="d">{MONTHS[v["when"].month - 1]} {v["when"].day}</time>'


def body(d, now):
    ev = upcoming(d, now)
    rows = []
    for v in ev:
        rows.append(f'<li class="sev"><h3>{e(v["title"])}</h3><p class="when">{time_tag(v)}</p><p>{e(v["line"])}{(" " if v["line"] else "") + (f'<span lang="en">{e(v["note"])}</span>' if v["note"] else "")}</p>'
                    f'<p><strong>How to look:</strong> {e(v["look"])}</p><p class="muted">Source: <a href="{e(v["source"], quote=True)}" rel="noopener" lang="en">{e(v["stitle"])}</a></p></li>')
    checked = d.get("checked", "")
    return (
        '<p class="sub">Meteor showers, eclipses and the Moon\'s phases for the coming year, with how to look. Dates are from the International Meteor '
        "Organization, NASA and the US Naval Observatory.</p>\n"
        f'<ul class="sevl">{"".join(rows)}</ul>\n'
        "<h2>What is not here yet</h2>\n"
        "<p>Planet line ups and conjunctions are not listed, because we found no NASA or Naval Observatory list of them to copy from, and we do not guess dates. "
        "Eclipse pages from NASA name the regions that see each eclipse, not the time at your ZIP code, so we say only where each one is seen.</p>\n"
        f'<p class="muted">Dates last checked {e(checked)}.</p>\n'
        "<p class=\"muted\">A meteor shower's rate is its best case under a very dark sky; city lights and the Moon show far fewer. The Moon's phase times are in your own time zone.</p>\n")


def write_all(dist, ctx, page, now, path=None):
    d = load(path)
    if not d:
        return []
    out = dist / "sky-events"
    out.mkdir(parents=True, exist_ok=True)
    desc = "Meteor showers, eclipses and Moon phases for the coming year, each with how to look and where the date comes from."
    (out / "index.html").write_text(page("sky-events", "Sky events", desc, body(d, now), ctx, here="sky-events"), encoding="utf-8")
    return [SITE + "sky-events/"]


CSS = """
/* the Sky events page (skyevents_page.py): plain rows on hairlines */
.sevl{list-style:none;margin:18px 0;padding:0;display:grid;gap:0;max-width:760px}
.sev{padding:18px 0;border-top:1px solid var(--line)}.sev h3{margin:0 0 4px;font-size:20px}.sev p{margin:6px 0}.sev .when{color:var(--fg-2)}
.skyline{display:block;margin:10px 0 0;font-size:14px;color:var(--fg-2)}
"""


CONST_ES = {"Bootes": "Boyero", "Lyra": "Lira", "Aquarius": "Acuario", "Perseus": "Perseo", "Orion": "Orión", "Leo": "Leo", "Gemini": "Géminis",
            "Ursa Minor": "la Osa Menor", "Draco": "Dragón"}
MONTHS_ES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
STATIC_ES = {
    "Sky events": "Eventos del cielo",
    "Meteor showers, eclipses and the Moon's phases for the coming year, with how to look. Dates are from the International Meteor Organization, NASA and the US Naval Observatory.":
        "Lluvias de meteoros, eclipses y fases de la Luna del próximo año, con cómo mirar. Las fechas vienen de la Organización Internacional de Meteoros, la NASA y el Observatorio Naval de EE. UU.",
    "Meteor showers, eclipses and Moon phases for the coming year, each with how to look and where the date comes from.":
        "Lluvias de meteoros, eclipses y fases de la Luna del próximo año, cada una con cómo mirar y de dónde viene la fecha.",
    "How to look:": "Cómo mirar:", "Source:": "Fuente:", "What is not here yet": "Lo que aún no está aquí",
    "Planet line ups and conjunctions are not listed, because we found no NASA or Naval Observatory list of them to copy from, and we do not guess dates. Eclipse pages from NASA name the regions that see each eclipse, not the time at your ZIP code, so we say only where each one is seen.":
        "No listamos alineaciones ni conjunciones de planetas, porque no encontramos una lista de la NASA ni del Observatorio Naval de donde copiarlas, y no adivinamos fechas. Las páginas de eclipses de la NASA nombran las regiones donde se ve cada eclipse, no la hora en tu código postal, así que solo decimos dónde se ve cada uno.",
    "A meteor shower's rate is its best case under a very dark sky; city lights and the Moon show far fewer. The Moon's phase times are in your own time zone.":
        "La tasa de una lluvia de meteoros es su mejor caso bajo un cielo muy oscuro; las luces de la ciudad y la Luna muestran muchos menos. Las horas de las fases de la Luna están en tu propia zona horaria.",
    "New Moon": "Luna nueva", "Full Moon": "Luna llena",
    "The Moon is dark all night, so faint things such as the Milky Way and meteors show best.": "La Luna no se ve en toda la noche, así que lo tenue, como la Vía Láctea y los meteoros, se ve mejor.",
    "The Moon is bright and up all night: it rises near sunset in the east and sets near sunrise.": "La Luna brilla toda la noche: sale por el este cerca del atardecer y se pone cerca del amanecer.",
    "Best night for faint sights.": "La mejor noche para ver cosas tenues.", "Look east at sunset to see it rise.": "Mira hacia el este al atardecer para verla salir.",
    "Lie back, look at the open sky and give your eyes 20 minutes to adjust, away from city lights; the hours after midnight are best.":
        "Recuéstate, mira el cielo abierto y dale a tus ojos 20 minutos para adaptarse, lejos de las luces de la ciudad; las horas después de medianoche son las mejores.",
    "Never look at the Sun without proper eclipse glasses.": "Nunca mires el Sol sin gafas de eclipse adecuadas.",
    "A penumbral eclipse is a faint shading of the Moon that is hard to notice; look at the Moon and compare it with a night near it.":
        "Un eclipse penumbral es un leve oscurecimiento de la Luna difícil de notar; mira la Luna y compárala con otra noche cercana.",
    "Look at the Moon; no special equipment is needed.": "Mira la Luna; no hace falta equipo especial.",
    "Annular solar eclipse": "Eclipse solar anular", "Total solar eclipse": "Eclipse solar total", "Penumbral lunar eclipse": "Eclipse lunar penumbral",
    "IMO 2027 Meteor Shower Calendar (PDF)": "Calendario de lluvias de meteoros de la IMO 2027 (PDF)",
    "NASA - Eclipses During 2027": "NASA: eclipses durante 2027",
}


def es_table(d, now=None):
    """exact: every string the page writes from the data (dates, titles, sources) with its Spanish; the notes are the sources' own English and carry lang=en"""
    ex = dict(STATIC_ES)
    c = d.get("checked", "")
    ex[f"Dates last checked {c}."] = f"Fechas revisadas por última vez el {c}."
    def date(v):
        w = v["when"]
        return f"{MONTHS[w.month - 1]} {w.day}", f"{w.day} de {MONTHS_ES[w.month - 1]}"
    for v in events(d):
        en, es = date(v)
        if v["exact"]:
            t = v["when"].strftime("%H:%M")
            ex[f"{en}, {t} UTC"] = f"{es}, {t} UTC"
        ex[en] = es
        if v["kind"] in ("meteor", "eclipse") and v["title"] in ex:
            ex[f"{v['title']}, {en}. How to watch"] = f"{ex[v['title']]}, {es}. Cómo mirar"   # the one line on Next
        if v["kind"] == "meteor":
            n = v["title"][:-len(" meteor shower peaks")]
            ex[v["title"]] = f"Máximo de las {n}"
            rate = v["line"][len("Up to about "):-len(" an hour under a dark sky, at best.")]
            ex[v["line"]] = f"Hasta unas {rate.replace(' to ', ' a ').replace(' and ', ' y ')} por hora bajo un cielo oscuro, en el mejor caso."
            for c, ce in CONST_ES.items():
                if v["look"].endswith(f"direction of {c}."):
                    ex[v["look"]] = STATIC_ES["Lie back, look at the open sky and give your eyes 20 minutes to adjust, away from city lights; the hours after midnight are best."] + f" Parecen venir de la dirección de {ce}."
        ex[v["stitle"]] = ex.get(v["stitle"], v["stitle"] if v["kind"] != "moon" else ex.get(v["stitle"], v["stitle"]))
    for t in {v["stitle"] for v in events(d)}:
        ex.setdefault(t, SRC_ES(t))
    return {"_note": "Sky events (skyevents_page.py --es makes this file). Static: page text the build translates and no script writes, so it stays out of es.js.", "static": ex, "exact": {}, "patterns": []}


def SRC_ES(t):
    t = t.replace("USNO Astronomical Applications API, moon phases for", "API de Aplicaciones Astronómicas del USNO, fases de la Luna de")
    t = t.replace("(times UT as the service states)", "(horas UT como las indica el servicio)")
    t = t.replace("USNO Astronomical Applications, Moon Phases 2026 (UT1)", "Aplicaciones Astronómicas del USNO, fases de la Luna 2026 (UT1)")
    t = t.replace("IMO 2026 Meteor Shower Calendar", "Calendario de lluvias de meteoros de la IMO 2026").replace("NASA What's Up: December 2026", "NASA, qué ver en diciembre de 2026")
    t = t.replace("Table 6 and shower descriptions", "tabla 6 y descripciones").replace("Table 6 and October to December notes", "tabla 6 y notas de octubre a diciembre")
    return t


if __name__ == "__main__":
    import sys
    if "--es" in sys.argv:
        (ROOT / "data/es/80-skyevents.json").write_text(json.dumps(es_table(load()), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
