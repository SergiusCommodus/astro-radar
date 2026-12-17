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
    ("Artemis Accords", "moon-why", 3), ("Orion", "moon-ships", 3), ("Translunar injection", "moon-flight", 2), ("Splashdown", "moon-flight", 5),
    ("Asteroid belt", "rock-where", 0), ("Kuiper Belt", "rock-where", 3), ("Oort Cloud", "rock-where", 4), ("Comet tail", "rock-what", 4),
    ("Near Earth object", "rock-watch", 0), ("Planetary defense", "rock-watch", 3), ("Transit method", "exo-find", 0), ("Radial velocity", "exo-find", 1),
    ("Coronagraph", "exo-find", 2), ("Microlensing", "exo-find", 3), ("Super Earth", "exo-kinds", 2), ("Habitable zone", "exo-kinds", 3),
    ("Space station", "station-what", 0), ("Skylab", "station-what", 2), ("Mir", "station-what", 5), ("Tiangong", "station-tiangong", 0), ("EMU", "walk-suit", 0), ("Neutral buoyancy", "walk-train", 1), ("Prebreathing", "walk-out", 0), ("Airlock", "walk-out", 2), ("Tether", "walk-out", 4), ("SAFER", "walk-out", 5), ("Nozzle throat", "eng-liquid", 2), ("Thrust vector control", "eng-steer", 3), ("Vacuum thrust", "eng-rs25", 3), ("Ion engine", "eng-ion", 0), ("Xenon", "eng-ion", 1), ("Node", "iss-m-nodes", 0), ("Cupola", "iss-m-nodes", 3), ("Truss", "iss-m-truss", 0), ("Roll out solar array", "iss-m-truss", 5), ("Canadarm2", "iss-m-arm", 0), ("Phase", "phases-why", 1), ("Tidally locked", "phases-face", 1), ("Umbra", "eclipse-how", 2), ("Penumbra", "eclipse-how", 2), ("Eclipse season", "eclipse-how", 4), ("Totality", "eclipse-how", 5), ("Pass", "sky-pass", 2), ("Elevation", "sky-pass", 3), ("Inclination", "sky-pass", 4), ("Above the Horizon", "sky-find", 1), ("AR View", "sky-find", 3), ("Space agency", "agency-who", 0), ("Intergovernmental organization", "agency-who", 3), ("Spaceport", "agency-sites", 0), ("International Partners", "agency-together", 0), ("Fragmentation", "deb-what", 3), ("Conjunction", "deb-dodge", 0), ("Collision avoidance maneuver", "deb-dodge", 2), ("Passivation", "deb-rules", 1), ("Graveyard orbit", "deb-rules", 3), ("Kessler syndrome", "deb-remove", 0), ("Sun synchronous orbit", "eye-sync", 1), ("Lightning Mapper", "eye-weather", 3), ("Landsat", "eye-land", 0), ("EPIC", "eye-whole", 2), ("Ground pixel", "eye-sharp", 0),
    ("Airbag landing", "mm-airbags", 1), ("Sol", "mm-sol", 0), ("Light time", "mm-delay", 0), ("Relay orbiter", "mm-delay", 1), ("Deep Space Network", "mm-delay", 3),     ("Drogue parachute", "land-chutes", 1), ("Retrieval ship", "land-chutes", 4), ("Refurbishment", "land-reuse", 2), ("Autonomous landing", "land-runway", 2), ("Hop test", "land-europe", 3),
    ("Spectrograph", "jwst-team", 1), ("Halo orbit", "jwst-trip", 3), ("Actuator", "jwst-unfold", 4), ("Nuclear fusion", "sun-inside", 1), ("Photosphere", "sun-inside", 3), ("Corona", "sun-inside", 4), ("Active region", "sun-spots", 2), ("Solar maximum", "sun-spots", 5), ("Magnetic reconnection", "sun-blasts", 0), ("Supernova", "bh-death", 2), ("Neutron star", "bh-pulsar", 0), ("Pulsar", "bh-pulsar", 2), ("Event horizon", "bh-horizon", 1), ("Accretion disk", "bh-horizon", 3), ("Gravitational wave", "bh-waves", 0), ("Soft landing", "rover-moon", 0), ("Rover", "rover-moon", 1), ("Relay satellite", "rover-farside", 1), ("Panorama", "rover-venus", 3), ("Rotorcraft", "rover-titan", 3), ("Hibernation", "rover-small", 2), ("Mission specialist", "pioneer-women", 3), ("Human computer", "pioneer-langley", 0), ("Trajectory", "pioneer-langley", 2), ("Payload specialist", "pioneer-world", 0), ("Oxidizer", "fuel-pair", 0), ("Specific impulse", "fuel-pair", 1), ("Binder", "fuel-solid", 0), ("Density", "fuel-kero", 2), ("Cryogenic", "fuel-hydro", 0), ("Hypergolic propellants", "fuel-hyper", 0), ("Parking orbit", "xfer-parking", 0), ("Circularize", "xfer-gto", 3), ("Plane change", "xfer-tilt", 3), ("Gravity assist", "xfer-assist", 1), ("Free return trajectory", "xfer-moon", 2), ("Sabatier reactor", "life-air", 1), ("Vacuum distillation", "life-water", 3), ("Thermostabilized food", "life-food", 0), ("Radiator", "life-heat", 3), ("Solar particle event", "life-shield", 0), ("Dosimeter", "life-shield", 3),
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
    "Sunshield": "Parasol", "Saturn V": "Saturno V", "Artemis Accords": "Acuerdos Artemis", "Orion": "Orion", "Translunar injection": "Inyección translunar", "Splashdown": "Amerizaje", "Asteroid belt": "Cinturón de asteroides",
    "Kuiper Belt": "Cinturón de Kuiper", "Oort Cloud": "Nube de Oort", "Comet tail": "Cola de un cometa", "Near Earth object": "Objeto cercano a la Tierra", "Planetary defense": "Defensa planetaria",
    "Transit method": "Método del tránsito", "Radial velocity": "Velocidad radial", "Coronagraph": "Coronógrafo", "Microlensing": "Microlente", "Super Earth": "Supertierra", "Habitable zone": "Zona habitable", "Space station": "Estación espacial", "Skylab": "Skylab", "Mir": "Mir", "Tiangong": "Tiangong", "EMU": "EMU", "Neutral buoyancy": "Flotabilidad neutra", "Prebreathing": "Prerrespiración", "Airlock": "Esclusa de aire", "Tether": "Amarre", "SAFER": "SAFER", "Nozzle throat": "Garganta de la tobera", "Thrust vector control": "Control del vector de empuje", "Vacuum thrust": "Empuje en el vacío", "Ion engine": "Motor iónico", "Xenon": "Xenón", "Node": "Nodo", "Cupola": "Cupola", "Truss": "Armadura", "Roll out solar array": "Panel solar enrollable", "Canadarm2": "Canadarm2", "Phase": "Fase", "Tidally locked": "Acoplada por marea", "Umbra": "Umbra", "Penumbra": "Penumbra", "Eclipse season": "Temporada de eclipses", "Totality": "Totalidad", "Pass": "pass", "Elevation": "elevation", "Inclination": "inclination", "Above the Horizon": "Above the Horizon", "AR View": "AR View", "Space agency": "agencia espacial", "Intergovernmental organization": "organización intergubernamental", "Spaceport": "puerto espacial", "International Partners": "socios internacionales", "Fragmentation": "Fragmentación", "Conjunction": "Conjunción", "Collision avoidance maneuver": "Maniobra para evitar una colisión", "Passivation": "Pasivación", "Graveyard orbit": "Órbita cementerio", "Kessler syndrome": "Síndrome de Kessler", "Sun synchronous orbit": "Órbita sincrónica con el Sol", "Lightning Mapper": "Mapeador de rayos", "Landsat": "Landsat", "EPIC": "EPIC", "Ground pixel": "Píxel en el suelo", "Artemis Accords": "Acuerdos Artemis",
    "Flight Director and CAPCOM": "Director de vuelo y CAPCOM", "Pathways internships": "Prácticas Pathways",
    "Airbag landing": "Aterrizaje con bolsas de aire", "Sol": "Sol marciano", "Light time": "Tiempo de la luz", "Relay orbiter": "Orbitador de retransmisión", "Deep Space Network": "Red del Espacio Profundo",
    "Drogue parachute": "Paracaídas de arrastre", "Retrieval ship": "Barco de recuperación", "Refurbishment": "Reacondicionamiento", "Autonomous landing": "Aterrizaje autónomo", "Hop test": "Prueba de salto",
    "Glossary": "Glosario",
    "Spectrograph": "Espectrógrafo", "Halo orbit": "Órbita de halo", "Actuator": "Actuador", "Nuclear fusion": "Fusión nuclear", "Photosphere": "Fotosfera", "Corona": "Corona", "Active region": "Región activa", "Solar maximum": "Máximo solar", "Magnetic reconnection": "Reconexión magnética", "Supernova": "Supernova", "Neutron star": "Estrella de neutrones", "Pulsar": "Púlsar", "Event horizon": "Horizonte de sucesos", "Accretion disk": "Disco de acreción", "Gravitational wave": "Onda gravitacional", "Soft landing": "Aterrizaje suave", "Rover": "Rover", "Relay satellite": "Satélite de retransmisión", "Panorama": "Panorámica", "Rotorcraft": "Aerogiro", "Hibernation": "Hibernación", "Mission specialist": "Especialista de misión", "Human computer": "Computadora humana", "Trajectory": "Trayectoria", "Payload specialist": "Especialista de carga útil", "Oxidizer": "Oxidante", "Specific impulse": "Impulso específico", "Binder": "Aglutinante", "Density": "Densidad", "Cryogenic": "Criogénico", "Hypergolic propellants": "Propelentes hipergólicos", "Parking orbit": "Órbita de estacionamiento", "Circularize": "Circularizar", "Plane change": "Cambio de plano", "Gravity assist": "Asistencia gravitatoria", "Free return trajectory": "Trayectoria de retorno libre", "Sabatier reactor": "Reactor Sabatier", "Vacuum distillation": "Destilación al vacío", "Thermostabilized food": "Comida termoestabilizada", "Radiator": "Radiador", "Solar particle event": "Evento de partículas solares", "Dosimeter": "Dosímetro",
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
            if rows:
                rows.append("</dl>")
            rows.append(f'<h2 class="gl-l" id="g-{cur}">{cur}</h2>\n<dl class="gl2">')
        links = ", ".join(f'<a href="/academy/{e(s)}/">{e(by_slug[s]["title"])}</a>' for s in rel if s in by_slug)
        rows.append(f'<div class="gl-t"><dt id="{e(tid)}">{e(name)}</dt><dd>{e(meaning)}<span class="rel">Learn it in {links}</span></dd></div>')
    body = ('<p><a class="btn" href="/academy/flashcards/">Practice with flashcards</a> <button class="btn" type="button" data-sharebtn data-share="Share" data-copy="Copy link" data-copied="Link copied" hidden>Share</button></p>\n'
            f'<p class="sub">{len(ts)} words from the lessons, A to Z, each in one line and linked to the lesson that teaches it.</p>\n{jump}\n'
            + "\n".join(rows) + "\n</dl>\n<p class=\"note\">Each line is the lesson's own, with that lesson's sources. Progress is kept only in this browser.</p>\n")
    import json
    ld = {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "Astro Academy glossary", "url": "https://astroradar.io/academy/glossary/", "inLanguage": "en",
          "hasDefinedTerm": [{"@type": "DefinedTerm", "name": name, "description": meaning, "url": f"https://astroradar.io/academy/glossary/#{tid}", "inDefinedTermSet": "https://astroradar.io/academy/glossary/"}
                             for tid, name, meaning, rel in ts]}
    ldh = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>\n"
    return info_page("academy/glossary", "Glossary", "Space words from the Astro Academy lessons, A to Z, each in one line and linked to the lesson that teaches it.", body, ctx, here="academy", head='<script src="/academy.js" defer></script>\n' + ldh)


