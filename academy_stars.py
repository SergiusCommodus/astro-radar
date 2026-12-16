"""Astro Academy, topic 5: Stars and the universe (/academy/<slug>/, Spanish from es_site.py). Six lessons: our Sun, how the Earth moves, the Moon's phases,
the Solar System in the Milky Way, exoplanets, and cosmic history. Every fact was read on a NASA Science page listed under Sources, on the day in
academy_lessons.CHECKED. Where two NASA pages give different numbers (the Sun's age 4.5 or 4.6 billion years, the galactic orbit 230 or 240 million
years) the lesson says both. Not included, because no NASA page read said it: the Sun's distance from the galaxy's centre, the Milky Way's star count,
a dated count of confirmed exoplanets, and the age of the universe as a plain statement. Our own words; no hyphens in copy.
`python3 academy_stars.py --es` writes data/es/75-stars.json."""
import json
import pathlib
import sys

ES = {}


def x(en, es):
    ES[en] = es
    return en


S = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'


def moons():
    """the eight phases in a row (a shaded disc over a ring); the first four appear at step 4, the rest at step 5"""
    names = (("New Moon", "Luna nueva"), ("Waxing crescent", "Luna creciente"), ("First quarter", "Cuarto creciente"), ("Waxing gibbous", "Gibosa creciente"),
             ("Full Moon", "Luna llena"), ("Waning gibbous", "Gibosa menguante"), ("Third quarter", "Cuarto menguante"), ("Waning crescent", "Luna menguante"))
    lit = (0.0, 0.25, 0.5, 0.75, 1.0, 0.75, 0.5, 0.25)
    out = ""
    for i, ((en, es), f) in enumerate(zip(names, lit)):
        x(en, es)
        cx, cy = 60 + (i % 4) * 80, 120 + (i // 4) * 120
        k = 4 if i < 4 else 5
        sh = ""
        if f >= 1.0:
            sh = f'<circle cx="{cx}" cy="{cy}" r="26" fill="currentColor" opacity=".6"/>'
        elif f > 0:
            right = i < 4
            dx = (1 - 2 * f) * 26
            d = f"M{cx} {cy - 26} A26 26 0 0 {1 if right else 0} {cx} {cy + 26} A{abs(dx) + 0.1:.1f} 26 0 0 {0 if (f < 0.5) == right else 1} {cx} {cy - 26}Z"
            sh = f'<path d="{d}" fill="currentColor" opacity=".6"/>'
        out += (f'<g data-from="{k}"><circle cx="{cx}" cy="{cy}" r="26" {S}/>{sh}<text x="{cx}" y="{cy + 48}" text-anchor="middle" class="lbl sm">{en}</text></g>')
    return out


def milky():
    out = '<ellipse cx="180" cy="190" rx="150" ry="62" ' + S + ' data-from="1"/><circle cx="180" cy="190" r="10" fill="currentColor" opacity=".5" data-from="1"/>'
    out += '<circle cx="262" cy="190" r="6" class="dot" data-from="2"/>'
    out += '<ellipse cx="180" cy="190" rx="82" ry="34" class="arc dash" ' + S + ' data-from="3"/>'
    return out


DIAGRAMS = {
    "our-sun": '<circle cx="90" cy="190" r="70" fill="currentColor" opacity=".25"/><circle cx="90" cy="190" r="70" ' + S + '/><path d="M170 190 H310" class="arc dash" data-from="2" ' + S + '/><circle cx="318" cy="190" r="8" class="dot" data-from="2"/>',
    "earth-moves": '<ellipse cx="180" cy="200" rx="140" ry="60" class="arc dash" ' + S + ' data-from="3"/><circle cx="180" cy="200" r="22" fill="currentColor" opacity=".3"/><circle cx="320" cy="200" r="9" class="dot" data-from="3"/><path d="M296 160 L344 240" ' + S + ' data-from="2"/><path d="M360 150 a40 40 0 0 1 0 100" class="arc" ' + S + ' data-from="1"/>',
    "moon-phases": moons(),
    "milky-way": milky(),
    "exoplanets": '<circle cx="110" cy="130" r="36" fill="currentColor" opacity=".3"/><circle cx="110" cy="130" r="36" ' + S + '/><circle cx="196" cy="130" r="8" class="dot" data-from="1"/><path d="M40 300 H320 M40 260 H120 L130 280 H210 L220 260 H320" class="arc" ' + S + ' data-from="3"/>',
    "cosmic-history": '<path d="M120 30 V330" stroke="currentColor" stroke-width="2" opacity=".35"/>' + "".join(
        f'<g data-from="{i + 1}"><circle cx="120" cy="{y}" r="7" class="dot"/><text x="140" y="{y + 5}" class="lbl">{t}</text></g>'
        for i, (y, t) in enumerate([(50, x("Inflation", "Inflación")), (110, x("The dark time", "La época oscura")), (170, x("First stars", "Primeras estrellas")), (230, x("Sun and Earth", "Sol y Tierra")), (290, x("Today", "Hoy"))])),
}
LABELS = ("Inflation", "The dark time", "First stars", "Sun and Earth", "Today", "New Moon", "Waxing crescent", "First quarter", "Waxing gibbous", "Full Moon", "Waning gibbous", "Third quarter", "Waning crescent")

SUN = ("NASA Science: Sun facts", "https://science.nasa.gov/sun/facts/")
EAR = ("NASA Science: Facts about Earth", "https://science.nasa.gov/earth/facts/")
MPH = ("NASA Science: Moon phases", "https://science.nasa.gov/moon/moon-phases/")
SSF = ("NASA Science: Solar System facts", "https://science.nasa.gov/solar-system/facts/")
GAL = ("NASA Science: Galaxies", "https://science.nasa.gov/universe/galaxies/")
MWG = ("NASA Science: The Milky Way galaxy", "https://science.nasa.gov/resource/the-milky-way-galaxy/")
EXO = ("NASA Science: Exoplanets", "https://science.nasa.gov/exoplanets/")
COS = ("NASA Science: Cosmic history overview", "https://science.nasa.gov/universe/overview/")
BB = ("NASA Science: The Big Bang", "https://science.nasa.gov/universe/the-big-bang/")
DE = ("NASA Science: What is dark energy?", "https://science.nasa.gov/dark-energy/")
for t, _ in (SUN, EAR, MPH, SSF, GAL, MWG, EXO, COS, BB, DE):
    ES[t] = (t.replace("Sun facts", "datos del Sol").replace("Facts about Earth", "datos sobre la Tierra").replace("Moon phases", "fases de la Luna")
             .replace("Solar System facts", "datos del Sistema Solar").replace("Galaxies", "galaxias").replace("The Milky Way galaxy", "la galaxia Vía Láctea")
             .replace("Exoplanets", "exoplanetas").replace("Cosmic history overview", "resumen de la historia cósmica").replace("The Big Bang", "el Big Bang")
             .replace("What is dark energy?", "¿Qué es la energía oscura?"))


def q(qen, qes, a, b, c, why_en, why_es):
    return (x(qen, qes), (x(a[0], a[1]), x(b[0], b[1]), x(c[0], c[1])), 0, x(why_en, why_es))


LESSONS = (
    {"slug": "our-sun", "title": x("Our Sun and its neighbors", "Nuestro Sol y sus vecinas"),
     "intro": x("The Sun is a star, and the closest one. The next ones are far away.", "El Sol es una estrella, y la más cercana. Las siguientes están muy lejos."),
     "steps": (
         (x("A yellow dwarf", "Una enana amarilla"), x("NASA describes the Sun as a yellow dwarf star, a main sequence star of type G2 V. It formed about 4.5 to 4.6 billion years ago, and NASA's pages give both numbers.", "La NASA describe al Sol como una estrella enana amarilla, una estrella de secuencia principal de tipo G2 V. Se formó hace unos 4,500 a 4,600 millones de años, y las páginas de la NASA dan ambas cifras."), ()),
         (x("How far it is", "A qué distancia está"), x("The Sun is about 93 million miles, or 150 million kilometers, from the Earth.", "El Sol está a unos 93 millones de millas, o 150 millones de kilómetros, de la Tierra."), ()),
         (x("Almost all of the mass", "Casi toda la masa"), x("The Sun holds 99.8 percent of the mass of the whole Solar System.", "El Sol contiene el 99.8 por ciento de la masa de todo el Sistema Solar."), ()),
         (x("The nearest other stars", "Las estrellas más cercanas"), x("Proxima Centauri, a red dwarf, is 4.24 light years away. Alpha Centauri A and B, two sunlike stars that orbit each other, are 4.37 light years away.", "Próxima Centauri, una enana roja, está a 4.24 años luz. Alfa Centauri A y B, dos estrellas parecidas al Sol que orbitan una a la otra, están a 4.37 años luz."), ()),
     ),
     "quiz": (
         q("What kind of star is the Sun?", "¿Qué tipo de estrella es el Sol?", ("A yellow dwarf", "Una enana amarilla"), ("A red giant", "Una gigante roja"), ("A neutron star", "Una estrella de neutrones"), "NASA calls it a G2 V yellow dwarf, main sequence star.", "La NASA la llama una estrella enana amarilla de secuencia principal G2 V."),
         q("How much of the Solar System's mass is in the Sun?", "¿Cuánta de la masa del Sistema Solar está en el Sol?", ("99.8 percent", "El 99.8 por ciento"), ("About half", "Cerca de la mitad"), ("About 10 percent", "Cerca del 10 por ciento"), "NASA says the Sun accounts for 99.8 percent of the mass.", "La NASA dice que el Sol aporta el 99.8 por ciento de la masa."),
         q("Which star is the nearest after the Sun, by NASA's numbers?", "¿Qué estrella es la más cercana después del Sol, según la NASA?", ("Proxima Centauri, 4.24 light years", "Próxima Centauri, a 4.24 años luz"), ("Sirius, only 1 light year away", "Sirio, a 1 año luz"), ("Polaris, only about 2 light years away", "Polaris, a 2 años luz"), "NASA lists Proxima Centauri at 4.24 light years.", "La NASA da a Próxima Centauri a 4.24 años luz."),
     ),
     "sources": (SUN,), "also": ()},
    {"slug": "earth-moves", "title": x("How the Earth moves", "Cómo se mueve la Tierra"),
     "intro": x("The Earth spins, travels around the Sun and leans. Together these give us days, years and seasons.", "La Tierra gira, viaja alrededor del Sol y está inclinada. Juntos esos movimientos nos dan los días, los años y las estaciones."),
     "steps": (
         (x("The spin", "El giro"), x("The Earth completes one rotation every 23.9 hours.", "La Tierra completa una rotación cada 23.9 horas."), ()),
         (x("The lean", "La inclinación"), x("The Earth's axis is tilted 23.4 degrees from the plane of its orbit.", "El eje de la Tierra está inclinado 23.4 grados respecto al plano de su órbita."), ()),
         (x("The trip around the Sun", "El viaje alrededor del Sol"), x("One trip around the Sun takes 365.25 days, which is a year.", "Una vuelta alrededor del Sol tarda 365.25 días, que es un año."), ()),
         (x("Seasons", "Estaciones"), x("NASA says the tilt causes the seasons. When the northern half leans toward the Sun it gets more direct heating and has summer, while the southern half has winter. Six months later it flips.", "La NASA dice que la inclinación causa las estaciones. Cuando la mitad norte se inclina hacia el Sol recibe un calentamiento más directo y tiene verano, mientras la mitad sur tiene invierno. Seis meses después se invierte."), ()),
     ),
     "quiz": (
         q("How long is one trip around the Sun?", "¿Cuánto dura una vuelta alrededor del Sol?", ("About 365.25 days", "Unos 365.25 días"), ("About 24 hours", "Unas 24 horas"), ("About 29.5 days", "Unos 29.5 días"), "NASA gives 365.25 days.", "La NASA da 365.25 días."),
         q("What causes the seasons?", "¿Qué causa las estaciones?", ("The tilt of the Earth's axis", "La inclinación del eje de la Tierra"), ("The Earth getting closer to the Sun", "Que la Tierra se acerque al Sol"), ("The phase of the Moon", "La fase de la Luna"), "NASA says the 23.4 degree tilt causes the seasons.", "La NASA dice que la inclinación de 23.4 grados causa las estaciones."),
         q("How long is one rotation of the Earth?", "¿Cuánto dura una rotación de la Tierra?", ("23.9 hours", "23.9 horas"), ("365 days", "365 días"), ("29.5 days", "29.5 días"), "NASA gives 23.9 hours for one rotation.", "La NASA da 23.9 horas por rotación."),
     ),
     "sources": (EAR,), "also": ()},
    {"slug": "moon-phases", "title": x("The phases of the Moon", "Las fases de la Luna"),
     "intro": x("The Moon looks different through the month. Scroll to step through the eight phases.", "La Luna se ve distinta a lo largo del mes. Desplázate para recorrer las ocho fases."),
     "steps": (
         (x("Half is always lit", "La mitad siempre está iluminada"), x("The Sun always lights half of the Moon.", "El Sol siempre ilumina la mitad de la Luna."), ()),
         (x("Borrowed light", "Luz prestada"), x("The Moon makes no light of its own. What we see is reflected sunlight.", "La Luna no produce luz propia. Lo que vemos es luz del Sol reflejada."), ()),
         (x("Why it changes", "Por qué cambia"), x("The phases happen because the amount of the lit half we can see from Earth changes as the Moon moves around its orbit. The cycle repeats every 29.5 days.", "Las fases ocurren porque la cantidad de la mitad iluminada que vemos desde la Tierra cambia mientras la Luna recorre su órbita. El ciclo se repite cada 29.5 días."), ()),
         (x("Growing: the first four", "Creciendo: las primeras cuatro"), x("The cycle starts at New Moon, then comes waxing crescent, first quarter and waxing gibbous.", "El ciclo empieza en luna nueva, luego viene la luna creciente, el cuarto creciente y la gibosa creciente."), ()),
         (x("Shrinking: the last four", "Menguando: las últimas cuatro"), x("Full Moon is next, then waning gibbous, third quarter, which is also called last quarter, and waning crescent.", "Sigue la luna llena, luego la gibosa menguante, el cuarto menguante, que también se llama último cuarto, y la luna menguante."), ()),
     ),
     "quiz": (
         q("Does the Moon make its own light?", "¿La Luna produce su propia luz?", ("No, it reflects sunlight", "No, refleja la luz del Sol"), ("Yes, a little", "Sí, un poco"), ("Only at full Moon", "Solo en luna llena"), "NASA says the Moon makes no light of its own.", "La NASA dice que la Luna no produce luz propia."),
         q("How long is the cycle of phases?", "¿Cuánto dura el ciclo de fases?", ("29.5 days", "29.5 días"), ("7 days", "7 días"), ("365 days", "365 días"), "The cycle repeats every 29.5 days.", "El ciclo se repite cada 29.5 días."),
         q("What comes right after New Moon?", "¿Qué viene justo después de la luna nueva?", ("Waxing crescent", "Luna creciente"), ("Full Moon", "Luna llena"), ("Third quarter", "Cuarto menguante"), "The order starts New Moon, waxing crescent, first quarter.", "El orden empieza con luna nueva, luna creciente, cuarto creciente."),
     ),
     "sources": (MPH,), "also": ()},
    {"slug": "milky-way", "title": x("The Solar System in the Milky Way", "El Sistema Solar en la Vía Láctea"),
     "intro": x("The Sun and its planets are not standing still. They travel around the center of our galaxy.", "El Sol y sus planetas no están quietos. Viajan alrededor del centro de nuestra galaxia."),
     "steps": (
         (x("Our galaxy", "Nuestra galaxia"), x("The Milky Way's disk of stars spans more than 100,000 light years.", "El disco de estrellas de la Vía Láctea mide más de 100,000 años luz de ancho."), ()),
         (x("Where we are", "Dónde estamos"), x("Earth sits on a spiral arm roughly halfway from the center. The Sun lies near a small partial arm called the Orion Arm.", "La Tierra está en un brazo espiral más o menos a medio camino del centro. El Sol está cerca de un brazo parcial pequeño llamado Brazo de Orión."), ()),
         (x("Moving fast", "Moviéndose rápido"), x("The Solar System orbits the galaxy's center at about 515,000 miles an hour, which is 828,000 kilometers an hour.", "El Sistema Solar orbita el centro de la galaxia a unas 515,000 millas por hora, que son 828,000 kilómetros por hora."), ()),
         (x("One slow lap", "Una vuelta lenta"), x("One trip around the galaxy takes roughly 230 to 240 million years. NASA's pages give both numbers.", "Una vuelta a la galaxia tarda aproximadamente de 230 a 240 millones de años. Las páginas de la NASA dan ambas cifras."), ()),
     ),
     "quiz": (
         q("About how long does one lap around the galaxy take?", "¿Cuánto tarda, aproximadamente, una vuelta a la galaxia?", ("Roughly 230 to 240 million years", "Aproximadamente de 230 a 240 millones de años"), ("About a year", "Cerca de un año"), ("About 1,000 years", "Cerca de 1,000 años"), "NASA gives about 230 to 240 million years.", "La NASA da de 230 a 240 millones de años, aproximadamente."),
         q("What is the arm near the Sun called?", "¿Cómo se llama el brazo cercano al Sol?", ("The Orion Arm", "El Brazo de Orión"), ("The Perseus Arm", "El Brazo de Perseo"), ("The Moon Arm", "El Brazo de la Luna"), "NASA says the Sun lies near the Orion Arm.", "La NASA dice que el Sol está cerca del Brazo de Orión."),
         q("How wide is the Milky Way's disk?", "¿Qué tan ancho es el disco de la Vía Láctea?", ("More than 100,000 light years", "Más de 100,000 años luz"), ("About 100 light years", "Unos 100 años luz"), ("About 1 light year", "Cerca de 1 año luz"), "NASA says it spans more than 100,000 light years.", "La NASA dice que mide más de 100,000 años luz."),
     ),
     "sources": (SSF, GAL, MWG), "also": ()},
    {"slug": "exoplanets", "title": x("Planets around other stars", "Planetas alrededor de otras estrellas"),
     "intro": x("Our Sun is not the only star with planets. NASA counts thousands of them.", "El Sol no es la única estrella con planetas. La NASA cuenta miles."),
     "steps": (
         (x("What an exoplanet is", "Qué es un exoplaneta"), x("An exoplanet is any planet beyond our Solar System. Most orbit other stars, and some free floating ones orbit none.", "Un exoplaneta es cualquier planeta fuera de nuestro Sistema Solar. La mayoría orbita otras estrellas, y algunos que flotan libres no orbitan ninguna."), ()),
         (x("How many", "Cuántos hay"), x("NASA reports more than 6,000 confirmed exoplanets, out of the billions it believes exist.", "La NASA reporta más de 6,000 exoplanetas confirmados, de los miles de millones que cree que existen."), ()),
         (x("Finding them: dips", "Cómo se encuentran: atenuaciones"), x("In the transit method, a planet passing in front of its star makes the star's light dip a little. TESS watches for this.", "En el método de tránsito, un planeta que pasa frente a su estrella hace que la luz de la estrella baje un poco. TESS busca esto."), ()),
         (x("Finding them: bending light", "Cómo se encuentran: luz curvada"), x("In microlensing, the gravity of a nearer star magnifies the light of a farther one, and a planet can show up in that light.", "En la microlente, la gravedad de una estrella más cercana amplifica la luz de una más lejana, y un planeta puede notarse en esa luz."), ()),
     ),
     "quiz": (
         q("What is an exoplanet?", "¿Qué es un exoplaneta?", ("A planet beyond our Solar System", "Un planeta fuera de nuestro Sistema Solar"), ("A moon of Jupiter", "Una luna de Júpiter"), ("A very small star", "Una estrella muy pequeña"), "NASA defines it as any planet beyond our Solar System.", "La NASA lo define como cualquier planeta fuera de nuestro Sistema Solar."),
         q("What does the transit method look for?", "¿Qué busca el método de tránsito?", ("A small dip in a star's light", "Una pequeña baja en la luz de una estrella"), ("A planet's radio signal", "La señal de radio de un planeta"), ("A star exploding", "Una estrella que explota"), "A planet crossing its star makes the light dip.", "Un planeta que cruza su estrella hace bajar la luz."),
         q("About how many exoplanets has NASA confirmed?", "¿Cuántos exoplanetas ha confirmado la NASA, aproximadamente?", ("More than 6,000", "Más de 6,000"), ("About 60", "Unos 60"), ("About 600", "Unos 600"), "NASA's page says more than 6,000.", "La página de la NASA dice más de 6,000."),
     ),
     "sources": (EXO,), "also": ()},
    {"slug": "cosmic-history", "title": x("From the Big Bang to today", "Del Big Bang a hoy"),
     "intro": x("A short walk through the history of the universe, and what scientists are still working out.", "Un recorrido corto por la historia del universo, y lo que los científicos aún están descifrando."),
     "steps": (
         (x("The Big Bang", "El Big Bang"), x("NASA's Cosmic History page places cosmic inflation around 13.8 billion years ago. It describes the Big Bang as the moment inflation ended, when the energy driving it passed into matter and light.", "La página de Historia cósmica de la NASA ubica la inflación cósmica hace unos 13,800 millones de años. Describe el Big Bang como el momento en que terminó la inflación, cuando la energía que la impulsaba pasó a la materia y la luz."), ()),
         (x("The dark time", "La época oscura"), x("After the first light was released, the universe stayed dark for about 200 million years.", "Después de que se liberó la primera luz, el universo se mantuvo oscuro por unos 200 millones de años."), ()),
         (x("The first stars", "Las primeras estrellas"), x("Then the first stars formed. NASA says they were 30 to 300 times more massive than our Sun and millions of times brighter.", "Entonces se formaron las primeras estrellas. La NASA dice que tenían de 30 a 300 veces la masa de nuestro Sol y eran millones de veces más brillantes."), ()),
         (x("The Sun and Earth", "El Sol y la Tierra"), x("Our Solar System formed about 4.6 billion years ago from a collapsing cloud of gas and dust.", "Nuestro Sistema Solar se formó hace unos 4,600 millones de años a partir de una nube de gas y polvo que se colapsó."), ()),
         (x("Still being studied", "Aún en estudio"), x("Scientists suspect a mysterious substance they call dark energy is making the expansion of the universe speed up. NASA says we do not know what it is.", "Los científicos sospechan que una sustancia misteriosa que llaman energía oscura hace que la expansión del universo se acelere. La NASA dice que no sabemos qué es."), ()),
     ),
     "quiz": (
         q("What did the first stars look like, by NASA's page?", "¿Cómo eran las primeras estrellas, según la página de la NASA?", ("Much more massive and brighter than the Sun", "Mucho más masivas y brillantes que el Sol"), ("Smaller than the Sun", "Más pequeñas que el Sol"), ("The same as the Sun", "Iguales al Sol"), "NASA says 30 to 300 times the Sun's mass and millions of times brighter.", "La NASA dice de 30 a 300 veces la masa del Sol y millones de veces más brillantes."),
         q("Do scientists know what dark energy is?", "¿Saben los científicos qué es la energía oscura?", ("No, it is still a mystery", "No, sigue siendo un misterio"), ("Yes, it is a kind of light", "Sí, es un tipo de luz"), ("Yes, it is the Moon's pull", "Sí, es la atracción de la Luna"), "NASA calls it a mysterious something and says we do not know what it is.", "La NASA la llama algo misterioso y dice que no sabemos qué es."),
         q("About when did the Solar System form?", "¿Cuándo se formó, aproximadamente, el Sistema Solar?", ("About 4.6 billion years ago", "Hace unos 4,600 millones de años"), ("About 4,600 years ago", "Hace unos 4,600 años"), ("About 46 million years ago", "Hace unos 46 millones de años"), "NASA says about 4.6 billion years ago.", "La NASA dice que hace unos 4,600 millones de años."),
     ),
     "sources": (COS, BB, DE, SSF), "also": ()},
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
    keep = {l["title"] for l in LESSONS}
    return {"_note": "Stars and the universe lessons (academy_stars.py --es makes this file).", "exact": {k: v for k, v in ES.items() if k in keep} | {"Stars and the universe": "Estrellas y el universo"},
            "static": {k: v for k, v in ES.items() if k not in keep}}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/75-stars.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
