"""Astro Academy, topic 2: Apollo and the Moon (/academy/<slug>/, Spanish from es_site.py). Five lessons, 5 or 6 short steps each, a three question quiz
and a badge kept only in this browser. Every fact is on a NASA page listed under Sources, read on the day in academy_lessons.CHECKED (research notes:
docs/ACADEMY.md). Our own words; no hyphens in copy. x(english, spanish) keeps each string beside its Spanish; the Spanish file is made from ES
(`python3 academy_apollo.py --es`) so the two cannot drift."""
import json
import pathlib
import sys

from academy_apollo_diagrams import timeline, trip

ES = {}


def x(en, es):
    ES[en] = es
    return en


MERC = ("NASA: Project Mercury", "https://www.nasa.gov/project-mercury/")
GEM = ("NASA: Project Gemini", "https://www.nasa.gov/gemini/")
GEM8 = ("NASA: Gemini VIII", "https://www.nasa.gov/mission/gemini-viii/")
A8 = ("NASA: Apollo 8", "https://www.nasa.gov/mission/apollo-8/")
A11 = ("NASA: Apollo 11", "https://www.nasa.gov/mission/apollo-11/")
A11O = ("NASA: Apollo 11 mission overview", "https://www.nasa.gov/history/apollo-11-mission-overview/")
A13 = ("NASA: Apollo 13", "https://www.nasa.gov/mission/apollo-13/")
A17 = ("NASA: Apollo 17", "https://www.nasa.gov/mission/apollo-17/")
A17D = ("NASA: Apollo 17 mission details", "https://www.nasa.gov/missions/apollo/apollo-17-mission-details/")
AR1 = ("NASA: Artemis I", "https://www.nasa.gov/mission/artemis-i/")
AR2 = ("NASA: Artemis II", "https://www.nasa.gov/mission/artemis-ii/")
AR3 = ("NASA: Artemis III", "https://www.nasa.gov/missions/artemis/artemis-iii/")
for t, _ in (MERC, GEM, GEM8, A8, A11, A11O, A13, A17, A17D, AR1, AR2, AR3):
    ES[t] = t.replace("NASA: Project", "NASA: Proyecto").replace("mission overview", "resumen de la misión").replace("mission details", "detalles de la misión")

DIAGRAMS = {
    "before-apollo": timeline(("1961", "1962", "1965", "1965", "1966")),
    "apollo-8": trip(0),
    "apollo-11": trip(0),
    "apollo-13-17": timeline(("1970", "1970", "1970", "1972", "1972", "1972")),
    "artemis": trip(0),
}
LABELS = ()

