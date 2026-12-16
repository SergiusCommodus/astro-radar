"""Astro Academy, topic 3: Rockets of today (/academy/<slug>/, Spanish from es_site.py). Three lessons, one step per rocket, each fact read on the rocket
maker's or the agency's own page listed under Sources, on the day in academy_lessons.CHECKED. Rockets left out because no official page could be
read: H3 (JAXA's site refused automated reads, HTTP 403, so nothing was taken from it) and Long March 5 (no official, NASA or ESA page loaded).
Our own words; no hyphens in copy. x(english, spanish) keeps each string beside its Spanish (`python3 academy_rockets.py --es` writes data/es/73-rockets.json)."""
import json
import pathlib
import sys

ES = {}


def x(en, es):
    ES[en] = es
    return en


S = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'


def bars(items):
    """rockets side by side, drawn to their stated height in metres (name under each); item k appears from step k on"""
    top, base, out = 30, 300, ""
    scale = (base - top) / max(h for _, h in items)
    gap = 300 / len(items)
    for i, (name, h) in enumerate(items):
        cx = 40 + gap * i + gap / 2
        y = base - h * scale
        out += (f'<g data-from="{i + 1}"><path d="M{cx:.0f} {y:.0f} C{cx + 8:.0f} {y + 14:.0f} {cx + 9:.0f} {y + 40:.0f} {cx + 9:.0f} {base} H{cx - 9:.0f} C{cx - 9:.0f} {y + 40:.0f} {cx - 8:.0f} {y + 14:.0f} {cx:.0f} {y:.0f}Z" {S}/>'
                f'<text x="{cx:.0f}" y="{base + 22}" text-anchor="middle" class="lbl">{name}</text></g>')
    return out


def tops(names):
    """no height drawn: a plain row of rocket shapes of equal size, for rockets whose height this page did not state"""
    return bars([(n, 100) for n in names])


DIAGRAMS = {
    "spacex-rockets": bars([("Falcon 9", 70), ("Falcon Heavy", 70), ("Starship", 124)]),
    "heavy-lifters": tops(["SLS", "New Glenn", "Vulcan"]),
    "small-and-european": bars([("Electron", 18), ("Ariane 6", 60)]),
}
LABELS = ()

SX9 = ("SpaceX: Falcon 9", "https://www.spacex.com/vehicles/falcon-9")
SXH = ("SpaceX: Falcon Heavy", "https://www.spacex.com/vehicles/falcon-heavy")
SXS = ("SpaceX: Starship", "https://www.spacex.com/vehicles/starship")
SLS1 = ("NASA: Space Launch System", "https://www.nasa.gov/reference/space-launch-system/")
SLS2 = ("NASA: Space Launch System (SLS)", "https://www.nasa.gov/humans-in-space/space-launch-system/")
NG = ("Blue Origin: New Glenn", "https://www.blueorigin.com/new-glenn")
VUL = ("United Launch Alliance: Vulcan", "https://www.ulalaunch.com/rockets/vulcan-centaur")
ELE = ("Rocket Lab: Electron", "https://rocketlabcorp.com/launch/electron/")
AR6 = ("ESA: Ariane 6 overview", "https://www.esa.int/Enabling_Support/Space_Transportation/Launch_vehicles/Ariane_6")
for t, _ in (SX9, SXH, SXS, SLS1, SLS2, NG, VUL, ELE, AR6):
    ES[t] = (t.replace("SpaceX: ", "SpaceX: ").replace("NASA: Space Launch System", "NASA: Space Launch System").replace("United Launch Alliance:", "United Launch Alliance:")
             .replace("overview", "resumen"))


def q(a, b, c, right, why_en, why_es, qen, qes):
    return (x(qen[0], qes[0]), (x(a[0], a[1]), x(b[0], b[1]), x(c[0], c[1])), right, x(why_en, why_es))


