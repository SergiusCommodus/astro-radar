"""Astro Academy, topic 10: Orbits and gravity in depth (/academy/<slug>/, Spanish from es_site.py). Four lessons of 5 short steps, a three question quiz and a badge
kept only in this browser. Every fact is NASA's, from the page named under Sources and read on the day in docs/research_orbits.json (gaps in docs/ACADEMY.md): no ESA page
could be read, and no speed or altitude for the station beyond what NASA's page states. Our own words; no hyphens in copy. x(english, spanish) keeps each string beside
its Spanish; the Spanish file is made from ES (`python3 academy_orbits.py --es`)."""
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
A = src("NASA Space Place: what is an orbit", "NASA Space Place: qué es una órbita", "https://spaceplace.nasa.gov/orbits/en/")
B = src("NASA: space station facts and figures", "NASA: datos y cifras de la estación espacial", "https://www.nasa.gov/international-space-station/space-station-facts-and-figures/")
C = src("NASA: orbits and Kepler's laws", "NASA: órbitas y leyes de Kepler", "https://science.nasa.gov/solar-system/orbits-and-keplers-laws/")
D = src("NASA: basics of space flight, orbital maneuvers", "NASA: fundamentos del vuelo espacial, maniobras orbitales", "https://science.nasa.gov/learn/basics-of-space-flight/chapter4-1/")
E = src("NASA: what is a Lagrange point", "NASA: qué es un punto de Lagrange", "https://science.nasa.gov/resource/what-is-a-lagrange-point/")
F = src("NASA: the Webb telescope's orbit", "NASA: la órbita del telescopio Webb", "https://science.nasa.gov/mission/webb/orbit/")
G = src("NASA: SOHO", "NASA: SOHO", "https://science.nasa.gov/mission/soho/")

DIAGRAMS = {
    "orbit-falling": ('<circle cx="190" cy="210" r="46" ' + S + '/><g data-from="1"><path d="M190 164 V120" ' + S + '/></g>'
                      '<g data-from="2"><ellipse cx="190" cy="210" rx="110" ry="84" ' + S + '/><circle cx="300" cy="210" r="7" ' + S + '/></g><g data-from="3"><path d="M80 210 C80 150 130 126 190 126" class="arc" ' + S + '/></g>'),
    "orbit-kepler": ('<g data-from="1"><ellipse cx="190" cy="210" rx="120" ry="70" ' + S + '/></g><g data-from="2"><path d="M150 210 L286 178 L300 210Z" ' + S + '/></g>'
                     '<g data-from="3"><circle cx="150" cy="210" r="8" ' + S + '/></g><g data-from="4"><path d="M70 300 H310" ' + S + '/><circle cx="110" cy="300" r="4" ' + S + '/><circle cx="190" cy="300" r="4" ' + S + '/><circle cx="290" cy="300" r="4" ' + S + '/></g>'),
    "orbit-burns": ('<g data-from="1"><ellipse cx="190" cy="210" rx="60" ry="60" ' + S + '/></g><g data-from="2"><ellipse cx="220" cy="210" rx="130" ry="70" ' + S + '/></g>'
                    '<g data-from="3"><path d="M120 270 L150 250" ' + S + '/></g><g data-from="4"><path d="M130 210 A60 60 0 0 1 340 210" class="arc" ' + S + '/></g>'),
    "orbit-lagrange": ('<circle cx="120" cy="210" r="30" ' + S + '/><circle cx="290" cy="210" r="10" ' + S + '/><g data-from="1"><path d="M100 210 H340" ' + S + '/></g>'
                       '<g data-from="2"><circle cx="230" cy="210" r="5" ' + S + '/><circle cx="340" cy="210" r="5" ' + S + '/><circle cx="70" cy="210" r="5" ' + S + '/></g>'
                       '<g data-from="3"><path d="M120 210 L205 136 L290 210 L205 284Z" ' + S + '/></g>'),
}
LABELS = ()

