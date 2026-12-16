"""Astro Academy, topic 4: Space basics (/academy/<slug>/, Spanish from es_site.py). Five lessons: what an orbit is, the International Space Station,
satellites, the planets to scale, day and night. Every fact was read on a NASA page listed under Sources, on the day in academy_lessons.CHECKED.
Not included because no NASA page read said it: the speed of low Earth orbit in this topic (the launch topic's Reaching orbit lesson cites it), the
ISS's speed and orbits per day, Starlink, and what the day and night line looks like from orbit. Our own words; no hyphens in copy.
`python3 academy_basics.py --es` writes data/es/74-basics.json."""
import json
import pathlib
import sys

ES = {}


def x(en, es):
    ES[en] = es
    return en


S = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
EARTH = '<circle cx="180" cy="190" r="56" fill="currentColor" opacity=".18"/><circle cx="180" cy="190" r="56" ' + S + '/>'


def ring(r, dots, first=1):
    out = f'<circle cx="180" cy="190" r="{r}" class="arc dash" ' + S + '/>'
    import math
    for i, a in enumerate(dots):
        out += f'<circle cx="{180 + r * math.cos(a):.0f}" cy="{190 + r * math.sin(a):.0f}" r="6" class="dot" data-from="{first + i}"/>'
    return out


def scale_line(items):
    """planets on one line, spaced by their average distance from the Sun in AU (labels are names, so they need no translation)"""
    out = '<path d="M30 190 H330" stroke="currentColor" stroke-width="2" opacity=".35"/><circle cx="30" cy="190" r="9" class="dot"/>'
    for i, (name, au) in enumerate(items):
        px = 30 + au / 30 * 290
        up = -22 if i % 2 == 0 else 28
        out += f'<g data-from="{i + 1}"><circle cx="{px:.0f}" cy="190" r="5" class="dot"/><text x="{px:.0f}" y="{190 + up}" text-anchor="middle" class="lbl">{name}</text></g>'
    return out


DIAGRAMS = {
    "orbit-basics": EARTH + ring(96, [0.4, 2.0, 3.6, 5.2]),
    "the-iss": EARTH + ring(80, [0.8]) + '<path d="M160 70 h40 M180 60 v20" ' + S + ' data-from="2"/>',
    "satellites": EARTH + ring(78, [0.2, 1.9, 3.4]) + ring(112, [1.0, 2.7, 4.6], 4)[:0] + ''.join(
        f'<circle cx="{180 + 112 * __import__("math").cos(a):.0f}" cy="{190 + 112 * __import__("math").sin(a):.0f}" r="6" class="dot" data-from="{4 + i}"/>' for i, a in enumerate([1.0, 2.7, 4.6])),
    "planets-to-scale": scale_line([("Mercury", 0.4), ("Venus", 0.72), ("Earth", 1.0), ("Mars", 1.5), ("Jupiter", 5.2), ("Saturn", 9.5), ("Uranus", 19), ("Neptune", 30)]),
    "day-and-night": '<circle cx="180" cy="190" r="86" ' + S + '/><path d="M180 104 A86 86 0 0 1 180 276Z" fill="currentColor" opacity=".35" data-from="2"/><path d="M180 70 V310" class="arc dash" data-from="3" ' + S + '/><path d="M252 90 a110 110 0 0 1 20 40 m0 0 l-4 -14 m4 14 l-14 -2" ' + S + ' data-from="4"/>',
}
LABELS = tuple(x(a, b) for a, b in (("Mercury", "Mercurio"), ("Venus", "Venus"), ("Earth", "Tierra"), ("Mars", "Marte"), ("Jupiter", "Júpiter"), ("Saturn", "Saturno"), ("Uranus", "Urano"), ("Neptune", "Neptuno")))

