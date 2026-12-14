"""Astro Academy glossary (Phase 13 M4, /academy/glossary/, tests/test_glossary.py): every term the lessons teach, A to Z, one plain line each, linked to the lesson.

The meaning of a term is the lesson step that teaches it, word for word (so nothing here is new and the Spanish is the lesson's own Spanish), with the lesson's
own sources; the 25 terms on the Academy home keep their meanings checked against NASA, ESA and provider pages (academy_pages.TERMS). Only the term's name is new:
`TEACH` below lists (term, lesson slug, step number), and its Spanish names are in `NAMES_ES` (data/es/70-glossary.json is made from them)."""
import html
import json
import pathlib
import sys

import academy_lessons as AL
import academy_pages as AP

TEACH = (
    ("Thrust", "rocket-thrust", 1), ("Action and reaction", "rocket-thrust", 0), ("Nozzle", "rocket-engines", 1), ("Gas generator cycle", "rocket-engines", 2),
    ("Staged combustion", "rocket-engines", 3), ("Expander cycle", "rocket-engines", 4), ("Gimbal", "rocket-steering", 1), ("Kerosene and liquid oxygen", "rocket-fuels", 0),
    ("Liquid hydrogen", "rocket-fuels", 1), ("Methane", "rocket-fuels", 2), ("Solid propellant", "rocket-fuels", 3), ("Staging", "rocket-stages", 0),
    ("Upper stage", "rocket-stages", 3), ("Fairing", "rocket-stages", 4), ("Static fire", "rocket-building", 2), ("Rollout", "rocket-building", 3),
    ("Wet dress rehearsal", "rocket-building", 4), ("MECO", "staging", 0), ("Stage separation", "staging", 1), ("Boostback burn", "landing", 1),
    ("Entry burn", "landing", 2), ("Landing burn", "landing", 3), ("Max Q", "max-q", 2), ("Orbit", "orbit-basics", 0), ("Low Earth orbit", "orbit-basics", 2),
    ("Geostationary orbit", "sats-jobs", 4), ("Polar satellites", "sats-weather", 3), ("Lagrange points", "orbit-lagrange", 1), ("Tangential burn", "orbit-burns", 0),
    ("Transfer", "orbit-burns", 3), ("Solar wind", "weather-sun", 0), ("Sunspots", "weather-sun", 4), ("Solar flare", "weather-flares", 0), ("Coronal mass ejection", "weather-flares", 3),
    ("Aurora", "weather-aurora", 0), ("Kp and the G scale", "weather-aurora", 4), ("Space weather scales", "weather-effects", 0), ("Radio blackout", "weather-effects", 1),
    ("Radiation storm", "weather-effects", 2), ("Light year", "telescope-time", 0), ("Stretched light", "telescope-early", 0), ("Exoplanet", "exoplanets", 0),
    ("Finding planets by dips", "exoplanets", 2), ("Bending light", "exoplanets", 3), ("Big Bang", "cosmic-history", 0), ("Infrared light", "telescope-kinds", 1),
    ("X rays", "telescope-kinds", 2), ("Sky crane", "mars-landing", 3), ("Heat shield", "mars-landing", 1), ("Mars launch window", "mars-people", 0),
    ("Launch window", "count-window", 0), ("Instantaneous window", "count-window", 3), ("Hold", "count-holds", 0), ("T minus", "count-clock", 0),
    ("Go or no go poll", "count-poll", 0), ("Terminal count", "watch-numbers", 2), ("Range control", "count-poll", 4), ("GPS", "sats-gps", 0),
    ("Atomic clock", "sats-gps", 4), ("Space debris", "sats-debris", 0), ("High inclination orbit", "sites-orbit", 0), ("Downrange path", "sites-why", 3),
    ("Spacewalk", "iss-walks", 0), ("Booster landing", "spacex-reuse", 1), ("Falcon 9", "spacex-rockets", 0), ("Falcon Heavy", "spacex-rockets", 1),
    ("Starship", "spacex-rockets", 2), ("SLS", "heavy-lifters", 0), ("New Glenn", "heavy-lifters", 2), ("Vulcan", "heavy-lifters", 3), ("Electron", "small-and-european", 0),
    ("Ariane 6", "small-and-european", 2), ("Webb's mirror", "telescope-webb", 1), ("Sunshield", "telescope-webb", 3), ("Saturn V", "history-saturn", 0),
    ("Flight Director and CAPCOM", "career-control", 1), ("Pathways internships", "career-start", 1),
)
NAMES_ES = {
    "Thrust": "Empuje", "Action and reaction": "Acción y reacción", "Nozzle": "Tobera", "Gas generator cycle": "Ciclo de generador de gas", "Staged combustion": "Combustión por etapas",
    "Expander cycle": "Ciclo expansor", "Gimbal": "Cardán", "Kerosene and liquid oxygen": "Queroseno y oxígeno líquido", "Liquid hydrogen": "Hidrógeno líquido", "Methane": "Metano",
    "Solid propellant": "Propergol sólido", "Staging": "Etapas", "Upper stage": "Etapa superior", "Fairing": "Cofia", "Static fire": "Encendido estático", "Rollout": "Traslado a la plataforma",
    "Wet dress rehearsal": "Ensayo general con propergol", "MECO": "MECO", "Stage separation": "Separación de etapas", "Boostback burn": "Encendido de retorno", "Entry burn": "Encendido de entrada",
    "Landing burn": "Encendido de aterrizaje", "Max Q": "Max Q", "Orbit": "Órbita", "Low Earth orbit": "Órbita terrestre baja", "Geostationary orbit": "Órbita geoestacionaria",
    "Polar satellites": "Satélites polares", "Lagrange points": "Puntos de Lagrange", "Tangential burn": "Encendido tangencial", "Transfer": "Transferencia", "Solar wind": "Viento solar",
    "Sunspots": "Manchas solares", "Solar flare": "Llamarada solar", "Coronal mass ejection": "Eyección de masa coronal", "Aurora": "Aurora", "Kp and the G scale": "Kp y la escala G",
    "Space weather scales": "Escalas del clima espacial", "Radio blackout": "Apagón de radio", "Radiation storm": "Tormenta de radiación", "Light year": "Año luz", "Stretched light": "Luz estirada",
    "Exoplanet": "Exoplaneta", "Finding planets by dips": "Hallar planetas por caídas de brillo", "Bending light": "Luz que se curva", "Big Bang": "Big Bang", "Infrared light": "Luz infrarroja",
    "X rays": "Rayos X", "Sky crane": "Grúa aérea", "Heat shield": "Escudo térmico", "Mars launch window": "Ventana de lanzamiento a Marte", "Launch window": "Ventana de lanzamiento",
    "Instantaneous window": "Ventana instantánea", "Hold": "Pausa", "T minus": "T menos", "Go or no go poll": "Consulta de adelante o no adelante", "Terminal count": "Cuenta final",
    "Range control": "Control del campo", "GPS": "GPS", "Atomic clock": "Reloj atómico", "Space debris": "Basura espacial", "High inclination orbit": "Órbita de alta inclinación",
    "Downrange path": "Camino de vuelo", "Spacewalk": "Caminata espacial", "Booster landing": "Aterrizaje del propulsor", "Falcon 9": "Falcon 9", "Falcon Heavy": "Falcon Heavy",
    "Starship": "Starship", "SLS": "SLS", "New Glenn": "New Glenn", "Vulcan": "Vulcan", "Electron": "Electron", "Ariane 6": "Ariane 6", "Webb's mirror": "El espejo del Webb",
    "Sunshield": "Parasol", "Saturn V": "Saturno V", "Flight Director and CAPCOM": "Director de vuelo y CAPCOM", "Pathways internships": "Prácticas Pathways",
    "Glossary": "Glosario",
}


