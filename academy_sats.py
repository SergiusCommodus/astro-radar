"""Astro Academy, topic 13: Satellites and GPS (/academy/<slug>/, Spanish from es_site.py). Four lessons of 5 short steps, a three question quiz and a badge
kept only in this browser. Every fact is NASA's, NOAA's, gps.gov's, from the page named under Sources and read on the day in docs/research_sats.json (gaps in docs/ACADEMY.md): no ESA or JAXA page was read. Our own words; no hyphens in copy. x(english, spanish) keeps each string beside
its Spanish; the Spanish file is made from ES (`python3 academy_sats.py --es`)."""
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
SATA = src("NASA Space Place: what is a satellite", "NASA Space Place: qué es un satélite", "https://spaceplace.nasa.gov/satellite/en/")
ORB = src("NASA Earth Observatory: catalog of satellite orbits", "NASA Earth Observatory: catálogo de órbitas de satélites", "https://science.nasa.gov/earth/earth-observatory/catalog-of-earth-satellite-orbits")
GPSN = src("NASA: GPS", "NASA: GPS", "https://www.nasa.gov/directorates/somd/space-communications-navigation-program/gps/")
GPSK = src("NASA Space Place: how GPS works", "NASA Space Place: cómo funciona el GPS", "https://spaceplace.nasa.gov/gps/en/")
GPSG = src("GPS.gov: what is GPS", "GPS.gov: qué es el GPS", "https://www.gps.gov/what-gps")
GOES = src("NOAA: geostationary satellites", "NOAA: satélites geoestacionarios", "https://www.nesdis.noaa.gov/our-satellites/currently-flying/geostationary-satellites")
JPSS = src("NOAA: the Joint Polar Satellite System", "NOAA: el Sistema Conjunto de Satélites Polares", "https://www.nesdis.noaa.gov/our-satellites/currently-flying/joint-polar-satellite-system")
EARTH = src("NASA: Earth science", "NASA: ciencias de la Tierra", "https://science.nasa.gov/earth/")
DEBRIS = src("NASA: orbital debris frequently asked questions", "NASA: preguntas frecuentes sobre desechos orbitales", "https://orbitaldebris.jsc.nasa.gov/faq/")