SP_ORBIT = ("NASA Space Place: What is an orbit?", "https://spaceplace.nasa.gov/orbits/en/")
ISS1 = ("NASA: International Space Station (reference)", "https://www.nasa.gov/reference/international-space-station/")
ISS2 = ("NASA: International Space Station", "https://www.nasa.gov/international-space-station/")
SPOT = ("NASA: Spot the Station", "https://www.nasa.gov/spot-the-station/")
SATS = ("NASA Space Place: What is a satellite?", "https://spaceplace.nasa.gov/satellite/en/")
MERC = ("NASA Science: Mercury facts", "https://science.nasa.gov/mercury/facts/")
VEN = ("NASA Science: Venus facts", "https://science.nasa.gov/venus/venus-facts/")
EAR = ("NASA Science: Facts about Earth", "https://science.nasa.gov/earth/facts/")
MARS = ("NASA Science: Mars facts", "https://science.nasa.gov/mars/facts/")
JUP = ("NASA Science: Jupiter facts", "https://science.nasa.gov/jupiter/jupiter-facts/")
SAT = ("NASA Science: Saturn facts", "https://science.nasa.gov/saturn/facts/")
URA = ("NASA Science: Uranus facts", "https://science.nasa.gov/uranus/facts/")
NEP = ("NASA Science: Neptune facts", "https://science.nasa.gov/neptune/facts/")
DAYS = ("NASA Space Place: How long is one day on other planets?", "https://spaceplace.nasa.gov/days/en/")
for t, _ in (SP_ORBIT, ISS1, ISS2, SPOT, SATS, MERC, VEN, EAR, MARS, JUP, SAT, URA, NEP, DAYS):
    ES[t] = (t.replace("NASA Space Place: What is an orbit?", "NASA Space Place: ¿Qué es una órbita?").replace("What is a satellite?", "¿Qué es un satélite?")
             .replace("International Space Station (reference)", "Estación Espacial Internacional (referencia)").replace("International Space Station", "Estación Espacial Internacional")
             .replace("Spot the Station", "Spot the Station").replace("NASA Science: ", "NASA Science: ").replace(" facts", ": datos").replace("Facts about Earth", "Datos sobre la Tierra")
             .replace("How long is one day on other planets?", "¿Cuánto dura un día en otros planetas?"))


def q(qen, qes, a, b, c, why_en, why_es):
    return (x(qen, qes), (x(a[0], a[1]), x(b[0], b[1]), x(c[0], c[1])), 0, x(why_en, why_es))