def flash_page(ctx, info_page):
    """/academy/flashcards/: a short round of the glossary's own words. The words are in the markup (no request); src/flashcards.js runs the round in this browser."""
    e = html.escape
    items = "".join(f'<li data-t="{e(name)}" data-l="{e(rel[0])}">{e(name)}<span>{e(meaning)}</span></li>' for tid, name, meaning, rel in terms())
    body = ('<p class="sub">Flip a card, then say whether you knew it. A round is 10 words. A word you knew comes back to review after 1, 3, 7 and then 21 days; one you did not, tomorrow. Kept only in this browser, with no score.</p>\n'
            '<div class="fc-bar" id="fcBar" hidden><button class="btn" type="button" data-m="all" aria-pressed="true">All words</button>'
            '<button class="btn" type="button" data-m="seen" aria-pressed="false">Only lessons I opened</button>'
            '<button class="btn" type="button" data-m="due" aria-pressed="false">Due for review (0)</button></div>\n'
            '<div class="fc" id="fcApp" hidden aria-live="polite"></div>\n'
            f'<ul id="fcData" hidden>{items}</ul>\n'
            '<noscript><p>Flashcards need JavaScript. The <a href="/academy/glossary/">glossary</a> has every word.</p></noscript>\n'
            '<p><a class="btn" href="/academy/glossary/">Glossary</a> <a class="btn" href="/academy/">Astro Academy</a></p>\n')
    return info_page("academy/flashcards", "Flashcards", "A short round of space words from the Astro Academy lessons: flip a card and say whether you knew it.", body, ctx, here="academy",
                     head='<script src="/flashcards.js" defer></script>\n')


