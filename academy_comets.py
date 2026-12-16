"""Astro Academy, topic 19: Comets and asteroids (/academy/<slug>/, Spanish from es_site.py). Four lessons of 5 or 6 short steps, a three question quiz and a badge
kept only in this browser. Every fact is from a NASA, JPL or ESA page, named under Sources and read on the day in docs/research_comets.json. Gaps: Hayabusa2's pages
(JAXA and NASA) did not load, so it is left out; NASA's pages give no distance in AU for the Kuiper Belt or the Oort Cloud and no count of known asteroids, so none is
written. Our own words; no hyphens in copy. x(english, spanish) keeps its Spanish; the Spanish file is made from ES (`python3 academy_comets.py --es`)."""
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
AST = src("NASA Science: Asteroids", "NASA Science: asteroides", "https://science.nasa.gov/solar-system/asteroids/")
ASTF = src("NASA Science: Asteroid facts", "NASA Science: datos de los asteroides", "https://science.nasa.gov/solar-system/asteroids/facts/")
COM = src("NASA Science: Comets", "NASA Science: cometas", "https://science.nasa.gov/solar-system/comets/")
KUI = src("NASA Science: Kuiper Belt", "NASA Science: el cinturón de Kuiper", "https://science.nasa.gov/solar-system/kuiper-belt/")
OORT = src("NASA Science: Oort Cloud", "NASA Science: la nube de Oort", "https://science.nasa.gov/solar-system/oort-cloud/")
CER = src("NASA Science: Ceres facts", "NASA Science: datos de Ceres", "https://science.nasa.gov/dwarf-planets/ceres/facts/")
OSI = src("NASA Science: OSIRIS REx", "NASA Science: OSIRIS REx", "https://science.nasa.gov/mission/osiris-rex/")
DART = src("NASA Science: DART", "NASA Science: DART", "https://science.nasa.gov/mission/dart/")
DID = src("NASA Science: Didymos", "NASA Science: Didymos", "https://science.nasa.gov/solar-system/asteroids/didymos/")
ROS = src("ESA: Rosetta factsheet", "ESA: ficha técnica de Rosetta", "https://www.esa.int/Science_Exploration/Space_Science/Rosetta/Rosetta_factsheet")
P67 = src("NASA Science: Comet 67P/Churyumov Gerasimenko", "NASA Science: el cometa 67P/Churyumov Gerasimenko", "https://science.nasa.gov/solar-system/comets/67p-churyumov-gerasimenko/")
NEOG = src("NASA JPL CNEOS: NEO groups", "NASA JPL CNEOS: grupos de objetos cercanos a la Tierra", "https://cneos.jpl.nasa.gov/about/neo_groups.html")
CNEOS = src("NASA JPL: About CNEOS", "NASA JPL: acerca de CNEOS", "https://cneos.jpl.nasa.gov/about/cneos.html")
PD = src("NASA Science: Planetary Defense", "NASA Science: defensa planetaria", "https://science.nasa.gov/planetary-defense")
CAD = src("NASA JPL: Close Approach Data API", "NASA JPL: API de datos de aproximaciones cercanas", "https://ssd-api.jpl.nasa.gov/doc/cad.html")