HOME = {  # the Academy home's own terms: the lesson that teaches each (checked by tests/test_glossary.py)
    "abort": "staging", "apogee-perigee": "orbit-kepler", "booster": "landing", "fairing": "rocket-stages", "geo": "sats-jobs", "go-no-go": "count-poll",
    "seco": "staging", "upper-stage": "rocket-stages", "drone-ship": "landing", "gto": "sats-jobs", "hold": "count-holds", "iss": "the-iss",
    "launch-window": "count-window", "leo": "orbit-basics", "look-up": "watch-numbers", "max-q": "max-q", "meco": "staging", "orbit": "orbit",
    "polar-orbit": "sites-orbit", "rtls": "landing", "scrub": "count-holds", "sound-delay": "watch-sound", "staging": "staging", "t-minus": "count-clock",
    "twilight-jellyfish": "watch-sound",
}


def terms():
    """[(id, name, meaning, [lesson slugs])] A to Z: the Academy home's 25 terms and every taught term"""
    by_slug = {l["slug"]: l for l in AL.ALL}
    out = [(tid, term, meaning, [HOME[tid]]) for tid, term, meaning, rel in AP.TERMS]
    have = {t[1].lower() for t in out}
    for name, slug, i in TEACH:
        if name.lower() in have:
            continue
        step = by_slug[slug]["steps"][i]
        out.append((AP_id(name), name, step[1], [slug]))
    return sorted(out, key=lambda t: t[1].lower())