LESSONS = (
    {"slug": "spacex-rockets", "title": x("Falcon 9, Falcon Heavy and Starship", "Falcon 9, Falcon Heavy y Starship"),
     "intro": x("Three rockets from one company, each built so the expensive parts can fly again.", "Tres cohetes de una misma empresa, cada uno hecho para que las partes caras puedan volver a volar."),
     "steps": (
         (x("Falcon 9", "Falcon 9"), x("Falcon 9 is a reusable, two stage rocket, 70 meters tall. Its first stage has nine Merlin engines that burn kerosene and liquid oxygen, and its second stage has one Merlin Vacuum engine. SpaceX calls it the first orbital class rocket capable of reflight.", "Falcon 9 es un cohete reutilizable de dos etapas y 70 metros de altura. Su primera etapa tiene nueve motores Merlin que queman queroseno y oxígeno líquido, y su segunda etapa tiene un motor Merlin de vacío. SpaceX lo llama el primer cohete de clase orbital capaz de volver a volar."), ()),
         (x("Falcon Heavy", "Falcon Heavy"), x("Falcon Heavy is three Falcon 9 first stage cores side by side. Its 27 Merlin engines make more than 5 million pounds of thrust at liftoff, and it can lift nearly 64 metric tons to orbit. It stands the same 70 meters tall.", "Falcon Heavy son tres primeras etapas de Falcon 9 una al lado de otra. Sus 27 motores Merlin producen más de 5 millones de libras de empuje al despegar, y puede subir casi 64 toneladas métricas a órbita. Mide los mismos 70 metros de altura."), ()),
         (x("Starship", "Starship"), x("Starship is the spacecraft on top and Super Heavy is the booster under it. Together they stand 124 meters tall and 9 meters wide. SpaceX designed the whole system to be fully reusable: the booster is meant to return to the launch site and be caught by the launch tower.", "Starship es la nave de arriba y Super Heavy es el propulsor de abajo. Juntos miden 124 metros de alto y 9 metros de ancho. SpaceX diseñó todo el sistema para que sea totalmente reutilizable: el propulsor debe volver al sitio de lanzamiento y ser atrapado por la torre."), ()),
         (x("How big is Starship?", "¿Qué tan grande es Starship?"), x("Super Heavy has 33 Raptor engines, and SpaceX says the whole system is designed to carry more than 100 metric tons to orbit. Its first stage is designed to be fully reusable, and the pictured heights show how much taller it is than the Falcon rockets.", "Super Heavy tiene 33 motores Raptor, y SpaceX dice que todo el sistema está diseñado para llevar más de 100 toneladas métricas a órbita. Su primera etapa está diseñada para ser totalmente reutilizable, y las alturas del dibujo muestran cuánto más alta es que los cohetes Falcon."), ()),
     ),
     "quiz": (
         q(("Nine", "Nueve"), ("Three", "Tres"), ("Thirty three", "Treinta y tres"), 0, "Falcon 9's first stage has nine Merlin engines.", "La primera etapa de Falcon 9 tiene nueve motores Merlin.", ("How many Merlin engines are in a Falcon 9 first stage?",), ("¿Cuántos motores Merlin tiene la primera etapa de Falcon 9?",)),
         q(("Three Falcon 9 first stage cores", "Tres primeras etapas de Falcon 9"), ("One very large core with nine engines", "Un solo núcleo muy grande con nueve motores"), ("Two Starship boosters", "Dos propulsores Starship"), 0, "Falcon Heavy is three Falcon 9 cores side by side.", "Falcon Heavy son tres núcleos de Falcon 9 uno al lado de otro.", ("What is Falcon Heavy made of?",), ("¿De qué está hecho Falcon Heavy?",)),
         q(("Starship with Super Heavy, at 124 meters", "Starship con Super Heavy, de 124 metros"), ("Falcon 9 with its payload fairing, at 70 meters", "Falcon 9 con su cofia de carga, de 70 metros"), ("Falcon Heavy with its side boosters, at 90 meters", "Falcon Heavy con sus propulsores laterales, de 90 metros"), 0, "SpaceX gives Starship and Super Heavy together as 124 meters.", "SpaceX da 124 metros para Starship y Super Heavy juntos.", ("Which of these is the tallest?",), ("¿Cuál de estos es el más alto?",)),
     ),
     "sources": (SX9, SXH, SXS), "also": ()},
    {"slug": "heavy-lifters", "title": x("SLS, New Glenn and Vulcan", "SLS, New Glenn y Vulcan"),
     "intro": x("Three big rockets with different jobs: sending people to the Moon, and carrying large satellites for governments and companies.", "Tres cohetes grandes con trabajos distintos: llevar personas a la Luna y llevar satélites grandes para gobiernos y empresas."),
     "steps": (
         (x("SLS", "SLS"), x("NASA's Space Launch System is a super heavy lift rocket. The first version stands 322 feet tall. Its core stage has four RS 25 engines, and two solid boosters give more than 75 percent of the thrust in the first two minutes.", "El Space Launch System de la NASA es un cohete de carga súper pesada. La primera versión mide 322 pies de altura. Su etapa central tiene cuatro motores RS 25, y dos propulsores sólidos dan más del 75 por ciento del empuje en los primeros dos minutos."), ()),
         (x("What SLS is for", "Para qué sirve SLS"), x("NASA says SLS is the only rocket that can send Orion, astronauts and cargo directly to the Moon in a single launch. Its first flight was Artemis I, on November 16, 2022.", "La NASA dice que SLS es el único cohete que puede enviar a Orion, astronautas y carga directamente a la Luna en un solo lanzamiento. Su primer vuelo fue Artemis I, el 16 de noviembre de 2022."), ()),
         (x("New Glenn", "New Glenn"), x("Blue Origin's New Glenn has a reusable first stage with seven BE 4 engines, designed for at least 25 flights. It has a 7 meter wide fairing and can carry more than 13 metric tons to geostationary transfer orbit and 45 metric tons to low Earth orbit. It is named for John Glenn.", "El New Glenn de Blue Origin tiene una primera etapa reutilizable con siete motores BE 4, diseñada para al menos 25 vuelos. Tiene una cofia de 7 metros de ancho y puede llevar más de 13 toneladas métricas a órbita de transferencia geoestacionaria y 45 toneladas métricas a órbita baja. Lleva el nombre de John Glenn."), ()),
         (x("Vulcan", "Vulcan"), x("United Launch Alliance's Vulcan has a booster stage and a Centaur V upper stage. It comes in four versions, with 0, 2, 4 or 6 solid boosters, and a fairing 5.4 meters wide. It flies national security, civil and commercial missions.", "El Vulcan de United Launch Alliance tiene una etapa propulsora y una etapa superior Centaur V. Viene en cuatro versiones, con 0, 2, 4 o 6 propulsores sólidos, y una cofia de 5.4 metros de ancho. Vuela misiones de seguridad nacional, civiles y comerciales."), ()),
         (x("Two rockets, one engine", "Dos cohetes, un motor"), x("Blue Origin's page says two of its BE 4 engines drive the first stage of Vulcan. So New Glenn and Vulcan share an engine, with seven on one rocket and two on the other.", "La página de Blue Origin dice que dos de sus motores BE 4 mueven la primera etapa de Vulcan. Así, New Glenn y Vulcan comparten un motor, con siete en un cohete y dos en el otro."), ()),
     ),
     "quiz": (
         q(("Orion, astronauts and cargo, to the Moon in one launch", "Orion, astronautas y carga, a la Luna en un solo lanzamiento"), ("Starlink satellites to low Earth orbit in large batches", "Satélites Starlink a la órbita baja en grandes grupos"), ("Only small satellites, to low Earth orbit", "Solo satélites pequeños, a la órbita baja"), 0, "NASA says SLS is the only rocket that can do that.", "La NASA dice que SLS es el único cohete que puede hacerlo.", ("What does SLS send to the Moon?",), ("¿Qué envía SLS a la Luna?",)),
         q(("Seven", "Siete"), ("Three", "Tres"), ("Nine", "Nueve"), 0, "New Glenn's first stage has seven BE 4 engines.", "La primera etapa de New Glenn tiene siete motores BE 4.", ("How many BE 4 engines does New Glenn's first stage have?",), ("¿Cuántos motores BE 4 tiene la primera etapa de New Glenn?",)),
         q(("The number of solid boosters, 0, 2, 4 or 6", "El número de propulsores sólidos, 0, 2, 4 o 6"), ("The color of the fairing and the first stage", "El color de la cofia y de la primera etapa"), ("The launch pad", "La plataforma de lanzamiento"), 0, "ULA's page lists four versions by their solid boosters.", "La página de ULA enumera cuatro versiones según sus propulsores sólidos.", ("What changes between the four Vulcan versions?",), ("¿Qué cambia entre las cuatro versiones de Vulcan?",)),
     ),
     "sources": (SLS1, SLS2, NG, VUL), "also": ()},
    {"slug": "small-and-european", "title": x("Electron and Ariane 6", "Electron y Ariane 6"),
     "intro": x("A small rocket built for small satellites, and Europe's rocket for many kinds of missions.", "Un cohete pequeño hecho para satélites pequeños, y el cohete de Europa para muchos tipos de misiones."),
     "steps": (
         (x("Electron", "Electron"), x("Rocket Lab's Electron is 18 meters tall and 1.2 meters wide, with two stages and a Kick Stage. Its first stage has nine Rutherford engines, and it can carry 300 kilograms to low Earth orbit. Its page calls it the only reusable capable small launch vehicle.", "El Electron de Rocket Lab mide 18 metros de alto y 1.2 metros de ancho, con dos etapas y una Kick Stage. Su primera etapa tiene nueve motores Rutherford, y puede llevar 300 kilogramos a órbita baja. Su página lo llama el único vehículo de lanzamiento pequeño con capacidad de reutilización."), ()),
         (x("The Kick Stage", "La Kick Stage"), x("The Kick Stage delivers small satellites to precise orbits. Rocket Lab says it can deploy payloads in different planes and at higher altitudes, and can deorbit payloads to cut space debris.", "La Kick Stage entrega satélites pequeños a órbitas precisas. Rocket Lab dice que puede desplegar cargas en distintos planos y a mayor altura, y bajar cargas de órbita para reducir la basura espacial."), ()),
         (x("Ariane 6", "Ariane 6"), x("ESA's Ariane 6 is over 60 meters tall. It has a main stage, an upper stage and two or four boosters, and it launches from French Guiana. It can carry heavy and light payloads to many orbits.", "El Ariane 6 de la ESA mide más de 60 metros de altura. Tiene una etapa principal, una etapa superior y dos o cuatro propulsores, y despega desde la Guayana Francesa. Puede llevar cargas pesadas y ligeras a muchas órbitas."), ()),
         (x("Ariane 62 and Ariane 64", "Ariane 62 y Ariane 64"), x("Ariane 62 has two boosters and Ariane 64 has four. The upper stage can light its engine again, and it makes a final burn to leave orbit when its job is done.", "Ariane 62 tiene dos propulsores y Ariane 64 tiene cuatro. La etapa superior puede encender de nuevo su motor, y hace un último encendido para salir de órbita cuando termina su trabajo."), ()),
     ),
     "quiz": (
         q(("300 kilograms", "300 kilogramos"), ("30 metric tons", "30 toneladas métricas"), ("3,000 kilograms", "3,000 kilogramos"), 0, "Rocket Lab gives 300 kilograms to low Earth orbit.", "Rocket Lab da 300 kilogramos a órbita baja.", ("About how much can Electron carry to low Earth orbit?",), ("¿Cuánto puede llevar Electron a órbita baja, aproximadamente?",)),
         q(("French Guiana", "La Guayana Francesa"), ("Cape Canaveral, Florida", "Cabo Cañaveral, Florida"), ("New Zealand", "Nueva Zelanda"), 0, "ESA's page says Ariane 6 launches from French Guiana.", "La página de la ESA dice que Ariane 6 despega desde la Guayana Francesa.", ("Where does Ariane 6 launch from?",), ("¿Desde dónde despega Ariane 6?",)),
         q(("The number of boosters, two or four", "El número de propulsores, dos o cuatro"), ("The number of upper stages, two or three", "El número de etapas superiores, dos o tres"), ("The launch site and the country", "La plataforma y el país"), 0, "Ariane 62 has two boosters and Ariane 64 has four.", "Ariane 62 tiene dos propulsores y Ariane 64 tiene cuatro.", ("What is the difference between Ariane 62 and Ariane 64?",), ("¿Cuál es la diferencia entre Ariane 62 y Ariane 64?",)),
     ),
     "sources": (ELE, AR6), "also": ()},
)


def _spread(lessons):
    """the right answer is not always the first: each question's options are turned by its place (the answer index moves with them)"""
    out = []
    for l in lessons:
        qs = []
        for i, (qq, opts, right, why) in enumerate(l["quiz"]):
            k = (i + len(l["slug"])) % 3
            opts = opts[k:] + opts[:k]
            qs.append((qq, opts, (right - k) % 3, why))
        out.append({**l, "quiz": tuple(qs)})
    return tuple(out)


LESSONS = _spread(LESSONS)


def es_table():
    keep = {l["title"] for l in LESSONS}
    return {"_note": "Rockets of today lessons (academy_rockets.py --es makes this file).", "exact": {k: v for k, v in ES.items() if k in keep or k == "Rockets of today"} | {"Rockets of today": "Cohetes de hoy"},
            "static": {k: v for k, v in ES.items() if k not in keep}}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/73-rockets.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