DIAGRAMS = {
    "rock-what": ('<g data-from="1"><path d="M70 230 L100 190 L150 180 L190 215 L170 255 L110 262 Z" ' + S + '/></g><g data-from="2"><path d="M70 120 H110 M70 140 H150" class="arc" ' + S + '/></g>'
                  '<g data-from="3"><circle cx="270" cy="90" r="34" ' + S + '/><circle cx="270" cy="90" r="6" class="dot"/></g><g data-from="4"><path d="M236 110 L90 40" class="arc" ' + S + '/><path d="M240 120 L110 70" class="arc dash" ' + S + '/></g>'
                  '<g data-from="5"><path d="M220 290 H320" ' + S + '/><circle cx="270" cy="290" r="7" class="dot"/></g>'),
    "rock-where": ('<circle cx="60" cy="170" r="16" class="dot"/><g data-from="1"><circle cx="60" cy="170" r="70" class="arc dash" ' + S + '/></g><g data-from="2"><circle cx="120" cy="170" r="5" class="dot"/><circle cx="132" cy="150" r="4" class="dot"/><circle cx="140" cy="190" r="4" class="dot"/><circle cx="150" cy="168" r="6" class="dot"/></g>'
                   '<g data-from="3"><circle cx="60" cy="170" r="125" ' + S + '/></g><g data-from="4"><circle cx="60" cy="170" r="150" class="arc dash" ' + S + '/></g><g data-from="5"><circle cx="60" cy="170" r="165" class="arc" ' + S + '/></g>'
                   '<g data-from="6"><path d="M222 170 H300" ' + S + '/><circle cx="300" cy="170" r="6" class="dot"/></g>'),
    "rock-visit": ('<g data-from="1"><path d="M60 270 C100 200 140 160 190 130" class="arc" ' + S + '/><circle cx="215" cy="115" r="22" ' + S + '/></g><g data-from="2"><path d="M215 137 V160" ' + S + '/><rect x="205" y="160" width="20" height="10" rx="2" class="dot"/></g>'
                   '<g data-from="3"><path d="M215 170 C240 220 200 250 160 280" class="arc dash" ' + S + '/></g><g data-from="4"><circle cx="280" cy="230" r="26" ' + S + '/><circle cx="280" cy="230" r="5" class="dot"/></g>'
                   '<g data-from="5"><path d="M300 90 L262 118" class="arc" ' + S + '/><circle cx="256" cy="122" r="6" class="dot"/></g><g data-from="6"><path d="M60 310 H320" ' + S + '/></g>'),
    "rock-watch": ('<circle cx="90" cy="170" r="18" ' + S + '/><g data-from="1"><circle cx="90" cy="170" r="80" class="arc dash" ' + S + '/></g><g data-from="2"><path d="M300 80 C240 90 190 120 150 170" class="arc" ' + S + '/><circle cx="300" cy="80" r="6" class="dot"/></g>'
                   '<g data-from="3"><circle cx="90" cy="170" r="130" class="arc" ' + S + '/></g><g data-from="4"><path d="M240 250 H320 M240 270 H300" ' + S + '/></g>'
                   '<g data-from="5"><path d="M250 190 L300 230" class="arc" ' + S + '/><path d="M290 214 l12 18 l-20 -2" ' + S + '/></g>'),
}
LABELS = ()


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("rock-what", x("Asteroids and comets", "Asteroides y cometas"),
       x("Both are leftovers from the early solar system, but one is mostly rock and the other is a dirty snowball.", "Ambos son sobras del sistema solar temprano, pero uno es casi todo roca y el otro es una bola de nieve sucia."),
       ((x("Rocky leftovers", "Sobras rocosas"), x("NASA describes asteroids as rocky, airless remnants from the early solar system, about 4.6 billion years ago. They are also called minor planets.", "La NASA describe los asteroides como restos rocosos y sin aire del sistema solar temprano, de hace unos 4,600 millones de años. También se llaman planetas menores."), ()),
        (x("Big and small", "Grandes y pequeños"), x("The largest asteroid, Vesta, is about 530 kilometers across. Others are under 10 meters. NASA lists three common kinds: C type, dark and the most common, S type, silicate and nickel iron, and M type, mostly metal.", "El asteroide más grande, Vesta, mide unos 530 kilómetros de ancho. Otros miden menos de 10 metros. La NASA menciona tres tipos comunes: el tipo C, oscuro y el más común, el tipo S, de silicatos y níquel y hierro, y el tipo M, sobre todo metálico."), ()),
        (x("Not much mass", "No tanta masa"), x("All the asteroids put together have less mass than Earth's Moon, so there are many of them but they add up to little.", "Todos los asteroides juntos tienen menos masa que la Luna de la Tierra, así que son muchos pero suman poco."), ()),
        (x("Cosmic snowballs", "Bolas de nieve cósmicas"), x("NASA calls comets cosmic snowballs of frozen gases, rock and dust. Frozen, a comet is about the size of a small town.", "La NASA llama a los cometas bolas de nieve cósmicas de gases congelados, roca y polvo. Congelado, un cometa tiene el tamaño de un pueblo pequeño."), ()),
        (x("The tail", "La cola"), x("Near the Sun a comet warms up and lets go of dust and gas. That makes a glowing head and a tail that can stretch millions of miles.", "Cerca del Sol un cometa se calienta y suelta polvo y gas. Eso forma una cabeza brillante y una cola que puede extenderse millones de millas."), ())),
       ((x("About how big is the largest asteroid, Vesta?", "¿Más o menos qué tamaño tiene el asteroide más grande, Vesta?"), (x("About 530 kilometers across", "Unos 530 kilómetros de ancho"), x("About 5 meters across", "Unos 5 metros de ancho"), x("As big as Earth", "Tan grande como la Tierra")), 0, x("The lesson says Vesta is about 530 kilometers across.", "La lección dice que Vesta mide unos 530 kilómetros de ancho.")),
        (x("What is a comet mostly made of?", "¿De qué está hecho sobre todo un cometa?"), (x("Frozen gases, rock and dust", "Gases congelados, roca y polvo"), x("Solid iron", "Hierro sólido"), x("Liquid water", "Agua líquida")), 0, x("NASA calls comets snowballs of frozen gases, rock and dust.", "La NASA llama a los cometas bolas de nieve de gases congelados, roca y polvo.")),
        (x("What makes a comet's tail?", "¿Qué forma la cola de un cometa?"), (x("Dust and gas released as it warms near the Sun", "Polvo y gas que suelta al calentarse cerca del Sol"), x("Exhaust from rocket engines left on its icy surface", "El escape de motores de cohete dejados en su superficie helada"), x("Moonlight bending around the comet's frozen core at night", "La luz de la Luna doblándose alrededor del núcleo helado del cometa por la noche")), 0, x("Warming near the Sun lets the comet release dust and gas.", "Al calentarse cerca del Sol el cometa suelta polvo y gas."))),
       (AST, ASTF, COM)),
    _l("rock-where", x("Where small bodies live", "Dónde viven los cuerpos pequeños"),
       x("Most asteroids sit in a belt between Mars and Jupiter, and most comets come from much farther out.", "La mayoría de los asteroides están en un cinturón entre Marte y Júpiter, y la mayoría de los cometas vienen de mucho más lejos."),
       ((x("The main belt", "El cinturón principal"), x("Most asteroids orbit the Sun in the main asteroid belt, between Mars and Jupiter.", "La mayoría de los asteroides orbitan el Sol en el cinturón principal de asteroides, entre Marte y Júpiter."), ()),
        (x("Crowded, but not too crowded", "Lleno, pero no tanto"), x("NASA estimates the belt holds between 1.1 and 1.9 million asteroids larger than 1 kilometer, plus millions of smaller ones.", "La NASA estima que el cinturón tiene entre 1.1 y 1.9 millones de asteroides de más de 1 kilómetro, además de millones más pequeños."), ()),
        (x("The biggest resident", "La mayor habitante"), x("Ceres is the largest object in the belt. Scientists moved it from asteroid to dwarf planet in 2006, and it holds about a quarter of the belt's mass. NASA's Dawn spacecraft arrived there in 2015.", "Ceres es el objeto más grande del cinturón. Los científicos la pasaron de asteroide a planeta enano en 2006, y tiene casi una cuarta parte de la masa del cinturón. La nave Dawn de la NASA llegó allí en 2015."), ()),
        (x("The Kuiper Belt", "El cinturón de Kuiper"), x("Beyond Neptune is the Kuiper Belt, a doughnut shaped region of icy objects. It holds Pluto and most known dwarf planets, and some comets. New Horizons flew past one of its objects, Arrokoth, on 1 January 2019.", "Más allá de Neptuno está el cinturón de Kuiper, una región con forma de dona llena de objetos helados. Allí están Plutón y la mayoría de los planetas enanos conocidos, y algunos cometas. New Horizons pasó junto a uno de sus objetos, Arrokoth, el 1 de enero de 2019."), ()),
        (x("The Oort Cloud", "La nube de Oort"), x("Farther still, scientists think a giant spherical shell of icy, comet like objects surrounds the Sun and everything else. It is so far away that NASA has no direct pictures of it.", "Todavía más lejos, los científicos creen que una gigantesca cáscara esférica de objetos helados parecidos a cometas rodea al Sol y todo lo demás. Está tan lejos que la NASA no tiene fotos directas."), ()),
        (x("Billions of comets", "Miles de millones de cometas"), x("NASA says there are likely billions of comets. In 2010 the NEOWISE telescope saw one from the Oort Cloud, when it was about 600 million kilometers from Earth.", "La NASA dice que probablemente hay miles de millones de cometas. En 2010 el telescopio NEOWISE vio uno de la nube de Oort, cuando estaba a unos 600 millones de kilómetros de la Tierra."), ())),
       ((x("Where is the main asteroid belt?", "¿Dónde está el cinturón principal de asteroides?"), (x("Between Mars and Jupiter", "Entre Marte y Júpiter"), x("Beyond Neptune", "Más allá de Neptuno"), x("Between Earth and Venus", "Entre la Tierra y Venus")), 0, x("The lesson puts the main belt between Mars and Jupiter.", "La lección ubica el cinturón principal entre Marte y Júpiter.")),
        (x("Which region is a doughnut shaped ring of icy objects beyond Neptune?", "¿Qué región es un anillo de objetos helados con forma de dona más allá de Neptuno?"), (x("The Kuiper Belt", "El cinturón de Kuiper"), x("The main asteroid belt", "El cinturón principal de asteroides"), x("The Moon's orbit", "La órbita de la Luna")), 0, x("NASA describes the Kuiper Belt that way.", "La NASA describe así el cinturón de Kuiper.")),
        (x("Why does NASA have no direct pictures of the Oort Cloud?", "¿Por qué la NASA no tiene fotos directas de la nube de Oort?"), (x("It is so far away", "Está muy lejos"), x("It is hidden by Mars", "Lo tapa Marte"), x("It was never real", "Nunca fue real")), 0, x("NASA says it is too far away for direct images.", "La NASA dice que está demasiado lejos para tener imágenes directas."))),
       (ASTF, CER, KUI, OORT, COM)),
    _l("rock-visit", x("Visiting and sampling small bodies", "Visitar y tomar muestras de cuerpos pequeños"),
       x("Spacecraft have touched an asteroid, landed on a comet and crashed into a moonlet on purpose.", "Las naves han tocado un asteroide, aterrizado en un cometa y chocado a propósito contra una lunita."),
       ((x("OSIRIS REx launches", "Despega OSIRIS REx"), x("NASA's OSIRIS REx launched on 8 September 2016 to visit Bennu, an asteroid that comes near Earth.", "OSIRIS REx de la NASA despegó el 8 de septiembre de 2016 para visitar a Bennu, un asteroide que pasa cerca de la Tierra."), ()),
        (x("A quick touch", "Un toque rápido"), x("On 20 October 2020 the spacecraft briefly touched Bennu's surface to collect rocks and dust.", "El 20 de octubre de 2020 la nave tocó brevemente la superficie de Bennu para recoger rocas y polvo."), ()),
        (x("Home in Utah", "A casa, en Utah"), x("The sample capsule landed at a military range in Utah on 24 September 2023. The sample weighed 121.6 grams, more than twice the mission's requirement of 70.3 grams.", "La cápsula con la muestra aterrizó en un campo militar de Utah el 24 de septiembre de 2023. La muestra pesó 121.6 gramos, más del doble del requisito de la misión, de 70.3 gramos."), ()),
        (x("Rosetta meets a comet", "Rosetta encuentra un cometa"), x("ESA's Rosetta reached comet 67P on 6 August 2014 and delivered the Philae lander on 12 November 2014. NASA calls 67P the first comet orbited and landed on by robotic spacecraft from Earth.", "Rosetta de la ESA llegó al cometa 67P el 6 de agosto de 2014 y entregó el módulo Philae el 12 de noviembre de 2014. La NASA llama a 67P el primer cometa orbitado y aterrizado por naves robóticas de la Tierra."), ()),
        (x("A planned crash", "Un choque planeado"), x("DART launched on 23 November 2021 and hit Dimorphos on 26 September 2022. Dimorphos is a small moon, about 160 meters wide, that circles the asteroid Didymos, about 780 meters wide.", "DART despegó el 23 de noviembre de 2021 y chocó con Dimorphos el 26 de septiembre de 2022. Dimorphos es una lunita de unos 160 metros de ancho que gira alrededor del asteroide Didymos, de unos 780 metros."), ()),
        (x("Why visit at all", "Para qué ir"), x("Bringing a sample home lets labs study material left from the early solar system. Rosetta's instruments found, among other things, the amino acid glycine at a comet.", "Traer una muestra permite que los laboratorios estudien material sobrante del sistema solar temprano. Los instrumentos de Rosetta encontraron, entre otras cosas, el aminoácido glicina en un cometa."), ())),
       ((x("What did OSIRIS REx bring back?", "¿Qué trajo de vuelta OSIRIS REx?"), (x("A sample from the asteroid Bennu", "Una muestra del asteroide Bennu"), x("A piece of the Moon", "Un pedazo de la Luna"), x("A comet's tail", "La cola de un cometa")), 0, x("Its capsule landed in Utah with a Bennu sample.", "Su cápsula aterrizó en Utah con una muestra de Bennu.")),
        (x("What was special about comet 67P?", "¿Qué tuvo de especial el cometa 67P?"), (x("The first comet orbited and landed on by spacecraft", "El primer cometa en ser orbitado y en recibir un aterrizaje de una nave"), x("It is the biggest comet that astronomers have ever found", "Es el cometa más grande que los astrónomos han encontrado"), x("It has no tail and never comes anywhere near the Sun", "No tiene cola y nunca se acerca al Sol")), 0, x("NASA calls it that.", "La NASA lo llama así.")),
        (x("What did DART hit?", "¿Con qué chocó DART?"), (x("Dimorphos, a small moon of the asteroid Didymos", "Dimorphos, una lunita del asteroide Didymos"), x("The Sun", "El Sol"), x("Jupiter", "Júpiter")), 0, x("The lesson says DART hit Dimorphos on 26 September 2022.", "La lección dice que DART chocó con Dimorphos el 26 de septiembre de 2022."))),
       (OSI, ROS, P67, DART, DID)),
    _l("rock-watch", x("Watching for close ones", "Vigilar a los que pasan cerca"),
       x("Teams track objects that come near Earth, and DART showed that a nudge can change an asteroid's path.", "Hay equipos que siguen a los objetos que pasan cerca de la Tierra, y DART mostró que un empujón puede cambiar la ruta de un asteroide."),
       ((x("What counts as near", "Qué cuenta como cerca"), x("NASA calls asteroids and comets that come within 1.3 AU of the Sun a near Earth object. One AU is the distance from Earth to the Sun. Most are asteroids.", "La NASA llama objeto cercano a la Tierra a los asteroides y cometas que llegan a menos de 1.3 UA del Sol. Una UA es la distancia de la Tierra al Sol. La mayoría son asteroides."), ()),
        (x("The ones to watch", "Los que hay que vigilar"), x("A potentially hazardous asteroid can pass within 0.05 AU of Earth's orbit, about 7.5 million kilometers, and is about 140 meters or larger. The name is about watching, not about a warning.", "Un asteroide potencialmente peligroso puede pasar a 0.05 UA de la órbita de la Tierra, unos 7.5 millones de kilómetros, y mide unos 140 metros o más. El nombre habla de vigilar, no de una alerta."), ()),
        (x("Who does the math", "Quién hace las cuentas"), x("NASA's Center for Near Earth Object Studies, at JPL, works out the orbits of these objects. Its Sentry system looks at possible orbits over the next century, and Scout checks new reports before they are confirmed.", "El Centro de Estudios de Objetos Cercanos a la Tierra de la NASA, en JPL, calcula las órbitas de estos objetos. Su sistema Sentry revisa órbitas posibles durante el próximo siglo, y Scout revisa los reportes nuevos antes de que se confirmen."), ()),
        (x("Planetary defense", "Defensa planetaria"), x("NASA set up its Planetary Defense Coordination Office in 2016. NEO Surveyor, a planned infrared space telescope, is meant to help find most of the potentially hazardous objects.", "La NASA creó su Oficina de Coordinación de Defensa Planetaria en 2016. NEO Surveyor, un telescopio espacial infrarrojo planeado, busca ayudar a encontrar la mayoría de los objetos potencialmente peligrosos."), ()),
        (x("A test nudge", "Un empujón de prueba"), x("DART's hit shortened Dimorphos' orbit around Didymos by 33 minutes, from about 12 hours. NASA had set 73 seconds as the mark for success.", "El choque de DART acortó en 33 minutos la órbita de Dimorphos alrededor de Didymos, de unas 12 horas. La NASA había fijado 73 segundos como la meta de éxito."), ()),
        (x("Look it up yourself", "Míralo tú mismo"), x("JPL publishes close approach data for asteroids and comets in its Small Body Database. The asteroid card on Space today shows close passes from NASA JPL's data.", "JPL publica datos de aproximaciones cercanas de asteroides y cometas de su Base de Datos de Cuerpos Pequeños. La tarjeta de asteroides de Space today muestra pasos cercanos con datos de NASA JPL."), ())),
       ((x("How far is one AU?", "¿A qué distancia está una UA?"), (x("From Earth to the Sun", "De la Tierra al Sol"), x("From Earth to the Moon", "De la Tierra a la Luna"), x("One kilometer", "Un kilómetro")), 0, x("The lesson says one AU is the distance from Earth to the Sun.", "La lección dice que una UA es la distancia de la Tierra al Sol.")),
        (x("What does Sentry do?", "¿Qué hace Sentry?"), (x("Looks at possible orbits over the next century", "Revisa órbitas posibles durante el próximo siglo"), x("Launches rockets", "Lanza cohetes"), x("Names comets", "Pone nombre a los cometas")), 0, x("The lesson says Sentry looks a century ahead.", "La lección dice que Sentry mira un siglo adelante.")),
        (x("By how much did DART shorten Dimorphos' orbit?", "¿Cuánto acortó DART la órbita de Dimorphos?"), (x("33 minutes", "33 minutos"), x("33 seconds", "33 segundos"), x("33 days", "33 días")), 0, x("The lesson says 33 minutes, against a 73 second goal.", "La lección dice 33 minutos, frente a una meta de 73 segundos."))),
       (NEOG, CNEOS, PD, DID, CAD)),
)

ES["Comets and asteroids, what they are, where they live, how spacecraft visit them and how we watch for close ones, in the words of NASA and ESA."] = "Cometas y asteroides: qué son, dónde viven, cómo los visitan las naves y cómo vigilamos a los que pasan cerca, con las palabras de la NASA y la ESA."
UI_ES = {"Comets and asteroids": "Cometas y asteroides"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Comets and asteroids lessons (academy_comets.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-comets.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
