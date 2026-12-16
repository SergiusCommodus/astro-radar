"""Astro Academy, topic: Watching the sky, the ISS and bright satellites (/academy/<slug>/, Spanish from es_site.py). Four lessons of 4 or 5 short steps, a three question quiz
and a badge kept only in this browser. Every fact is from a NASA or ESA page named under Sources and read on 2026-12-14 (docs/research_skywatch.json). Gaps left out on purpose:
no official page gave how long a pass lasts in minutes or a brightness (magnitude) number, no official fact on Starlink trains or why they appear after a launch, no count of
satellites in orbit, and no page explaining why steady reflected light differs from airplane lights beyond NASA's line that the station has no flashing lights. The last lesson
points to Radar's own tools in plain words, with no numbers. Our own words; no hyphens in copy. GLOSSARY lists (term, lesson slug, step index from 0, Spanish name).
x(english, spanish) keeps its Spanish; the Spanish file is made from ES (`python3 academy_skywatch.py --es`)."""
import json
import pathlib
import sys

ES = {}


def x(en, es):
    ES[en] = es
    return en


def src(en, es, url):
    ES[en] = es
    return (en, url)


S = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
SPOT = src("NASA: Spot the Station", "NASA: Spot the Station", "https://www.nasa.gov/spot-the-station/")
FAQ = src("NASA: Spot the Station Frequently Asked Questions", "NASA: Spot the Station, preguntas frecuentes", "https://www.nasa.gov/missions/station/spot-the-station-frequently-asked-questions/")
FACTS = src("NASA: Space Station Facts and Figures", "NASA: Datos y cifras de la Estación Espacial", "https://www.nasa.gov/international-space-station/space-station-facts-and-figures/")
ESAW = src("ESA: Where is the International Space Station", "ESA: Dónde está la Estación Espacial Internacional", "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/International_Space_Station/Where_is_the_International_Space_Station")