def AP_id(name):
    import re
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def page(ctx, info_page):
    e = html.escape
    by_slug = {l["slug"]: l for l in AL.ALL}
    ts = terms()
    letters = sorted({t[1][0].upper() for t in ts})
    jump = '<nav class="gl-az" aria-label="Jump to a letter">' + "".join(f'<a href="#g-{l}">{l}</a>' for l in letters) + "</nav>"
    rows, cur = [], ""
    for tid, name, meaning, rel in ts:
        if name[0].upper() != cur:
            cur = name[0].upper()
            rows.append(f'<h2 class="gl-l" id="g-{cur}">{cur}</h2>')
        links = ", ".join(f'<a href="/academy/{e(s)}/">{e(by_slug[s]["title"])}</a>' for s in rel if s in by_slug)
        rows.append(f'<div class="gl-t"><dt id="{e(tid)}">{e(name)}</dt><dd>{e(meaning)}<span class="rel">Learn it in {links}</span></dd></div>')
    body = ('<p><button class="btn" type="button" data-sharebtn data-share="Share" data-copy="Copy link" data-copied="Link copied" hidden>Share</button></p>\n'
            f'<p class="sub">{len(ts)} words from the lessons, A to Z, each in one line and linked to the lesson that teaches it.</p>\n{jump}\n<dl class="gl2">\n'
            + "\n".join(rows) + "\n</dl>\n<p class=\"note\">Each line is the lesson's own, with that lesson's sources. Progress is kept only in this browser.</p>\n")
    return info_page("academy/glossary", "Glossary", "Space words from the Astro Academy lessons, A to Z, each in one line and linked to the lesson that teaches it.", body, ctx, here="academy", head='<script src="/academy.js" defer></script>\n')


CSS = """
.gl-az{display:flex;flex-wrap:wrap;gap:4px;margin:12px 0 16px}
.gl-az a{display:inline-flex;align-items:center;justify-content:center;min-width:44px;min-height:44px;border-radius:12px;background:var(--surface-2);color:var(--fg);text-decoration:none;font-weight:600}
.gl2{margin:0}
.gl-l{margin:28px 0 4px;color:var(--ac-academy)}
.gl-t{padding:12px 0;border-top:1px solid var(--line-c)}
.gl-t dt{font-weight:600;font-size:17px;color:var(--fg)}
.gl-t dd{margin:4px 0 0;color:var(--fg-2);max-width:68ch}
.gl-t .rel{display:block;margin-top:6px;font-size:14px;color:var(--fg-3)}
.gl-t .rel a{position:relative}
.gl-t .rel a::after{content:"";position:absolute;left:-4px;right:-4px;top:50%;height:44px;transform:translateY(-50%)}
"""


def es_table():
    names = {k: v for k, v in NAMES_ES.items()}
    return {"_note": "Academy glossary term names (academy_glossary.py --es makes this file).", "exact": names, "patterns": [], "words": {}}


if __name__ == "__main__" and "--es" in sys.argv:
    pathlib.Path(__file__).resolve().parent.joinpath("data/es/70-glossary.json").write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