LESSONS = (
    {"slug": "orbit-basics", "title": x("What an orbit is", "Qué es una órbita"),
     "intro": x("An orbit is a path that repeats. The Moon, the space station and every satellite follow one.", "Una órbita es un camino que se repite. La Luna, la estación espacial y todos los satélites siguen una."),
     "steps": (
         (x("A path around something", "Un camino alrededor de algo"), x("An orbit is a regular, repeating path that one object in space takes around another.", "Una órbita es un camino regular y repetido que un objeto en el espacio sigue alrededor de otro."), ()),
         (x("Why it keeps going", "Por qué sigue y sigue"), x("NASA points to Newton's first law: an object in motion stays in motion unless something pushes or pulls it. That idea is behind every orbit.", "La NASA señala la primera ley de Newton: un objeto en movimiento sigue en movimiento a menos que algo lo empuje o lo jale. Esa idea está detrás de toda órbita."), ()),
         (x("Low Earth orbit", "Órbita baja de la Tierra"), x("Low Earth orbit is the first 100 to 200 miles of space. An object there takes about 90 minutes to go all the way around the Earth.", "La órbita baja de la Tierra son las primeras 100 a 200 millas del espacio. Un objeto ahí tarda unos 90 minutos en dar la vuelta completa a la Tierra."), ()),
         (x("Where the speed comes from", "De dónde sale la velocidad"), x("Going up is only the start. An object also needs a lot of sideways speed to stay in orbit. The Reaching orbit lesson in How a launch works shows how a rocket gets it.", "Subir es solo el comienzo. Un objeto también necesita mucha velocidad de lado para quedarse en órbita. La lección Llegar a la órbita, en Cómo funciona un lanzamiento, muestra cómo la consigue un cohete."), ()),
     ),
     "quiz": (
         q("What is an orbit?", "¿Qué es una órbita?", ("A repeating path around another object", "Un camino repetido alrededor de otro objeto"), ("A straight line that leads out into space", "Una línea recta hacia el espacio"), ("A kind of rocket engine", "Un tipo de motor de cohete"), "An orbit is a regular, repeating path of one object around another.", "Una órbita es el camino regular y repetido de un objeto alrededor de otro."),
         q("About how long does one trip around the Earth take in low Earth orbit?", "¿Cuánto tarda una vuelta a la Tierra en órbita baja, aproximadamente?", ("About 90 minutes", "Unos 90 minutos"), ("About 24 hours, one full day", "Unas 24 horas"), ("About 9 minutes", "Unos 9 minutos"), "NASA says one orbit in low Earth orbit takes about 90 minutes.", "La NASA dice que una órbita baja tarda unos 90 minutos."),
         q("How high is low Earth orbit?", "¿A qué altura está la órbita baja de la Tierra?", ("The first 100 to 200 miles of space", "Las primeras 100 a 200 millas del espacio"), ("About a million miles above the Earth", "Cerca de un millón de millas"), ("Just above the clouds, where planes fly", "Justo sobre las nubes"), "NASA describes it as the first 100 to 200 miles of space.", "La NASA la describe como las primeras 100 a 200 millas del espacio."),
     ),
     "sources": (SP_ORBIT,), "also": ()},
    {"slug": "the-iss", "title": x("The space station and how to see it", "La estación espacial y cómo verla"),
     "intro": x("People have lived on the International Space Station without a break for years, and you can often see it go over.", "Hay personas viviendo en la Estación Espacial Internacional sin pausa desde hace años, y a menudo puedes verla pasar."),
     "steps": (
         (x("How big it is", "Qué tan grande es"), x("The station's solar arrays span 109 meters, and its modules are 51 meters long. NASA compares it to a football field. It has a mass of over 400,000 kilograms.", "Los paneles solares de la estación miden 109 metros de ancho, y sus módulos tienen 51 metros de largo. La NASA la compara con un campo de fútbol americano. Tiene una masa de más de 400,000 kilogramos."), ()),
         (x("How high it flies", "A qué altura vuela"), x("The station orbits between 370 and 460 kilometers above the Earth, inside low Earth orbit.", "La estación orbita entre 370 y 460 kilómetros sobre la Tierra, dentro de la órbita baja."), ()),
         (x("People on board, always", "Gente a bordo, siempre"), x("The first crew, Expedition 1, docked on November 2, 2000. Since then people have lived on the station continuously. NASA marked 25 years of continuous human presence on November 2, 2025.", "La primera tripulación, la Expedición 1, se acopló el 2 de noviembre de 2000. Desde entonces hay personas viviendo en la estación sin interrupción. La NASA marcó 25 años de presencia humana continua el 2 de noviembre de 2025."), ()),
         (x("When to look", "Cuándo mirar"), x("NASA says the station is best seen within a few hours before or after sunrise or sunset. It looks like a plane or a very bright star moving across the sky, but with no flashing lights.", "La NASA dice que la estación se ve mejor unas horas antes o después de la salida o la puesta del sol. Parece un avión o una estrella muy brillante que cruza el cielo, pero sin luces intermitentes."), ()),
         (x("Find your own pass", "Encuentra tu propio paso"), x("When it is overhead depends on where you are. Astro Radar's Space now page works out the next pass over your ZIP code, and NASA's Spot the Station lists sightings too.", "Cuándo pasa sobre ti depende de dónde estés. La página Espacio ahora de Astro Radar calcula el próximo paso sobre tu código postal, y Spot the Station de la NASA también enumera avistamientos."), ()),
     ),
     "quiz": (
         q("When is the station easiest to see?", "¿Cuándo es más fácil ver la estación?", ("Within a few hours of sunrise or sunset", "A pocas horas de la salida o la puesta del sol"), ("At noon, when the Sun is highest", "Al mediodía"), ("Only in winter, on very cold clear nights", "Solo en invierno"), "NASA says sightings are best within a few hours before or after sunrise or sunset.", "La NASA dice que los avistamientos son mejores unas horas antes o después de la salida o la puesta del sol."),
         q("How can you tell the station from an airplane?", "¿Cómo distingues la estación de un avión?", ("It has no flashing lights", "No tiene luces intermitentes"), ("It makes a loud noise", "Hace un ruido fuerte"), ("It stands still in the sky", "Se queda quieta"), "NASA says the station moves across the sky with no flashing lights, unlike a plane.", "La NASA dice que la estación cruza el cielo sin luces intermitentes, a diferencia de un avión."),
         q("When did people first start living on the station for good?", "¿Cuándo empezó la gente a vivir en la estación de forma continua?", ("November 2, 2000", "2 de noviembre de 2000"), ("July 20, 1969 (Apollo 11)", "20 de julio de 1969"), ("April 12, 1961", "12 de abril de 1961"), "Expedition 1 docked on November 2, 2000.", "La Expedición 1 se acopló el 2 de noviembre de 2000."),
     ),
     "sources": (ISS1, ISS2, SPOT), "also": ()},
    {"slug": "satellites", "title": x("Satellites", "Satélites"),
     "intro": x("A satellite is anything that orbits something else. Many of them quietly do jobs for us every day.", "Un satélite es cualquier cosa que orbita a otra. Muchos hacen trabajos para nosotros todos los días, en silencio."),
     "steps": (
         (x("Natural and made by us", "Naturales y hechos por nosotros"), x("A satellite is any object that orbits a planet, a star or a moon. The Moon is a natural satellite of the Earth. The ones we launch are machines.", "Un satélite es cualquier objeto que orbita un planeta, una estrella o una luna. La Luna es un satélite natural de la Tierra. Los que lanzamos son máquinas."), ()),
         (x("What they are used for", "Para qué se usan"), x("NASA lists weather and hurricane pictures, television and phone calls, and watching gases, wildfires and volcanoes from above.", "La NASA enumera imágenes del clima y de huracanes, televisión y llamadas telefónicas, y vigilar gases, incendios forestales y volcanes desde arriba."), ()),
         (x("Finding your way", "Cómo encontrar tu camino"), x("GPS works with a group of more than 30 satellites.", "El GPS funciona con un grupo de más de 30 satélites."), ()),
         (x("A view from above the air", "Una vista desde arriba del aire"), x("Some satellites study space itself, from above the atmosphere. NASA says thousands of artificial satellites orbit the Earth, and gives no exact count.", "Algunos satélites estudian el espacio mismo, desde arriba de la atmósfera. La NASA dice que miles de satélites artificiales orbitan la Tierra, y no da una cifra exacta."), ()),
     ),
     "quiz": (
         q("Is the Moon a satellite?", "¿Es la Luna un satélite?", ("Yes, a natural one", "Sí, uno natural"), ("No, only machines are", "No, solo las máquinas lo son"), ("Only when it is full", "Solo cuando está llena"), "Any object that orbits a planet, star or moon is a satellite.", "Cualquier objeto que orbita un planeta, una estrella o una luna es un satélite."),
         q("Which of these do satellites help with?", "¿Con cuál de estas cosas ayudan los satélites?", ("Weather pictures and GPS", "Imágenes del clima y el GPS"), ("Making rain", "Hacer llover"), ("Moving the Moon closer to us", "Mover la Luna"), "NASA lists weather, communications and GPS among their uses.", "La NASA enumera el clima, las comunicaciones y el GPS entre sus usos."),
         q("How many GPS satellites does NASA say there are?", "¿Cuántos satélites GPS dice la NASA que hay?", ("More than 30", "Más de 30"), ("Exactly 3", "Exactamente 3"), ("About a million", "Cerca de un millón"), "NASA says GPS uses a group of more than 30 satellites.", "La NASA dice que el GPS usa un grupo de más de 30 satélites."),
     ),
     "sources": (SATS,), "also": ()},
    {"slug": "planets-to-scale", "title": x("The planets, to scale", "Los planetas, a escala"),
     "intro": x("Distances in the Solar System get huge fast. Scroll and watch each planet appear at its average distance from the Sun.", "Las distancias en el Sistema Solar crecen muy rápido. Desplázate y mira cada planeta aparecer a su distancia media del Sol."),
     "steps": (
         (x("A ruler for space", "Una regla para el espacio"), x("Scientists use the astronomical unit, AU: the average distance between the Sun and the Earth, about 150 million kilometers. Sunlight takes roughly 8 minutes to cross it.", "Los científicos usan la unidad astronómica, UA: la distancia media entre el Sol y la Tierra, unos 150 millones de kilómetros. La luz del Sol tarda unos 8 minutos en recorrerla."), ()),
         (x("The inner planets", "Los planetas interiores"), x("Mercury is 0.4 AU from the Sun, about 58 million kilometers. Venus is 0.72 AU, about 108 million. Earth is 1 AU. Mars is 1.5 AU, about 228 million kilometers.", "Mercurio está a 0.4 UA del Sol, unos 58 millones de kilómetros. Venus está a 0.72 UA, unos 108 millones. La Tierra está a 1 UA. Marte está a 1.5 UA, unos 228 millones de kilómetros."), ()),
         (x("Then a big jump", "Luego un gran salto"), x("Jupiter is 5.2 AU from the Sun, about 778 million kilometers. Saturn is about 9.5 AU, roughly 1.4 billion kilometers.", "Júpiter está a 5.2 UA del Sol, unos 778 millones de kilómetros. Saturno está a unas 9.5 UA, aproximadamente 1,400 millones de kilómetros."), ()),
         (x("The far giants", "Los gigantes lejanos"), x("Uranus is about 19 AU out, roughly 2.9 billion kilometers. Neptune is 30 AU, about 4.5 billion kilometers.", "Urano está a unas 19 UA, aproximadamente 2,900 millones de kilómetros. Neptuno está a 30 UA, unos 4,500 millones de kilómetros."), ()),
         (x("Why the drawing is mostly empty", "Por qué el dibujo está casi vacío"), x("On this line the four inner planets sit bunched near the Sun, and Neptune is thirty times farther out than the Earth. Space is mostly empty.", "En esta línea los cuatro planetas interiores quedan juntos cerca del Sol, y Neptuno está treinta veces más lejos que la Tierra. El espacio está casi vacío."), ()),
     ),
     "quiz": (
         q("What is one astronomical unit?", "¿Qué es una unidad astronómica?", ("The average distance from the Sun to the Earth", "La distancia media del Sol a la Tierra"), ("The width of the Moon as we see it from the Earth", "El ancho de la Luna"), ("One light year", "Un año luz"), "One AU is the average distance between the Sun and the Earth.", "Una UA es la distancia media entre el Sol y la Tierra."),
         q("Which planet is farthest from the Sun?", "¿Qué planeta está más lejos del Sol?", ("Neptune, at 30 AU", "Neptuno, a 30 UA"), ("Mars, at 1.5 AU", "Marte, a 1.5 UA"), ("Jupiter, at 5.2 AU", "Júpiter, a 5.2 UA"), "NASA gives Neptune as the eighth and most distant planet, at 30 AU.", "La NASA da a Neptuno como el octavo y más lejano planeta, a 30 UA."),
         q("About how long does sunlight take to reach the Earth?", "¿Cuánto tarda la luz del Sol en llegar a la Tierra, aproximadamente?", ("About 8 minutes", "Unos 8 minutos"), ("About 8 seconds", "Unos 8 segundos"), ("About 8 hours", "Unas 8 horas"), "NASA says sunlight takes roughly 8 minutes to arrive.", "La NASA dice que la luz del Sol tarda unos 8 minutos en llegar."),
     ),
     "sources": (MERC, VEN, EAR, MARS, JUP, SAT, URA, NEP), "also": ()},
    {"slug": "day-and-night", "title": x("Day and night", "El día y la noche"),
     "intro": x("The Earth turns, so each place gets a day and a night. Here is how long that takes.", "La Tierra gira, así que cada lugar tiene un día y una noche. Esto es cuánto tarda."),
     "steps": (
         (x("The Earth spins", "La Tierra gira"), x("The Earth completes one rotation about every 23.9 hours, so every place on it goes through a day and a night.", "La Tierra completa una rotación cada 23.9 horas, aproximadamente, así que cada lugar pasa por un día y una noche."), ()),
         (x("Day and night, one cycle", "Día y noche, un ciclo"), x("A solar day is one cycle from daytime to nighttime and back. On Earth it is about 24 hours.", "Un día solar es un ciclo de día a noche y de vuelta. En la Tierra dura unas 24 horas."), ()),
         (x("A turn is slightly shorter", "Una vuelta es un poco más corta"), x("One full turn, called a sidereal day, is almost exactly 23 hours 56 minutes.", "Una vuelta completa, llamada día sideral, dura casi exactamente 23 horas y 56 minutos."), ()),
         (x("The tilt and the seasons", "La inclinación y las estaciones"), x("The Earth's axis is tilted 23.4 degrees. NASA says that tilt causes the seasons.", "El eje de la Tierra está inclinado 23.4 grados. La NASA dice que esa inclinación causa las estaciones."), ()),
     ),
     "quiz": (
         q("About how long does one turn of the Earth take?", "¿Cuánto tarda una vuelta de la Tierra, aproximadamente?", ("About 24 hours", "Unas 24 horas"), ("About 12 hours", "Unas 12 horas"), ("About a week", "Cerca de una semana"), "The Earth turns once about every 23.9 hours.", "La Tierra da una vuelta cada 23.9 horas, aproximadamente."),
         q("What causes the seasons, according to NASA?", "¿Qué causa las estaciones, según la NASA?", ("The tilt of the Earth's axis", "La inclinación del eje de la Tierra"), ("The Moon's phase", "La fase de la Luna"), ("The speed of the space station", "La velocidad de la estación"), "The axis tilt of 23.4 degrees causes the seasons.", "La inclinación del eje de 23.4 grados causa las estaciones."),
         q("What is a solar day?", "¿Qué es un día solar?", ("One cycle from day to night and back", "Un ciclo de día a noche y de vuelta"), ("The time it takes the Sun to spin once", "Un día en el Sol"), ("Exactly 23 hours", "Exactamente 23 horas"), "A solar day is one daytime to nighttime cycle, about 24 hours on Earth.", "Un día solar es un ciclo de día a noche, de unas 24 horas en la Tierra."),
     ),
     "sources": (EAR, DAYS), "also": ()},
)


def _spread(lessons):
    """the right answer is not always the first: each question's options are turned by its place (the answer index moves with them)"""
    out = []
    for l in lessons:
        qs = []
        for i, (qq, opts, right, why) in enumerate(l["quiz"]):
            k = (i + len(l["slug"])) % 3
            qs.append((qq, opts[k:] + opts[:k], (right - k) % 3, why))
        out.append({**l, "quiz": tuple(qs)})
    return tuple(out)


LESSONS = _spread(LESSONS)


def es_table():
    keep = {l["title"] for l in LESSONS} | {"Reaching orbit"}
    return {"_note": "Space basics lessons (academy_basics.py --es makes this file).", "exact": {k: v for k, v in ES.items() if k in keep} | {"Space basics": "Conceptos básicos del espacio"},
            "static": {k: v for k, v in ES.items() if k not in keep}}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/74-basics.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