LESSONS = (
    {"slug": "orbit-falling", "title": x("What keeps a satellite up", "Qué mantiene en alto a un satélite"),
     "intro": x("A satellite does not escape gravity. It keeps falling around the Earth without ever landing.", "Un satélite no escapa de la gravedad. Sigue cayendo alrededor de la Tierra sin aterrizar nunca."),
     "steps": (
         (x("Gravity never switches off", "La gravedad nunca se apaga"), x("NASA says that without gravity a satellite would fly off in a straight line. Gravity keeps pulling it toward Earth while its own momentum pulls the other way, a constant tug of war.", "La NASA dice que sin gravedad un satélite saldría disparado en línea recta. La gravedad lo sigue jalando hacia la Tierra mientras su propio impulso tira hacia el otro lado, un tira y afloja constante."), ()),
         (x("Falling and missing", "Caer y fallar"), x("When the two are balanced, the satellite is always falling toward the planet. It moves sideways fast enough that it never hits the ground.", "Cuando las dos fuerzas se equilibran, el satélite siempre está cayendo hacia el planeta. Se mueve de lado con tanta rapidez que nunca toca el suelo."), ()),
         (x("Too slow, too fast", "Muy lento, muy rápido"), x("Too much forward momentum and the object speeds past. Too little and gravity pulls it down, so it crashes.", "Con demasiado impulso hacia adelante, el objeto pasa de largo. Con muy poco, la gravedad lo baja y se estrella."), ()),
         (x("Low orbit is quick", "La órbita baja es rápida"), x("Low Earth orbit is the first 100 to 200 miles of space, and one lap there takes about 90 minutes.", "La órbita terrestre baja son los primeros 100 a 200 millas del espacio, y una vuelta allí toma unos 90 minutos."), ()),
         (x("The space station as an example", "La estación espacial como ejemplo"), x("The station crew travels at five miles per second. NASA says an orbit takes about 90 minutes, so the crew sees 16 orbits, with 16 sunrises and sunsets, in 24 hours.", "La tripulación de la estación viaja a cinco millas por segundo. La NASA dice que una órbita dura unos 90 minutos, así que la tripulación ve 16 órbitas, con 16 amaneceres y atardeceres, en 24 horas."), ()),
     ),
     "quiz": (
         (x("What does a satellite do all the time?", "¿Qué hace siempre un satélite?"), (x("Falls while moving sideways", "Cae mientras se mueve de lado"), x("Escapes gravity and drifts away", "Escapa de la gravedad y se aleja"), x("Floats in a spot with no gravity", "Flota en un lugar sin gravedad")), 0, x("It is always falling but moves sideways fast enough to miss the planet.", "Siempre está cayendo, pero se mueve de lado con tanta rapidez que falla al planeta.")),
         (x("What happens if its sideways momentum is too small?", "¿Qué pasa si su impulso lateral es muy pequeño?"), (x("Gravity wins and it falls", "La gravedad gana y cae"), x("It speeds up and leaves Earth", "Acelera y se aleja de la Tierra"), x("It stays up just the same", "Se queda arriba de todos modos")), 0, x("Too little momentum lets gravity win.", "Con muy poco impulso, gana la gravedad.")),
         (x("About how long is one orbit of the space station?", "¿Cuánto dura aproximadamente una órbita de la estación espacial?"), (x("About 90 minutes", "Unos 90 minutos"), x("About 24 hours", "Unas 24 horas"), x("About 5 minutes", "Unos 5 minutos")), 0, x("NASA gives about 90 minutes, or 16 orbits a day.", "La NASA da unos 90 minutos, o 16 órbitas al día.")),
     ),
     "sources": (A, B), "also": ()},
    {"slug": "orbit-kepler", "title": x("Kepler's laws in plain words", "Las leyes de Kepler en palabras sencillas"),
     "intro": x("Three rules from Kepler describe how the planets move around the Sun.", "Tres reglas de Kepler describen cómo se mueven los planetas alrededor del Sol."),
     "steps": (
         (x("Orbits are ellipses", "Las órbitas son elipses"), x("NASA's first law says each planet's orbit about the Sun is an ellipse. The Sun's center sits at one focus of that ellipse.", "La primera ley, según la NASA, dice que la órbita de cada planeta alrededor del Sol es una elipse. El centro del Sol está en uno de los focos de esa elipse."), ()),
         (x("Equal areas in equal times", "Áreas iguales en tiempos iguales"), x("An imaginary line from the planet to the Sun sweeps out equal areas in equal intervals of time.", "Una línea imaginaria del planeta al Sol barre áreas iguales en intervalos de tiempo iguales."), ()),
         (x("Fast near, slow far", "Rápido cerca, lento lejos"), x("So a planet moves fastest at perihelion, its closest point to the Sun, and slowest at aphelion, its farthest.", "Por eso un planeta se mueve más rápido en el perihelio, su punto más cercano al Sol, y más lento en el afelio, el más lejano."), ()),
         (x("Longer orbit, longer year", "Órbita más larga, año más largo"), x("The third law ties the time of an orbit to its size: the period squared is proportional to the semi major axis cubed. NASA's page lists Mercury at 88 days, Earth at 365 days and Saturn at 10,759 days.", "La tercera ley liga el tiempo de una órbita con su tamaño: el período al cuadrado es proporcional al semieje mayor al cubo. La página de la NASA lista a Mercurio con 88 días, a la Tierra con 365 días y a Saturno con 10.759 días."), ()),
         (x("Gravity explains it", "La gravedad lo explica"), x("Kepler did not know about gravity. NASA says gravity is the force that holds the planets in their orbits, and Newton's version of the third law lets us weigh moons, stars and exoplanets.", "Kepler no sabía de la gravedad. La NASA dice que la gravedad es la fuerza que mantiene a los planetas en sus órbitas, y la versión de Newton de la tercera ley permite pesar lunas, estrellas y exoplanetas."), ()),
     ),
     "quiz": (
         (x("What shape is a planet's orbit?", "¿Qué forma tiene la órbita de un planeta?"), (x("An ellipse", "Una elipse"), x("A perfect circle", "Un círculo perfecto"), x("A straight line", "Una línea recta")), 0, x("The first law says the orbit is an ellipse with the Sun at one focus.", "La primera ley dice que la órbita es una elipse con el Sol en un foco.")),
         (x("Where does a planet move fastest?", "¿Dónde se mueve más rápido un planeta?"), (x("At perihelion, closest to the Sun", "En el perihelio, lo más cerca del Sol"), x("At aphelion, farthest from the Sun", "En el afelio, lo más lejos del Sol"), x("The same speed everywhere", "A la misma velocidad en todas partes")), 0, x("It is fastest at its closest point to the Sun.", "Es más rápido en su punto más cercano al Sol.")),
         (x("How long does Earth take to orbit the Sun, per NASA's page?", "¿Cuánto tarda la Tierra en orbitar el Sol, según la página de la NASA?"), (x("365 days", "365 días"), x("88 days", "88 días"), x("10,759 days", "10.759 días")), 0, x("The page lists Mercury at 88, Earth at 365 and Saturn at 10,759 days.", "La página lista a Mercurio con 88, a la Tierra con 365 y a Saturno con 10.759 días.")),
     ),
     "sources": (C,), "also": ()},
    {"slug": "orbit-burns", "title": x("Changing orbits and transfers", "Cambiar de órbita y transferencias"),
     "intro": x("A short push at the right spot reshapes the whole orbit.", "Un empujón corto en el lugar justo cambia toda la órbita."),
     "steps": (
         (x("Tangential burns", "Encendidos tangenciales"), x("NASA says thrust is applied tangent to the existing orbit, and then the spacecraft coasts.", "La NASA dice que el empuje se aplica tangente a la órbita existente, y luego la nave avanza por inercia."), ()),
         (x("Burn at the near point, raise the far point", "Encender en el punto cercano sube el punto lejano"), x("A spacecraft's apoapsis altitude is raised by increasing its energy at periapsis. So a burn on one side changes the opposite side of the orbit.", "La altitud del apoapsis de una nave sube al aumentar su energía en el periapsis. Así, un encendido en un lado cambia el lado opuesto de la órbita."), ()),
         (x("Burn at the far point, lower the near point", "Encender en el punto lejano baja el cercano"), x("Decreasing energy at apoapsis lowers the periapsis in the same way, the other way around.", "Reducir la energía en el apoapsis baja el periapsis de la misma manera, a la inversa."), ()),
         (x("The transfer idea", "La idea de la transferencia"), x("A Hohmann transfer orbit touches the starting planet's distance from the Sun at one end and the target planet's at the other. For Mars the near end is at Earth's distance and the far end at Mars's.", "Una órbita de transferencia de Hohmann toca la distancia al Sol del planeta de partida en un extremo y la del planeta destino en el otro. Para Marte, el extremo cercano está a la distancia de la Tierra y el lejano a la de Marte."), ()),
         (x("Windows and helpers", "Ventanas y ayudas"), x("NASA says Mars launch windows come about every 25 months and Venus about every 19. A gravity assist can add speed relative to the Sun: a pass in front of Io saved Galileo 90 kilograms of propellant.", "La NASA dice que las ventanas de lanzamiento a Marte llegan cada 25 meses y las de Venus cada 19, más o menos. Una asistencia gravitatoria puede sumar velocidad respecto al Sol: un paso frente a Ío le ahorró a Galileo 90 kilogramos de propelente."), ()),
     ),
     "quiz": (
         (x("Which burn raises the far point of an orbit?", "¿Qué encendido sube el punto lejano de una órbita?"), (x("A burn at the near point", "Uno en el punto cercano"), x("A burn at the far point", "Uno en el punto lejano"), x("A burn at a random point", "Un encendido en un punto al azar")), 0, x("Raising energy at periapsis raises apoapsis.", "Subir la energía en el periapsis sube el apoapsis.")),
         (x("How often do Mars launch windows come, per NASA?", "¿Cada cuánto llegan las ventanas de lanzamiento a Marte, según la NASA?"), (x("About every 25 months", "Cada 25 meses, más o menos"), x("About every 19 months", "Cada 19 meses, más o menos"), x("Every month", "Cada mes")), 0, x("The page gives roughly 25 months for Mars and 19 for Venus.", "La página da unos 25 meses para Marte y 19 para Venus.")),
         (x("Which direction is thrust applied in these burns?", "¿En qué dirección se aplica el empuje en estos encendidos?"), (x("Tangent to the orbit", "Tangente a la órbita"), x("Straight toward the planet", "Directo hacia el planeta"), x("Away from the Sun only", "Solo alejándose del Sol")), 0, x("The page describes tangential thrust, then coasting.", "La página describe empuje tangencial y luego avance por inercia.")),
     ),
     "sources": (D,), "also": ()},
    {"slug": "orbit-lagrange", "title": x("Lagrange points", "Puntos de Lagrange"),
     "intro": x("Five spots where the pull of two big bodies lets a small one stay put.", "Cinco lugares donde la atracción de dos cuerpos grandes deja quieto a uno pequeño."),
     "steps": (
         (x("What they are", "Qué son"), x("A Lagrange point is a place where a small object stays roughly fixed relative to two larger bodies, such as the Sun and Earth. Spacecraft use them to save fuel holding position.", "Un punto de Lagrange es un lugar donde un objeto pequeño se queda más o menos fijo respecto a dos cuerpos mayores, como el Sol y la Tierra. Las naves los usan para gastar menos combustible en mantener su posición."), ()),
         (x("Five of them", "Son cinco"), x("L1, L2 and L3 lie along the line joining the two big masses. L4 and L5 are the third corners of two equilateral triangles, with L4 ahead of Earth and L5 behind.", "L1, L2 y L3 están sobre la línea que une las dos masas grandes. L4 y L5 son el tercer vértice de dos triángulos equiláteros, con L4 delante de la Tierra y L5 detrás."), ()),
         (x("Stable or not", "Estables o no"), x("L1, L2 and L3 are unstable and drift on a timescale of about 23 days, so spacecraft there need regular course corrections. L4 and L5 are stable for the Earth Sun and Earth Moon pairs.", "L1, L2 y L3 son inestables y se desvían en una escala de unos 23 días, así que las naves allí necesitan correcciones de rumbo regulares. L4 y L5 son estables para los pares Tierra Sol y Tierra Luna."), ()),
         (x("Who sits at L1", "Quién está en L1"), x("SOHO orbits the Sun Earth L1, about 1.5 million kilometers (932,000 miles) from Earth, and has been there since February 14, 1996. Its loop around L1 takes about six months.", "SOHO orbita el L1 Sol Tierra, a unos 1,5 millones de kilómetros (932.000 millas) de la Tierra, y está allí desde el 14 de febrero de 1996. Su vuelta alrededor de L1 dura unos seis meses."), ()),
         (x("Webb at L2", "Webb en L2"), x("Webb is about 1.5 million kilometers (1 million miles) from Earth at Sun Earth L2. It orbits around L2 in about 6 months, keeping the Sun, Earth and Moon behind its sunshield. It took about 30 days to get there.", "Webb está a unos 1,5 millones de kilómetros (1 millón de millas) de la Tierra, en el L2 Sol Tierra. Orbita alrededor de L2 en unos 6 meses y mantiene el Sol, la Tierra y la Luna detrás de su parasol. Tardó unos 30 días en llegar."), ()),
     ),
     "quiz": (
         (x("How many Lagrange points does a two body system have?", "¿Cuántos puntos de Lagrange tiene un sistema de dos cuerpos?"), (x("Five", "Cinco"), x("Three", "Tres"), x("Ten", "Diez")), 0, x("NASA lists L1 to L5.", "La NASA lista de L1 a L5.")),
         (x("Which mission sits near Sun Earth L2?", "¿Qué misión está cerca del L2 Sol Tierra?"), (x("The James Webb Space Telescope", "El telescopio espacial James Webb"), x("The SOHO solar observatory", "El observatorio solar SOHO"), x("The International Space Station", "La Estación Espacial Internacional")), 0, x("Webb is at L2, about 1.5 million kilometers from Earth.", "Webb está en L2, a unos 1,5 millones de kilómetros de la Tierra.")),
         (x("Why do spacecraft at L1 or L2 need course corrections?", "¿Por qué las naves en L1 o L2 necesitan correcciones de rumbo?"), (x("Those points are unstable", "Esos puntos son inestables"), x("Those points are stable", "Esos puntos son estables"), x("They have no gravity there", "Allí no hay gravedad")), 0, x("L1, L2 and L3 are unstable and drift in about 23 days.", "L1, L2 y L3 son inestables y se desvían en unos 23 días.")),
     ),
     "sources": (E, F, G), "also": ()},
)

ES["Why a satellite stays up, how the planets move, how a burn changes an orbit and the five Lagrange points, in NASA's own words."] = "Por qué un satélite se mantiene arriba, cómo se mueven los planetas, cómo un encendido cambia una órbita y los cinco puntos de Lagrange, con las palabras de la NASA."
UI_ES = {"Orbits and gravity in depth": "Órbitas y gravedad a fondo"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Orbits and gravity lessons (academy_orbits.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-orbits.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