CSS = """
.offnote{margin:0 0 14px;padding:10px 14px;border-radius:12px;background:var(--surface-2);font-size:15px;color:var(--fg-2)}
.fc-bar{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
.fc-bar .btn[aria-pressed="true"]{background:var(--ac-academy);color:var(--bg);font-weight:600}
.fc{max-width:560px;margin:8px 0 20px}
.fc-n{margin:0 0 8px;font-size:14px;color:var(--fg-2)}
.fc-card{display:flex;flex-direction:column;justify-content:center;min-height:200px;width:100%;padding:20px;border:0;border-radius:16px;background:var(--surface-2);color:var(--fg);text-align:left;font:inherit;cursor:pointer}
.fc-card b{font-family:"Barlow Condensed",Arial Narrow,sans-serif;font-size:32px;font-weight:600;text-transform:uppercase;line-height:1.1}
.fc-card span{margin-top:10px;font-size:17px;color:var(--fg-2)}
.fc-card i{margin-top:14px;font-style:normal;font-size:14px;color:var(--ac-academy)}
.fc-act{display:flex;gap:10px;margin:12px 0}
.fc-act .btn{flex:1}
.fc-end{padding:18px 20px;border-radius:16px;background:var(--surface-2)}
.fc-end p{margin:0 0 12px;font-size:17px}
.fc-learn{display:inline-flex;align-items:center;min-height:44px;font-size:14px}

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