DIAGRAMS = {
    "sky-pass": ('<circle cx="180" cy="190" r="50" ' + S + '/><g data-from="1"><ellipse cx="180" cy="190" rx="110" ry="70" class="arc dash" ' + S + '/></g><g data-from="2"><circle cx="290" cy="190" r="7" class="dot"/></g>'
                 '<g data-from="3"><path d="M40 320 H320" ' + S + '/><path d="M180 320 V250" class="arc dash" ' + S + '/></g><g data-from="4"><path d="M60 320 C100 230 260 230 300 320" class="arc" ' + S + '/><circle cx="180" cy="253" r="7" class="dot"/></g>'
                 '<g data-from="5"><path d="M150 100 L180 70 L210 100 M180 70 V120" ' + S + '/></g>'),
    "sky-bright": ('<circle cx="70" cy="90" r="26" ' + S + '/><g data-from="1"><path d="M100 100 L160 170" class="arc dash" ' + S + '/></g><g data-from="2"><rect x="150" y="170" width="44" height="14" rx="3" ' + S + '/><path d="M130 177 H150 M194 177 H214" class="arc" ' + S + '/></g>'
                   '<g data-from="3"><path d="M190 190 L260 290" class="arc dash" ' + S + '/><circle cx="270" cy="304" r="12" ' + S + '/></g><g data-from="4"><path d="M40 330 H320" ' + S + '/><circle cx="70" cy="310" r="5" class="dot"/><circle cx="150" cy="300" r="5" class="dot"/></g>'
                   '<g data-from="5"><circle cx="300" cy="70" r="14" ' + S + '/><circle cx="300" cy="70" r="4" class="dot"/></g>'),
    "sky-dusk": ('<path d="M30 300 H330" ' + S + '/><g data-from="1"><circle cx="70" cy="120" r="24" ' + S + '/><path d="M70 80 V70 M30 120 H20 M110 120 H120" class="arc" ' + S + '/></g><g data-from="2"><circle cx="190" cy="170" r="8" class="dot"/><path d="M95 130 L180 165" class="arc dash" ' + S + '/></g>'
                 '<g data-from="3"><path d="M210 300 C240 250 290 250 320 300" class="arc" ' + S + '/></g><g data-from="4"><circle cx="270" cy="150" r="5" class="dot"/><circle cx="300" cy="210" r="4" class="dot"/></g><g data-from="5"><path d="M30 340 H330" class="arc dash" ' + S + '/></g>'),
    "sky-find": ('<rect x="120" y="60" width="120" height="230" rx="16" ' + S + '/><g data-from="1"><path d="M140 100 H220 M140 130 H200" class="arc" ' + S + '/></g><g data-from="2"><path d="M180 270 V250 M170 260 L180 250 L190 260" ' + S + '/></g>'
                 '<g data-from="3"><path d="M140 230 C160 180 200 170 220 190" class="arc dash" ' + S + '/></g><g data-from="4"><circle cx="205" cy="182" r="7" class="dot"/></g><g data-from="5"><path d="M40 330 H320" ' + S + '/><circle cx="90" cy="330" r="6" class="dot"/><circle cx="270" cy="330" r="6" class="dot"/></g>'),
}
LABELS = ()


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("sky-pass", x("What a pass is", "Qué es un pase"),
       x("The station circles Earth over and over, and each time it crosses your sky is called a pass.", "La estación da vueltas a la Tierra una y otra vez, y cada vez que cruza tu cielo se llama pase."),
       ((x("Very fast", "Muy rápida"), x("The station travels at about 17,500 miles per hour, or 28,000 kilometers per hour. An airplane flies at about 600 miles per hour.", "La estación viaja a unas 17,500 millas por hora, o 28,000 kilómetros por hora. Un avión vuela a unas 600 millas por hora."), ()),
        (x("Around and around", "Vueltas y vueltas"), x("One trip around Earth takes about 90 minutes, and that makes about 16 orbits every day. ESA gives about 92 minutes, so treat the number as approximate.", "Una vuelta a la Tierra toma unos 90 minutos, y eso da unas 16 órbitas cada día. La ESA da unos 92 minutos, así que toma el número como aproximado."), ()),
        (x("A pass", "Un pase"), x("A pass is one time the station crosses the sky over the place where you stand. NASA's Spot the Station app lists each pass with a start time.", "Un pase es una vez que la estación cruza el cielo sobre el lugar donde estás. La app Spot the Station de la NASA enumera cada pase con una hora de inicio."), ()),
        (x("How high it climbs", "Qué tan alto sube"), x("Elevation is how high the station gets above the horizon, counted in degrees. 90 degrees is straight overhead. The app also says where the station first appears and where it disappears.", "La elevación es qué tan alto llega la estación sobre el horizonte, contada en grados. 90 grados es justo encima de ti. La app también dice dónde aparece la estación por primera vez y dónde desaparece."), ()),
        (x("A tilted path", "Un camino inclinado"), x("The orbit is inclined 51.6 degrees. Places north or south of 51.6 degrees latitude never see the station pass straight overhead.", "La órbita está inclinada 51.6 grados. Los lugares al norte o al sur de los 51.6 grados de latitud nunca ven pasar la estación justo encima."), ())),
       ((x("About how many times a day does the station orbit Earth?", "¿Más o menos cuántas veces al día orbita la Tierra la estación?"), (x("About 16", "Unas 16"), x("About 2", "Unas 2"), x("About 90", "Unas 90")), 0, x("The lesson says one trip takes about 90 minutes, so about 16 orbits a day.", "La lección dice que una vuelta toma unos 90 minutos, así que son unas 16 órbitas al día.")),
        (x("What does an elevation of 90 degrees mean?", "¿Qué significa una elevación de 90 grados?"), (x("Straight overhead", "Justo encima"), x("On the horizon, at the edge of the sky", "En el horizonte, en el borde del cielo"), x("Hidden behind a thick cloud layer", "Oculta detrás de una capa gruesa de nubes")), 0, x("90 degrees is straight overhead.", "90 grados es justo encima de ti.")),
        (x("What is a pass?", "¿Qué es un pase?"), (x("One time the station crosses your sky", "Una vez que la estación cruza tu cielo"), x("A ticket to visit the station", "Un boleto para visitar la estación"), x("A rocket launch", "Un lanzamiento de cohete")), 0, x("A pass is one crossing of the sky over where you stand.", "Un pase es un cruce del cielo sobre donde estás."))),
       (SPOT, FAQ, FACTS, ESAW)),
    _l("sky-bright", x("Why the station shines", "Por qué brilla la estación"),
       x("You can see the station without a telescope, because it reflects sunlight.", "Puedes ver la estación sin telescopio, porque refleja la luz del Sol."),
       ((x("Reflected light", "Luz reflejada"), x("The station shines by reflecting sunlight, the same reason the Moon looks bright.", "La estación brilla porque refleja la luz del Sol, la misma razón por la que la Luna se ve brillante."), ()),
        (x("Against a darker sky", "Contra un cielo más oscuro"), x("The sunlight bouncing off the station shows up against the darker sky. That contrast is what makes it visible.", "La luz del Sol que rebota en la estación se nota contra el cielo más oscuro. Ese contraste es lo que la hace visible."), ()),
        (x("What it looks like", "Cómo se ve"), x("To your eye it looks like an airplane or a very bright star.", "A simple vista se ve como un avión o una estrella muy brillante."), ()),
        (x("Not a plane", "No es un avión"), x("The station has no flashing lights and does not change direction. It also moves far faster than an airplane, which flies at about 600 miles per hour.", "La estación no tiene luces intermitentes y no cambia de dirección. También se mueve mucho más rápido que un avión, que vuela a unas 600 millas por hora."), ()),
        (x("No gear needed", "No necesitas equipo"), x("You do not need a telescope. ESA says you can see the station with your own eyes if you look up at the right moment.", "No necesitas telescopio. La ESA dice que puedes ver la estación con tus propios ojos si miras hacia arriba en el momento justo."), ())),
       ((x("Why does the station look bright?", "¿Por qué se ve brillante la estación?"), (x("It reflects sunlight", "Refleja la luz del Sol"), x("It has big flashing lights", "Tiene luces grandes intermitentes"), x("It is on fire", "Está en llamas")), 0, x("The lesson says it shines by reflecting sunlight, like the Moon.", "La lección dice que brilla al reflejar la luz del Sol, como la Luna.")),
        (x("How can you tell it from an airplane?", "¿Cómo la distingues de un avión?"), (x("It has no flashing lights and keeps its direction", "No tiene luces intermitentes y mantiene su dirección"), x("It makes a loud roaring noise as it passes overhead", "Hace un fuerte rugido al pasar por encima"), x("It stops in the sky and then moves backward", "Se detiene en el cielo y luego retrocede")), 0, x("NASA says it has no flashing lights and does not change direction.", "La NASA dice que no tiene luces intermitentes y no cambia de dirección.")),
        (x("What do you need to see it?", "¿Qué necesitas para verla?"), (x("Only your eyes", "Solo tus ojos"), x("A big telescope", "Un telescopio grande"), x("Special glasses", "Lentes especiales")), 0, x("No telescope is needed.", "No hace falta telescopio."))),
       (SPOT, FAQ, ESAW)),
    _l("sky-dusk", x("When the sky is right", "Cuándo el cielo es el adecuado"),
       x("You need sunlight on the station and a dark sky on you, and that happens near sunrise and sunset.", "Necesitas luz del Sol sobre la estación y un cielo oscuro sobre ti, y eso pasa cerca del amanecer y del atardecer."),
       ((x("Two things at once", "Dos cosas a la vez"), x("You can see the station when sunlight still reaches it while your own sky is dark enough.", "Puedes ver la estación cuando la luz del Sol todavía la alcanza mientras tu propio cielo está lo bastante oscuro."), ()),
        (x("Not in daylight", "No de día"), x("The station is too faint to see in daylight. NASA says the right time is typically twilight or night.", "La estación es demasiado tenue para verse de día. La NASA dice que el momento adecuado suele ser el crepúsculo o la noche."), ()),
        (x("Near sunrise and sunset", "Cerca del amanecer y del atardecer"), x("Sightings happen within a few hours before or after your local sunrise or sunset.", "Los avistamientos ocurren unas pocas horas antes o después del amanecer o del atardecer de tu lugar."), ()),
        (x("Sunsets up there", "Atardeceres allá arriba"), x("The station goes around so fast that it has 16 sunrises and 16 sunsets every 24 hours.", "La estación da vueltas tan rápido que tiene 16 amaneceres y 16 atardeceres cada 24 horas."), ()),
        (x("Not every place", "No en todos los lugares"), x("Because of the tilted orbit, places north or south of 51.6 degrees latitude never see a pass straight overhead, and the app may not list every pass there.", "Por la órbita inclinada, los lugares al norte o al sur de los 51.6 grados de latitud nunca ven un pase justo encima, y la app puede no listar todos los pases allí."), ())),
       ((x("When is the station too faint to see?", "¿Cuándo es la estación demasiado tenue para verse?"), (x("In daylight", "De día"), x("At twilight", "Al crepúsculo"), x("At night", "De noche")), 0, x("NASA says it is too faint to see in daylight.", "La NASA dice que es demasiado tenue para verse de día.")),
        (x("When do sightings usually happen?", "¿Cuándo suelen ocurrir los avistamientos?"), (x("A few hours around local sunrise or sunset", "Unas horas alrededor del amanecer o atardecer local"), x("Only at noon", "Solo al mediodía"), x("Only at midnight", "Solo a medianoche")), 0, x("The lesson says within a few hours before or after local sunrise or sunset.", "La lección dice unas horas antes o después del amanecer o atardecer local.")),
        (x("How many sunsets does the station have every 24 hours?", "¿Cuántos atardeceres tiene la estación cada 24 horas?"), (x("16", "16"), x("1", "1"), x("90", "90")), 0, x("It goes around 16 times a day, so it has 16 sunrises and 16 sunsets.", "Da 16 vueltas al día, así que tiene 16 amaneceres y 16 atardeceres."))),
       (SPOT, FAQ, FACTS)),
    _l("sky-find", x("Finding it in the sky", "Encontrarla en el cielo"),
       x("A pass list tells you when and where to look, and Radar has tools for it too.", "Una lista de pases te dice cuándo y dónde mirar, y Radar también tiene herramientas para eso."),
       ((x("What the app lists", "Qué enumera la app"), x("For each sighting the Spot the Station app gives the time, how long it stays visible, the maximum height above the horizon, and where it appears and disappears.", "Para cada avistamiento la app Spot the Station da la hora, cuánto tiempo se ve, la altura máxima sobre el horizonte, y dónde aparece y desaparece."), ()),
        (x("Above the Horizon", "Sobre el horizonte"), x("The app's Above the Horizon value says how long a pass stays visible before the station sets below the horizon.", "El valor Sobre el horizonte de la app dice cuánto tiempo un pase sigue visible antes de que la estación se ponga bajo el horizonte."), ()),
        (x("Directions", "Direcciones"), x("The app rounds directions to the nearest main compass point, such as north or northeast.", "La app redondea las direcciones al punto cardinal más cercano, como norte o noreste."), ()),
        (x("AR View", "Vista AR"), x("The app's AR View draws the station's path over your phone camera, to help you find it.", "La Vista AR de la app dibuja el camino de la estación sobre la cámara de tu teléfono, para ayudarte a encontrarla."), ()),
        (x("Radar's own tools", "Las herramientas de Radar"), x("On Radar, the Your sky card on the main page shows what you can see from the ZIP code you save in this browser. The ISS pass card in Space now at /live/ shows the next pass over that ZIP.", "En Radar, la tarjeta Tu cielo de la página principal muestra lo que puedes ver desde el código postal que guardas en este navegador. La tarjeta de pases de la ISS en Espacio ahora, en /live/, muestra el próximo pase sobre ese código postal."), ())),
       ((x("What does the Above the Horizon value tell you?", "¿Qué te dice el valor Sobre el horizonte?"), (x("How long a pass stays visible", "Cuánto tiempo un pase sigue visible"), x("How big the station looks in the sky", "Qué tan grande se ve la estación en el cielo"), x("How hot the station is in the sunlight", "Qué tan caliente está la estación bajo el Sol")), 0, x("It says how long a pass stays visible before the station sets.", "Dice cuánto tiempo un pase sigue visible antes de que la estación se ponga.")),
        (x("What does AR View do?", "¿Qué hace la Vista AR?"), (x("Shows the station's path over your phone camera", "Muestra el camino de la estación sobre la cámara de tu teléfono"), x("Plays a video of the station", "Reproduce un video de la estación"), x("Calls the astronauts", "Llama a los astronautas")), 0, x("It overlays the path on the camera to help you find the station.", "Superpone el camino en la cámara para ayudarte a encontrar la estación.")),
        (x("Where does Radar show the next ISS pass over your ZIP?", "¿Dónde muestra Radar el próximo pase de la ISS sobre tu código postal?"), (x("The ISS pass card in Space now", "La tarjeta de pases de la ISS en Espacio ahora"), x("Only in the mobile app, never on the site", "Solo en la app móvil, nunca en el sitio"), x("Nowhere, Radar does not show passes", "En ninguna parte, Radar no muestra pasos")), 0, x("The lesson points to the ISS pass card in Space now at /live/.", "La lección señala la tarjeta de pases de la ISS en Espacio ahora, en /live/."))),
       (SPOT, FAQ)),
)

GLOSSARY = (
    ("pass", "sky-pass", 2, x("pass", "pase")),
    ("elevation", "sky-pass", 3, x("elevation", "elevación")),
    ("inclination", "sky-pass", 4, x("inclination", "inclinación")),
    ("Above the Horizon", "sky-find", 1, x("Above the Horizon", "Sobre el horizonte")),
    ("AR View", "sky-find", 3, x("AR View", "Vista AR")),
)

ES["Watching the sky: the ISS and bright satellites"] = "Mirar el cielo: la ISS y los satélites brillantes"
ES["How the station crosses your sky, why it shines, when to look and how to find it, in the words of NASA and ESA."] = "Cómo cruza la estación tu cielo, por qué brilla, cuándo mirar y cómo encontrarla, con las palabras de la NASA y la ESA."
UI_ES = {"Watching the sky: the ISS and bright satellites": "Mirar el cielo: la ISS y los satélites brillantes"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Watching the sky lessons (academy_skywatch.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-skywatch.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