DIAGRAMS = {
    "sats-jobs": ('<circle cx="190" cy="210" r="46" ' + S + '/><g data-from="1"><path d="M100 120 L130 150 M280 120 L250 150" ' + S + '/></g><g data-from="3"><ellipse cx="190" cy="210" rx="76" ry="62" ' + S + '/></g>'
                  '<g data-from="4"><ellipse cx="190" cy="210" rx="106" ry="86" ' + S + '/></g><g data-from="5"><ellipse cx="190" cy="210" rx="140" ry="112" ' + S + '/></g>'),
    "sats-gps": ('<circle cx="190" cy="270" r="30" ' + S + '/><g data-from="1"><circle cx="100" cy="120" r="8" ' + S + '/><circle cx="280" cy="120" r="8" ' + S + '/><circle cx="190" cy="90" r="8" ' + S + '/><circle cx="240" cy="160" r="8" ' + S + '/></g>'
                 '<g data-from="2"><path d="M100 128 L190 240 M280 128 L190 240" ' + S + '/></g><g data-from="3"><path d="M190 98 L190 240 M240 168 L190 240" ' + S + '/></g>'),
    "sats-weather": ('<circle cx="190" cy="230" r="50" ' + S + '/><g data-from="1"><circle cx="300" cy="230" r="8" ' + S + '/><path d="M240 230 H292" ' + S + '/></g><g data-from="4"><ellipse cx="190" cy="230" rx="30" ry="80" ' + S + '/></g><g data-from="5"><path d="M110 120 H270" ' + S + '/></g>'),
    "sats-debris": ('<circle cx="190" cy="230" r="46" ' + S + '/><g data-from="1"><circle cx="110" cy="140" r="4" ' + S + '/><circle cx="270" cy="150" r="4" ' + S + '/><circle cx="130" cy="290" r="4" ' + S + '/><circle cx="260" cy="280" r="4" ' + S + '/><circle cx="190" cy="130" r="4" ' + S + '/></g>'
                    '<g data-from="4"><path d="M80 180 L140 200" class="arc" ' + S + '/></g><g data-from="5"><rect x="170" y="150" width="40" height="24" rx="4" ' + S + '/></g>'),
}
LABELS = ()


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("sats-jobs", x("What satellites do for you", "Lo que los satélites hacen por ti"),
       x("Satellites do jobs from relaying calls to watching weather, and they fly in different orbits to do them.", "Los satélites hacen trabajos que van de retransmitir llamadas a vigilar el clima, y vuelan en órbitas distintas para hacerlos."),
       ((x("Jobs in the sky", "Trabajos en el cielo"), x("NASA says satellites relay TV signals and phone calls around the world, and photograph Earth so forecasters can predict weather and track hurricanes.", "La NASA dice que los satélites retransmiten señales de televisión y llamadas telefónicas por todo el mundo, y fotografían la Tierra para que los meteorólogos predigan el clima y sigan los huracanes."), ()),
        (x("Navigation and watching Earth", "Navegación y vigilar la Tierra"), x("GPS depends on a group of more than 30 satellites to find your location. Other satellites follow clouds, oceans, land and ice, measure gases such as carbon dioxide, and watch wildfires and volcanoes.", "El GPS depende de un grupo de más de 30 satélites para hallar tu ubicación. Otros satélites siguen las nubes, los océanos, la tierra y el hielo, miden gases como el dióxido de carbono y vigilan incendios forestales y volcanes."), ()),
        (x("What an orbit is", "Qué es una órbita"), x("An orbit is a regular, repeating path around another object. A satellite stays up when its speed balances Earth's gravity.", "Una órbita es un camino regular y repetido alrededor de otro objeto. Un satélite se mantiene arriba cuando su rapidez equilibra la gravedad de la Tierra."), ()),
        (x("Low Earth orbit", "Órbita terrestre baja"), x("Low orbit starts just above the atmosphere. NASA's Aqua satellite, at about 705 kilometers, takes about 99 minutes per lap. Most science satellites and many weather satellites fly low.", "La órbita baja empieza justo sobre la atmósfera. El satélite Aqua de la NASA, a unos 705 kilómetros, tarda unos 99 minutos en dar una vuelta. La mayoría de los satélites científicos y muchos satélites del clima vuelan bajo."), ()),
        (x("Medium and geostationary orbits", "Órbitas medias y geoestacionarias"), x("GPS satellites fly in medium Earth orbit at about 20,200 kilometers, one lap every 12 hours. Geostationary satellites sit about 36,000 kilometers up, circle once every 24 hours over the equator, and so seem fixed over one spot.", "Los satélites GPS vuelan en órbita terrestre media a unos 20.200 kilómetros, una vuelta cada 12 horas. Los geoestacionarios están a unos 36.000 kilómetros, dan una vuelta cada 24 horas sobre el ecuador y por eso parecen fijos sobre un punto."), ())),
       ((x("Which orbit makes a satellite appear fixed over one spot?", "¿Qué órbita hace que un satélite parezca fijo sobre un punto?"), (x("Geostationary orbit", "La órbita geoestacionaria"), x("Polar low Earth orbit", "Órbita polar baja"), x("Medium altitude orbit", "Órbita de altitud media")), 0, x("It circles once every 24 hours, matching Earth's spin.", "Da una vuelta cada 24 horas, igual que el giro de la Tierra.")),
        (x("About how long does NASA's Aqua at 705 kilometers take for one orbit?", "¿Cuánto tarda más o menos en una órbita el Aqua de la NASA a 705 kilómetros?"), (x("99 minutes", "99 minutos"), x("About 12 hours", "Unas 12 horas"), x("About 24 hours", "Unas 24 horas")), 0, x("NASA's orbit catalog gives about 99 minutes at that height.", "El catálogo de órbitas de la NASA da unos 99 minutos a esa altura.")),
        (x("GPS satellites fly at about what height?", "¿A qué altura vuelan más o menos los satélites GPS?"), (x("20,200 kilometers", "20.200 kilómetros"), x("705 kilometers", "705 kilómetros"), x("36,000 kilometers", "36.000 kilómetros")), 0, x("NASA puts GPS in medium Earth orbit at about 20,200 kilometers.", "La NASA pone al GPS en órbita terrestre media a unos 20.200 kilómetros.")),),
       (SATA, ORB)),
    _l("sats-gps", x("How GPS finds you", "Cómo te encuentra el GPS"),
       x("Satellites broadcast where they are and what time it is, and your receiver turns the delays into a position.", "Los satélites emiten dónde están y qué hora es, y tu receptor convierte los retrasos en una posición."),
       ((x("Satellites that broadcast", "Satélites que emiten"), x("Each GPS satellite sends out its position and the time at regular intervals. Your receiver only listens.", "Cada satélite GPS envía su posición y la hora a intervalos regulares. Tu receptor solo escucha."), ()),
        (x("Distance from timing", "Distancia a partir del tiempo"), x("The receiver works out how long each signal took to arrive, and that gives its distance from that satellite.", "El receptor calcula cuánto tardó en llegar cada señal, y eso da su distancia a ese satélite."), ()),
        (x("Four or more satellites", "Cuatro o más satélites"), x("With distances to four or more satellites, a receiver such as the one in a phone can fix your location.", "Con las distancias a cuatro o más satélites, un receptor como el de un teléfono puede fijar tu ubicación."), ()),
        (x("The constellation", "La constelación"), x("The design calls for at least 24 satellites in six orbital planes tilted 55 degrees to the equator, about 20,200 kilometers up, one lap every 12 hours. NASA says more than 30 are operating now.", "El diseño pide al menos 24 satélites en seis planos orbitales inclinados 55 grados respecto al ecuador, a unos 20.200 kilómetros de altura, una vuelta cada 12 horas. La NASA dice que ahora operan más de 30."), ()),
        (x("Atomic clocks and timing", "Relojes atómicos y tiempo"), x("Each satellite carries redundant atomic clocks. GPS can deliver time to about 10 nanoseconds, and its timing is used by communications networks, banking systems, financial markets and power grids.", "Cada satélite lleva relojes atómicos redundantes. El GPS puede dar la hora con una precisión de unos 10 nanosegundos, y su tiempo lo usan las redes de comunicaciones, los bancos, los mercados financieros y las redes eléctricas."), ())),
       ((x("What does a GPS satellite broadcast?", "¿Qué emite un satélite GPS?"), (x("Its position and the time", "Su posición y la hora"), x("Your phone's exact location", "La ubicación exacta de tu teléfono"), x("A street map of the area", "Un mapa de calles de la zona")), 0, x("NASA says each satellite transmits its position and time.", "La NASA dice que cada satélite transmite su posición y la hora.")),
        (x("How many satellites give a fix, per NASA Space Place?", "¿Cuántos satélites dan una ubicación, según NASA Space Place?"), (x("Four or more", "Cuatro o más"), x("Only one satellite", "Un solo satélite"), x("Just two satellites", "Solo dos satélites")), 0, x("Distances to four or more satellites determine location.", "Las distancias a cuatro o más satélites determinan la ubicación.")),
        (x("What hardware keeps GPS time exact?", "¿Qué equipo mantiene exacta la hora del GPS?"), (x("Atomic clocks", "Relojes atómicos"), x("Pendulum clocks", "Relojes de péndulo"), x("Large radar dishes", "Grandes antenas de radar")), 0, x("Each satellite has redundant atomic clocks.", "Cada satélite tiene relojes atómicos redundantes.")),),
       (GPSN, GPSK, GPSG)),
    _l("sats-weather", x("Weather and Earth watching satellites", "Satélites del clima y de vigilancia de la Tierra"),
       x("Some satellites hover over one region while others sweep pole to pole, and together they watch weather and the planet.", "Algunos satélites se quedan sobre una región y otros barren de polo a polo, y juntos vigilan el clima y el planeta."),
       ((x("GOES hold still", "Los GOES se quedan quietos"), x("NOAA's GOES satellites orbit 22,236 miles above the equator at the speed of Earth's rotation, so they stay over the same area.", "Los satélites GOES de la NOAA orbitan a 22.236 millas sobre el ecuador a la rapidez de rotación de la Tierra, así que se quedan sobre la misma zona."), ()),
        (x("What GOES see", "Lo que ven los GOES"), x("They image storms and hurricanes as often as every 30 seconds, map lightning from space, and monitor the Sun for eruptions and particles.", "Toman imágenes de tormentas y huracanes hasta cada 30 segundos, mapean los relámpagos desde el espacio y vigilan el Sol en busca de erupciones y partículas."), ()),
        (x("East and West", "Este y Oeste"), x("GOES 19 is GOES East and GOES 18 is GOES West. Together they cover more than half the globe, from west Africa to New Zealand.", "GOES 19 es GOES Este y GOES 18 es GOES Oeste. Juntos cubren más de la mitad del globo, del oeste de África a Nueva Zelanda."), ()),
        (x("Polar satellites", "Satélites polares"), x("NOAA's JPSS satellites travel pole to pole 14 times a day and give full global coverage twice daily. They provide data behind short and long range forecasts, including severe weather.", "Los satélites JPSS de la NOAA viajan de polo a polo 14 veces al día y dan cobertura global completa dos veces al día. Aportan datos para los pronósticos de corto y largo plazo, incluido el clima severo."), ()),
        (x("NASA looks at Earth", "La NASA mira la Tierra"), x("NASA's NISAR radar maps nearly all land and ice surfaces twice every 12 days, PACE reads ocean color to track ocean life, smoke and dust, and SWOT measures water heights in rivers, lakes and the ocean.", "El radar NISAR de la NASA mapea casi toda la superficie de tierra y hielo dos veces cada 12 días, PACE lee el color del océano para seguir la vida marina, el humo y el polvo, y SWOT mide la altura del agua en ríos, lagos y el océano."), ())),
       ((x("How often does JPSS cover the whole globe?", "¿Cada cuánto cubre JPSS todo el globo?"), (x("Twice daily", "Dos veces al día"), x("Once a year", "Una vez al año"), x("Every 30 seconds", "Cada 30 segundos")), 0, x("NOAA says it gives full global coverage twice daily.", "La NOAA dice que da cobertura global completa dos veces al día.")),
        (x("Why do GOES satellites stay over one area?", "¿Por qué los satélites GOES se quedan sobre una zona?"), (x("They match Earth's spin speed", "Igualan la velocidad de giro de la Tierra"), x("They hover using rocket engines", "Se mantienen suspendidos con motores de cohete"), x("They are parked on the Moon", "Están estacionados en la Luna")), 0, x("NOAA says they orbit at the speed of Earth's rotation.", "La NOAA dice que orbitan a la rapidez de rotación de la Tierra.")),
        (x("What does PACE read to track ocean life?", "¿Qué lee PACE para seguir la vida marina?"), (x("Ocean color", "El color del océano"), x("Wind speed only", "Solo la rapidez del viento"), x("Radio stations", "Estaciones de radio")), 0, x("NASA says PACE reads ocean color.", "La NASA dice que PACE lee el color del océano.")),),
       (GOES, JPSS, EARTH)),
    _l("sats-debris", x("Space junk and keeping satellites safe", "Basura espacial y cómo proteger a los satélites"),
       x("Dead hardware still circles Earth at huge speed, so it is tracked and sometimes dodged.", "El equipo muerto sigue girando alrededor de la Tierra a gran rapidez, así que se rastrea y a veces se esquiva."),
       ((x("What debris is", "Qué son los desechos"), x("NASA defines orbital debris as any human made object in orbit that no longer serves a useful purpose.", "La NASA define los desechos orbitales como cualquier objeto hecho por humanos en órbita que ya no sirve para nada útil."), ()),
        (x("How many pieces", "Cuántas piezas"), x("About 50,000 large trackable objects orbit Earth, and NASA estimates about 100 million millimeter sized pieces.", "Unos 50.000 objetos grandes y rastreables orbitan la Tierra, y la NASA estima unas 100 millones de piezas del tamaño de un milímetro."), ()),
        (x("How it is tracked", "Cómo se rastrea"), x("The U.S. Space Surveillance Network routinely tracks and catalogs objects generally over 10 centimeters. Smaller debris is estimated with ground radars, statistics and models.", "La Red de Vigilancia Espacial de Estados Unidos rastrea y cataloga de forma rutinaria objetos de por lo general más de 10 centímetros. Los desechos más pequeños se estiman con radares en tierra, estadísticas y modelos."), ()),
        (x("Speed makes it dangerous", "La rapidez lo hace peligroso"), x("In low Earth orbit, below 2,000 kilometers, debris moves about 7 to 8 kilometers per second. NASA says typical collision speed between objects is about 10 kilometers per second.", "En órbita terrestre baja, bajo los 2.000 kilómetros, los desechos se mueven a unos 7 a 8 kilómetros por segundo. La NASA dice que la rapidez típica de colisión entre objetos es de unos 10 kilómetros por segundo."), ()),
        (x("Protecting the station", "Proteger la estación"), x("NASA says the space station has the heaviest shielding of any spacecraft flown, and protects critical parts from debris up to 1 centimeter. If a tracked object may pass within a few miles with a collision chance above 1 in 10,000, the station normally maneuvers.", "La NASA dice que la estación espacial tiene el blindaje más pesado de cualquier nave que haya volado y protege las partes críticas de desechos de hasta 1 centímetro. Si un objeto rastreado puede pasar a pocas millas con una probabilidad de colisión mayor a 1 en 10.000, la estación normalmente maniobra."), ())),
       ((x("Which debris does the Space Surveillance Network generally track?", "¿Qué desechos rastrea por lo general la Red de Vigilancia Espacial?"), (x("Over 10 centimeters", "De más de 10 centímetros"), x("Under 1 millimeter", "De menos de 1 milímetro"), x("Only dead satellites", "Solo satélites muertos")), 0, x("NASA says objects generally over 10 centimeters.", "La NASA dice que objetos de por lo general más de 10 centímetros.")),
        (x("At what collision chance does the station normally move?", "¿Con qué probabilidad de colisión se mueve normalmente la estación?"), (x("Over 1 in 10,000", "Más de 1 en 10.000"), x("Over 1 in 2", "Más de 1 en 2"), x("Only after a hit", "Solo después de un golpe")), 0, x("NASA gives the 1 in 10,000 threshold.", "La NASA da el umbral de 1 en 10.000.")),
        (x("About how fast does low orbit debris travel?", "¿A qué rapidez viajan más o menos los desechos en órbita baja?"), (x("7 to 8 kilometers per second", "De 7 a 8 kilómetros por segundo"), x("70 kilometers per second", "70 kilómetros por segundo"), x("1 kilometer per second", "1 kilómetro por segundo")), 0, x("NASA states 7 to 8 kilometers per second.", "La NASA indica de 7 a 8 kilómetros por segundo.")),),
       (DEBRIS,)),
)

ES["What satellites do, how GPS finds you, weather satellites and space junk, in the words of NASA, NOAA and GPS.gov."] = "Lo que hacen los satélites, cómo te encuentra el GPS, los satélites del clima y la basura espacial, con las palabras de la NASA, la NOAA y GPS.gov."
UI_ES = {"Satellites and GPS": "Satélites y GPS"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Satellites and GPS lessons (academy_sats.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-sats.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