LESSONS = (
    {"slug": "before-apollo", "title": x("Mercury and Gemini", "Mercury y Gemini"),
     "intro": x("Before anyone went to the Moon, NASA learned the basics in two small programs, one step at a time.", "Antes de que alguien fuera a la Luna, la NASA aprendió lo básico en dos programas pequeños, paso a paso."),
     "steps": (
         (x("May 5, 1961: the first American in space", "5 de mayo de 1961: el primer estadounidense en el espacio"), x("Alan Shepard flew Freedom 7, NASA's first human spaceflight. It was a short up and down flight, called suborbital, so he did not go around the Earth.", "Alan Shepard voló en la Freedom 7, el primer vuelo espacial tripulado de la NASA. Fue un vuelo corto de subida y bajada, llamado suborbital, así que no dio la vuelta a la Tierra."), ()),
         (x("February 20, 1962: all the way around", "20 de febrero de 1962: la vuelta completa"), x("John Glenn became the first American to orbit the Earth. He circled it three times.", "John Glenn fue el primer estadounidense en orbitar la Tierra. Le dio tres vueltas."), ()),
         (x("Gemini: a bridge to the Moon", "Gemini: un puente hacia la Luna"), x("Project Gemini was the bridge between Mercury and Apollo. It tested equipment and ways of working in Earth orbit, and trained astronauts and ground crews for Apollo.", "El Proyecto Gemini fue el puente entre Mercury y Apollo. Probó equipos y formas de trabajar en órbita terrestre, y entrenó a astronautas y equipos en tierra para Apollo."), ()),
         (x("June 1965: the first American spacewalk", "Junio de 1965: la primera caminata espacial estadounidense"), x("Gemini IV flew from June 3 to 7, 1965, for 4 days and 62 orbits. It carried the first American spacewalk.", "Gemini IV voló del 3 al 7 de junio de 1965, durante 4 días y 62 órbitas. Llevó la primera caminata espacial estadounidense."), ()),
         (x("March 16, 1966: the first docking", "16 de marzo de 1966: el primer acoplamiento"), x("Gemini VIII, with Neil Armstrong and David Scott, joined with an Agena target vehicle. NASA calls it the first docking ever to take place in space. Moon trips would need it.", "Gemini VIII, con Neil Armstrong y David Scott, se unió a un vehículo objetivo Agena. La NASA lo llama el primer acoplamiento que se haya hecho en el espacio. Los viajes a la Luna lo necesitarían."), ()),
     ),
     "quiz": (
         (x("What did Alan Shepard's 1961 flight do?", "¿Qué hizo el vuelo de Alan Shepard en 1961?"), (x("Went up and came down without orbiting", "Subió y bajó sin orbitar"), x("Circled the Earth three times and landed", "Dio tres vueltas a la Tierra y aterrizó"), x("Landed on the Moon", "Aterrizó en la Luna")), 0, x("It was a suborbital flight, NASA's first human spaceflight.", "Fue un vuelo suborbital, el primer vuelo espacial tripulado de la NASA.")),
         (x("What was Project Gemini for?", "¿Para qué sirvió el Proyecto Gemini?"), (x("Testing what Apollo would need, in Earth orbit", "Probar lo que Apollo necesitaría, en órbita terrestre"), x("Landing on the Moon", "Aterrizar en la Luna"), x("Building the first large space station in orbit", "Construir la primera estación espacial grande en órbita")), 0, x("Gemini was the bridge between Mercury and Apollo.", "Gemini fue el puente entre Mercury y Apollo.")),
         (x("What happened on Gemini VIII in March 1966?", "¿Qué pasó en Gemini VIII en marzo de 1966?"), (x("The first docking in space", "El primer acoplamiento en el espacio"), x("The first spacewalk outside a capsule", "La primera caminata espacial fuera de una cápsula"), x("The first Moon landing", "El primer alunizaje")), 0, x("Gemini VIII docked with an Agena target vehicle.", "Gemini VIII se acopló a un vehículo objetivo Agena.")),
     ),
     "sources": (MERC, GEM, GEM8), "also": ()},
    {"slug": "apollo-8", "title": x("Apollo 8: around the Moon", "Apollo 8: alrededor de la Luna"),
     "intro": x("In December 1968 three astronauts left Earth orbit for the first time and flew around the Moon.", "En diciembre de 1968 tres astronautas salieron de la órbita terrestre por primera vez y volaron alrededor de la Luna."),
     "steps": (
         (x("December 21, 1968: launch", "21 de diciembre de 1968: el lanzamiento"), x("Apollo 8 launched with Frank Borman, James Lovell Jr. and William Anders.", "Apollo 8 despegó con Frank Borman, James Lovell Jr. y William Anders."), ()),
         (x("A first for people", "Una primera vez para la humanidad"), x("It was NASA's first crewed mission to orbit the Moon, so its crew were the first people to do it.", "Fue la primera misión tripulada de la NASA en orbitar la Luna, así que su tripulación fue la primera en hacerlo."), ()),
         (x("Orbiting the Moon", "En órbita alrededor de la Luna"), x("The crew circled the Moon but did not land.", "La tripulación dio vueltas a la Luna pero no aterrizó."), ()),
         (x("December 24, 1968: Earthrise", "24 de diciembre de 1968: la salida de la Tierra"), x("In lunar orbit, Anders took the photo called Earthrise. The crew were the first to see the Earth rise above the Moon's surface.", "En órbita lunar, Anders tomó la foto llamada Earthrise. La tripulación fue la primera en ver salir la Tierra sobre la superficie de la Luna."), ()),
         (x("December 27, 1968: home", "27 de diciembre de 1968: de regreso"), x("Apollo 8 splashed down on December 27, six days after it left.", "Apollo 8 amerizó el 27 de diciembre, seis días después de partir."), ()),
     ),
     "quiz": (
         (x("What was new about Apollo 8?", "¿Qué tuvo de nuevo Apollo 8?"), (x("It carried people around the Moon for the first time", "Llevó a personas alrededor de la Luna por primera vez"), x("It landed on the Moon for the first time", "Aterrizó en la Luna por primera vez"), x("It was the first flight to dock in space with a lander", "Fue el primer vuelo en acoplarse en el espacio con un módulo de aterrizaje")), 0, x("Apollo 8 was the first crewed mission to orbit the Moon.", "Apollo 8 fue la primera misión tripulada en orbitar la Luna.")),
         (x("Did Apollo 8 land on the Moon?", "¿Aterrizó Apollo 8 en la Luna?"), (x("No, it orbited the Moon and came home", "No, orbitó la Luna y volvió a casa"), x("Yes, it landed in the Sea of Tranquility", "Sí, aterrizó en el Mar de la Tranquilidad"), x("Yes, on Christmas Day", "Sí, el día de Navidad")), 0, x("The crew orbited the Moon. The first landing came later, with Apollo 11.", "La tripulación orbitó la Luna. El primer alunizaje llegó después, con Apollo 11.")),
         (x("Who took the Earthrise photo?", "¿Quién tomó la foto Earthrise?"), (x("William Anders", "William Anders"), x("Neil Armstrong", "Neil Armstrong"), x("John Glenn", "John Glenn")), 0, x("Anders took it from lunar orbit on December 24, 1968.", "Anders la tomó desde la órbita lunar el 24 de diciembre de 1968.")),
     ),
     "sources": (A8,), "also": ()},
    {"slug": "apollo-11", "title": x("Apollo 11: the first landing", "Apollo 11: el primer alunizaje"),
     "intro": x("Five steps, from the pad in Florida to the ocean: the first time people walked on the Moon.", "Cinco pasos, desde la plataforma en Florida hasta el océano: la primera vez que personas caminaron en la Luna."),
     "steps": (
         (x("Launch: July 16, 1969", "Lanzamiento: 16 de julio de 1969"), x("Apollo 11 left Pad 39A at 9:32 a.m. Eastern time with Neil Armstrong, Michael Collins and Edwin Buzz Aldrin.", "Apollo 11 salió de la plataforma 39A a las 9:32 a.m., hora del Este, con Neil Armstrong, Michael Collins y Edwin Buzz Aldrin."), ()),
         (x("The trip", "El viaje"), x("Three people flew to the Moon. The lunar module, named Eagle, was the part of the spacecraft that made the landing.", "Tres personas volaron a la Luna. El módulo lunar, llamado Eagle, fue la parte de la nave que hizo el alunizaje."), ()),
         (x("The landing: July 20, 1969", "El alunizaje: 20 de julio de 1969"), x("Eagle landed at the Sea of Tranquility. The crew radioed: Houston, Tranquility Base here, the Eagle has landed.", "Eagle aterrizó en el Mar de la Tranquilidad. La tripulación informó por radio: Houston, aquí Base Tranquilidad, el Eagle ha aterrizado."), ()),
         (x("The walk", "La caminata"), x("About 109 hours 42 minutes after launch Armstrong stepped out onto the Moon, and Aldrin followed about 20 minutes later.", "Unas 109 horas y 42 minutos después del lanzamiento Armstrong salió a la Luna, y Aldrin lo siguió unos 20 minutos después."), ()),
         (x("On the Moon for about 22 hours", "Unas 22 horas en la Luna"), x("Armstrong and Aldrin stayed on the Moon for 21 hours 36 minutes in all, which NASA's summary rounds to about 22 hours.", "Armstrong y Aldrin estuvieron en la Luna 21 horas y 36 minutos en total, que el resumen de la NASA redondea a unas 22 horas."), ()),
         (x("Home: July 24, 1969", "A casa: 24 de julio de 1969"), x("Apollo 11 splashed down in the Pacific at 12:50 p.m. Eastern time, about 13 miles from the ship USS Hornet. The whole flight lasted 195 hours 18 minutes.", "Apollo 11 amerizó en el Pacífico a las 12:50 p.m., hora del Este, a unas 13 millas del barco USS Hornet. El vuelo completo duró 195 horas y 18 minutos."), ()),
     ),
     "quiz": (
         (x("What was the lunar module of Apollo 11 called?", "¿Cómo se llamaba el módulo lunar del Apollo 11?"), (x("Eagle", "Eagle"), x("Columbia", "Columbia"), x("Freedom 7", "Freedom 7")), 0, x("The lunar module was named Eagle.", "El módulo lunar se llamó Eagle.")),
         (x("Who stepped out onto the Moon first?", "¿Quién salió primero a la Luna?"), (x("Neil Armstrong", "Neil Armstrong"), x("Buzz Aldrin", "Buzz Aldrin"), x("Frank Borman", "Frank Borman")), 0, x("Armstrong stepped out first, and Aldrin followed about 20 minutes later.", "Armstrong salió primero, y Aldrin lo siguió unos 20 minutos después.")),
         (x("Where did Apollo 11 land?", "¿Dónde aterrizó el Apollo 11?"), (x("The Sea of Tranquility", "El Mar de la Tranquilidad"), x("The Taurus Littrow Valley", "El Valle Taurus Littrow"), x("The lunar south pole", "El polo sur lunar")), 0, x("Apollo 11 landed at the Sea of Tranquility.", "Apollo 11 aterrizó en el Mar de la Tranquilidad.")),
     ),
     "sources": (A11, A11O), "also": ()},
    {"slug": "apollo-13-17", "title": x("Apollo 13 and Apollo 17", "Apollo 13 y Apollo 17"),
     "intro": x("One mission that came home against the odds, and the last time anyone landed on the Moon.", "Una misión que volvió a casa contra todo pronóstico, y la última vez que alguien aterrizó en la Luna."),
     "steps": (
         (x("April 11, 1970: Apollo 13 launches", "11 de abril de 1970: despega Apollo 13"), x("Apollo 13 left Kennedy Space Center with James Lovell Jr., John Swigert and Fred Haise. They aimed for the Fra Mauro region of the Moon.", "Apollo 13 salió del Centro Espacial Kennedy con James Lovell Jr., John Swigert y Fred Haise. Su meta era la región de Fra Mauro en la Luna."), ()),
         (x("Houston, we have had a problem", "Houston, hemos tenido un problema"), x("The mission did not go as planned. The spacecraft was badly damaged about 200,000 miles from Earth, and the crew called Houston with the now famous words.", "La misión no salió como se planeó. La nave quedó muy dañada a unas 200,000 millas de la Tierra, y la tripulación llamó a Houston con las ahora famosas palabras."), ()),
         (x("April 17, 1970: home safe", "17 de abril de 1970: a salvo en casa"), x("There was no Moon landing, but the crew returned safely to Earth. NASA calls Apollo 13 a successful failure.", "No hubo alunizaje, pero la tripulación regresó sana y salva a la Tierra. La NASA llama a Apollo 13 un fracaso exitoso."), ()),
         (x("December 7, 1972: Apollo 17", "7 de diciembre de 1972: Apollo 17"), x("Apollo 17 launched from Pad 39A with Eugene Cernan, Harrison Schmitt and Ronald Evans.", "Apollo 17 despegó de la plataforma 39A con Eugene Cernan, Harrison Schmitt y Ronald Evans."), ()),
         (x("December 11, 1972: the last landing", "11 de diciembre de 1972: el último alunizaje"), x("Apollo 17 landed in the Taurus Littrow Valley and stayed 75 hours. It was the last lunar landing mission of the Apollo program.", "Apollo 17 aterrizó en el Valle Taurus Littrow y se quedó 75 horas. Fue la última misión de alunizaje del programa Apollo."), ()),
         (x("Three moonwalks", "Tres caminatas lunares"), x("The crew made three moonwalks that added up to 22 hours 4 minutes, then splashed down in the Pacific on December 19, 1972.", "La tripulación hizo tres caminatas lunares que sumaron 22 horas y 4 minutos, y amerizó en el Pacífico el 19 de diciembre de 1972."), ()),
     ),
     "quiz": (
         (x("Did Apollo 13 land on the Moon?", "¿Aterrizó Apollo 13 en la Luna?"), (x("No, but the crew came home safely", "No, pero la tripulación volvió sana y salva"), x("Yes, it landed in April 1970", "Sí, aterrizó en abril de 1970"), x("No, and the crew did not return home", "No, y la tripulación no volvió a casa")), 0, x("The mission did not go as planned, and the crew returned safely.", "La misión no salió como se planeó, y la tripulación regresó sana y salva.")),
         (x("What was special about Apollo 17?", "¿Qué tuvo de especial Apollo 17?"), (x("It was the last lunar landing mission of Apollo", "Fue la última misión de alunizaje de Apollo"), x("It was the first crewed flight to go around the Moon", "Fue el primer vuelo con tripulación en dar la vuelta a la Luna"), x("It was the first docking in space", "Fue el primer acoplamiento en el espacio")), 0, x("Apollo 17 was the last lunar landing mission.", "Apollo 17 fue la última misión de alunizaje.")),
         (x("How long did Apollo 17 stay on the Moon?", "¿Cuánto tiempo estuvo Apollo 17 en la Luna?"), (x("75 hours", "75 horas"), x("75 minutes", "75 minutos"), x("75 days", "75 días")), 0, x("The lunar surface stay was 75 hours.", "La estadía en la superficie lunar fue de 75 horas.")),
     ),
     "sources": (A13, A17, A17D), "also": ()},
    {"slug": "artemis", "title": x("Artemis: back to the Moon", "Artemis: de vuelta a la Luna"),
     "intro": x("NASA's Artemis program sends Orion on the Space Launch System, SLS, back around the Moon, with people on board.", "El programa Artemis de la NASA envía a Orion en el cohete Space Launch System, SLS, de vuelta alrededor de la Luna, con personas a bordo."),
     "steps": (
         (x("Artemis I: a flight test with no one on board", "Artemis I: una prueba de vuelo sin tripulación"), x("Artemis I launched on November 16, 2022, from Pad 39B. The SLS rocket sent the Orion spacecraft around the Moon with no crew.", "Artemis I despegó el 16 de noviembre de 2022 desde la plataforma 39B. El cohete SLS envió la nave Orion alrededor de la Luna sin tripulación."), ()),
         (x("How far it went", "Hasta dónde llegó"), x("Orion traveled 268,563 miles from Earth and 43,471 miles beyond the far side of the Moon, then splashed down off San Diego on December 11, 2022.", "Orion viajó a 268,563 millas de la Tierra y a 43,471 millas más allá del lado lejano de la Luna, y amerizó frente a San Diego el 11 de diciembre de 2022."), ()),
         (x("Artemis II: people fly again", "Artemis II: las personas vuelven a volar"), x("Artemis II was the first crewed Artemis flight and a flyby of the Moon. Reid Wiseman, Victor Glover, Christina Koch and Jeremy Hansen of the Canadian Space Agency flew on Orion.", "Artemis II fue el primer vuelo tripulado de Artemis y un sobrevuelo de la Luna. Reid Wiseman, Victor Glover, Christina Koch y Jeremy Hansen, de la Agencia Espacial Canadiense, volaron en Orion."), ()),
         (x("April 2026", "Abril de 2026"), x("Artemis II launched on April 1, 2026, and splashed down on April 10, after 9 days, 1 hour and 32 minutes.", "Artemis II despegó el 1 de abril de 2026 y amerizó el 10 de abril, tras 9 días, 1 hora y 32 minutos."), ()),
         (x("What comes next", "Lo que sigue"), x("Artemis III aims to send the first humans to the region near the lunar south pole. NASA chose SpaceX for the lander, which must first show an uncrewed landing. NASA was still revising the plan and its date when we checked, so we give none.", "Artemis III busca llevar a los primeros humanos a la región cercana al polo sur lunar. La NASA eligió a SpaceX para el módulo de aterrizaje, que antes debe mostrar un alunizaje sin tripulación. La NASA aún revisaba el plan y su fecha cuando lo consultamos, así que no damos ninguna."), ()),
     ),
     "quiz": (
         (x("Who was on board Artemis I?", "¿Quién iba a bordo de Artemis I?"), (x("No one: it was an uncrewed test", "Nadie: fue una prueba sin tripulación"), x("Four astronauts, two men and two women", "Cuatro astronautas, dos hombres y dos mujeres"), x("Two astronauts on a short test flight", "Dos astronautas en un vuelo de prueba corto")), 0, x("Artemis I was an uncrewed lunar flight test.", "Artemis I fue una prueba de vuelo lunar sin tripulación.")),
         (x("What was Artemis II?", "¿Qué fue Artemis II?"), (x("A crewed flyby of the Moon", "Un sobrevuelo tripulado de la Luna"), x("A Moon landing", "Un alunizaje"), x("An uncrewed test of the rocket", "Una prueba del cohete sin tripulación")), 0, x("Artemis II was NASA's first crewed Artemis flight, a flyby.", "Artemis II fue el primer vuelo tripulado de Artemis de la NASA, un sobrevuelo.")),
         (x("Which rocket launches Orion for Artemis?", "¿Qué cohete lanza a Orion en Artemis?"), (x("The Space Launch System", "El Space Launch System"), x("The Falcon 9 from SpaceX", "El Falcon 9 de SpaceX"), x("The Saturn V from Apollo", "El Saturn V del Apollo")), 0, x("The Space Launch System, SLS, launches Orion.", "El Space Launch System, SLS, lanza a Orion.")),
     ),
     "sources": (AR1, AR2, AR3), "also": ()},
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


UI_ES = {"Apollo and the Moon": "Apollo y la Luna", "How a launch works": "Cómo funciona un lanzamiento"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    st["Every lesson in this topic finished"] = "Todas las lecciones de este tema terminadas"
    return {"_note": "Apollo and the Moon lessons (academy_apollo.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/72-apollo.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
