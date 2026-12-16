"""Astro Academy, topic 17: Launch sites around the world (/academy/<slug>/, Spanish from es_site.py). Four lessons of 5 short steps, a three question quiz and a badge
kept only in this browser. Every fact is NASA's, ESA's, ISRO's or CNSA's, from the page named under Sources and read on the day in docs/research_sites.json (gaps in docs/ACADEMY.md):
Space Force, Rocket Lab, JAXA and FAA pages refused our reader, so Starbase and the reasons for Mahia are not taught. Our own words; no hyphens in copy. x(english, spanish) keeps
its Spanish; the Spanish file is made from ES (`python3 academy_sites.py --es`)."""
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
SPIN = src("NASA: Chapter 14, Launch (Basics of Space Flight)", "NASA: Capítulo 14, Lanzamiento (Fundamentos del vuelo espacial)", "https://science.nasa.gov/learn/basics-of-space-flight/chapter14-1/")
KOU = src("ESA: Europe's Spaceport in French Guiana", "ESA: el puerto espacial de Europa en la Guayana Francesa", "https://www.esa.int/establishment/about-us/directorates/space-transportation/europe-s-spaceport/europe-s-spaceport")
ORB = src("NASA Earth Observatory: catalog of Earth satellite orbits", "NASA Earth Observatory: catálogo de órbitas de satélites terrestres", "https://science.nasa.gov/earth/earth-observatory/catalog-of-earth-satellite-orbits")
A11 = src("NASA Earth Observatory: Apollo 11 launch pad", "NASA Earth Observatory: la plataforma de lanzamiento del Apolo 11", "https://science.nasa.gov/earth/earth-observatory/apollo-11-launch-pad-39376/")
LSP = src("NASA Launch Services Program: launch sites", "Programa de Servicios de Lanzamiento de la NASA: sitios de lanzamiento", "https://www.nasa.gov/kennedy/launch-services-program/launch-services-program-launch-sites/")
LOPS = src("NASA KSC: launch operations", "NASA KSC: operaciones de lanzamiento", "https://public.ksc.nasa.gov/lspeducation/launch-operations/")
KHIST = src("NASA: Kennedy Space Center history", "NASA: historia del Centro Espacial Kennedy", "https://www.nasa.gov/kennedy/kennedy-space-center-history/")
VAN = src("NASA Earth Observatory: Earth science lifts off from the California coast", "NASA Earth Observatory: la ciencia de la Tierra despega desde la costa de California", "https://science.nasa.gov/earth/earth-observatory/earth-science-lifts-off-from-the-california-coast-80853")
WAL = src("NASA: Wallops Flight Facility Visitor Center", "NASA: Centro de Visitantes de Wallops", "https://www.nasa.gov/wallops/visitor-center/")
KOUA = src("ESA: Earth from Space, Kourou", "ESA: la Tierra desde el espacio, Kourou", "https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Earth_from_Space_Kourou_French_Guiana")
A6 = src("ESA: Ariane 6 launch complex inaugurated", "ESA: inauguración del complejo de lanzamiento del Ariane 6", "https://www.esa.int/Enabling_Support/Space_Transportation/Europe_s_Spaceport/Ariane_6_launch_complex_inaugurated_at_Europe_s_Spaceport")
BAI = src("ESA: Baikonur Cosmodrome", "ESA: el cosmódromo de Baikonur", "https://www.esa.int/Science_Exploration/Space_Science/Baikonur_Cosmodrome")
BAIN = src("NASA: Baikonur Cosmodrome, Kazakhstan", "NASA: el cosmódromo de Baikonur, Kazajistán", "https://science.nasa.gov/photojournal/baikonur-cosmodrome-kazakhstan/")
ISRO = src("ISRO: launch services", "ISRO: servicios de lanzamiento", "https://www.isro.gov.in/launchservices.html")
GND = src("NASA: ground facilities", "NASA: instalaciones en tierra", "https://www.nasa.gov/international-space-station/ground-facilities/")
CNSA = src("CNSA: China's fourth space launch center", "CNSA: el cuarto centro de lanzamiento espacial de China", "https://www.cnsa.gov.cn/english/n6465652/n6465653/c6478925/content.html")

DIAGRAMS = {
    "sites-why": ('<circle cx="180" cy="190" r="96" ' + S + '/><g data-from="1"><path d="M110 120 A96 96 0 0 1 250 120" class="arc" ' + S + '/><path d="M250 120 l-10 -2 m10 2 l-2 -10" ' + S + '/></g>'
                  '<g data-from="2"><path d="M84 190 H276" class="arc dash" ' + S + '/></g><g data-from="3"><circle cx="256" cy="190" r="7" class="dot"/><path d="M262 178 L292 166" ' + S + '/></g>'
                  '<g data-from="4"><path d="M268 190 C300 190 320 180 336 164" ' + S + '/><path d="M284 214 C306 222 326 224 346 214 M290 224 C312 232 332 234 350 226" class="arc" ' + S + '/></g>'
                  '<g data-from="5"><circle cx="64" cy="262" r="5" ' + S + '/><circle cx="96" cy="276" r="5" ' + S + '/></g>'),
    "sites-us": ('<path d="M40 250 H320" ' + S + '/><g data-from="1"><circle cx="296" cy="222" r="8" class="dot"/><path d="M296 214 V190" ' + S + '/></g><g data-from="3"><circle cx="44" cy="136" r="8" class="dot"/><path d="M52 140 L84 168 M52 144 L84 200" class="arc dash" ' + S + '/></g>'
                 '<g data-from="4"><circle cx="262" cy="150" r="7" class="dot"/></g><g data-from="5"><circle cx="76" cy="66" r="7" class="dot"/></g><g data-from="2"><path d="M296 180 C320 170 336 170 350 176" class="arc" ' + S + '/></g>'),
    "sites-world": ('<circle cx="180" cy="180" r="120" ' + S + '/><path d="M60 180 H300" class="arc dash" ' + S + '/><g data-from="1"><circle cx="134" cy="184" r="7" class="dot"/></g><g data-from="2"><circle cx="206" cy="122" r="7" class="dot"/></g>'
                    '<g data-from="4"><circle cx="262" cy="172" r="7" class="dot"/></g><g data-from="5"><circle cx="278" cy="148" r="7" class="dot"/><circle cx="300" cy="248" r="7" class="dot"/></g><g data-from="3"><circle cx="222" cy="152" r="5" class="dot"/></g>'),
    "sites-orbit": ('<circle cx="180" cy="180" r="50" ' + S + '/><g data-from="1"><ellipse cx="180" cy="180" rx="120" ry="48" class="arc" ' + S + '/></g><g data-from="2"><ellipse cx="180" cy="180" rx="44" ry="130" class="arc" ' + S + '/></g>'
                    '<g data-from="3"><ellipse cx="180" cy="180" rx="110" ry="80" transform="rotate(-50 180 180)" class="arc dash" ' + S + '/></g><g data-from="4"><circle cx="300" cy="150" r="7" class="dot"/></g>'
                    '<g data-from="5"><path d="M60 300 H300" ' + S + '/><path d="M180 300 V270" class="arc" ' + S + '/></g>'),
}
LABELS = ()


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("sites-why", x("Why launch sites sit near the equator and the sea", "Por qué los sitios de lanzamiento están cerca del ecuador y del mar"),
       x("Earth's spin gives free speed, and a path over water keeps a failed rocket away from people.", "El giro de la Tierra da rapidez gratis, y un camino sobre el agua mantiene a un cohete que falla lejos de la gente."),
       ((x("Free speed from the spin", "Rapidez gratis por el giro"), x("Earth turns eastward. NASA says a rocket on the ground at the equator already moves at over 1,650 kilometers per hour, and that speed can be put toward the roughly 28,000 kilometers per hour needed for orbit.", "La Tierra gira hacia el este. La NASA dice que un cohete en el suelo, en el ecuador, ya se mueve a más de 1.650 kilómetros por hora, y esa rapidez se puede aprovechar para los unos 28.000 kilómetros por hora que hacen falta para orbitar."), ()),
        (x("Less fuel near the equator", "Menos combustible cerca del ecuador"), x("Launching from near the equator means less propellant is needed. NASA adds that an orbit with a high inclination gets no such free ride.", "Lanzar cerca del ecuador exige menos propergol. La NASA añade que una órbita de alta inclinación no recibe esa ayuda."), ()),
        (x("Kourou, close to the line", "Kourou, cerca de la línea"), x("ESA's spaceport at Kourou, French Guiana, lies at 5 degrees 3 minutes north, just over 500 kilometers from the equator. ESA says Earth's rotation adds 460 meters per second to a launcher there.", "El puerto espacial de la ESA en Kourou, Guayana Francesa, está a 5 grados 3 minutos norte, a poco más de 500 kilómetros del ecuador. La ESA dice que la rotación de la Tierra suma 460 metros por segundo a un lanzador allí."), ()),
        (x("A clear path over water", "Un camino libre sobre el agua"), x("A launch site needs a clear path downrange so a rocket does not fly over populated areas if something goes wrong. NASA notes that at Cape Canaveral rockets can aim east over the Atlantic Ocean.", "Un sitio de lanzamiento necesita un camino libre en la dirección del vuelo para que el cohete no sobrevuele zonas pobladas si algo sale mal. La NASA señala que en Cabo Cañaveral los cohetes pueden apuntar al este sobre el océano Atlántico."), ()),
        (x("Quiet land", "Tierra tranquila"), x("ESA says French Guiana is scarcely populated and mostly forest, with no risk of cyclones or earthquakes. In 1964 the French government chose Kourou from 14 other sites.", "La ESA dice que la Guayana Francesa está poco poblada y es sobre todo selva, sin riesgo de ciclones ni terremotos. En 1964 el gobierno francés eligió Kourou entre otros 14 sitios."), ())),
       ((x("About how fast does NASA say the ground moves at the equator?", "¿A qué rapidez dice la NASA que se mueve el suelo en el ecuador?"), (x("Over 1,650 kilometers per hour", "Más de 1.650 kilómetros por hora"), x("About 165 kilometers per hour", "Unos 165 kilómetros por hora"), x("About 28 kilometers per hour", "Unos 28 kilómetros por hora")), 0, x("NASA says over 1,650 kilometers per hour at the equator.", "La NASA dice que más de 1.650 kilómetros por hora en el ecuador.")),
        (x("Why do rockets at the Cape aim east over the ocean?", "¿Por qué los cohetes del Cabo apuntan al este sobre el océano?"), (x("A failure falls far from populated areas", "Un fallo cae lejos de zonas pobladas"), x("The ocean makes the rocket lighter", "El océano hace más ligero al cohete"), x("Radio signals travel better over water", "Las señales de radio viajan mejor sobre el agua")), 0, x("NASA says the Atlantic is far from heavily populated areas if something goes wrong.", "La NASA dice que el Atlántico queda lejos de zonas muy pobladas si algo sale mal.")),
        (x("Which kind of orbit gets no free ride from the spin?", "¿Qué tipo de órbita no recibe ayuda del giro?"), (x("A high inclination orbit", "Una órbita de alta inclinación"), x("A low inclination orbit", "Una órbita de baja inclinación"), x("Every orbit gets the same", "Todas reciben lo mismo")), 0, x("NASA says an orbit with a high inclination gets no such free ride.", "La NASA dice que una órbita de alta inclinación no recibe esa ayuda."))),
       (SPIN, KOU, ORB, A11)),
    _l("sites-us", x("Launch sites in the United States", "Sitios de lanzamiento en Estados Unidos"),
       x("Florida for the equator side, California for polar orbits, and Virginia for science rockets.", "Florida para el lado del ecuador, California para órbitas polares y Virginia para cohetes científicos."),
       ((x("Florida", "Florida"), x("NASA lists Cape Canaveral Space Force Station in Florida among its launch sites. Kennedy Space Center grew on Merritt Island beside the existing Cape Canaveral pads.", "La NASA incluye la Estación de la Fuerza Espacial de Cabo Cañaveral, en Florida, entre sus sitios de lanzamiento. El Centro Espacial Kennedy creció en la isla Merritt, junto a las plataformas que ya tenía Cabo Cañaveral."), ()),
        (x("What suits the Cape", "Qué le conviene al Cabo"), x("NASA's Launch Services Program says Cape Canaveral suits west to east or equatorial orbits.", "El Programa de Servicios de Lanzamiento de la NASA dice que Cabo Cañaveral conviene a órbitas de oeste a este o ecuatoriales."), ()),
        (x("Vandenberg", "Vandenberg"), x("Vandenberg Space Force Base in California juts into the Pacific, so rockets can head south over water and avoid towns and cities. NASA calls it its preferred site for polar orbit satellites.", "La Base de la Fuerza Espacial Vandenberg, en California, se adentra en el Pacífico, así que los cohetes pueden ir al sur sobre el agua y evitar pueblos y ciudades. La NASA la llama su sitio preferido para satélites de órbita polar."), ()),
        (x("Wallops", "Wallops"), x("On Virginia's Eastern Shore, Wallops has launched more than 16,000 rockets. NASA calls it its principal facility for suborbital research programs, run by Goddard Space Flight Center.", "En la costa este de Virginia, Wallops ha lanzado más de 16.000 cohetes. La NASA lo llama su instalación principal para programas de investigación suborbital, a cargo del Centro de Vuelo Espacial Goddard."), ()),
        (x("Alaska and the Pacific", "Alaska y el Pacífico"), x("NASA's Launch Services Program also lists Kodiak Island, Alaska, as one of the best places in the world for polar launches, and the Reagan Test Site on Kwajalein Atoll for equatorial and low inclination orbits.", "El Programa de Servicios de Lanzamiento de la NASA también incluye la isla Kodiak, en Alaska, como uno de los mejores lugares del mundo para lanzamientos polares, y el sitio de pruebas Reagan, en el atolón Kwajalein, para órbitas ecuatoriales y de baja inclinación."), ())),
       ((x("Which U.S. site does NASA prefer for polar orbit satellites?", "¿Qué sitio de Estados Unidos prefiere la NASA para satélites de órbita polar?"), (x("Vandenberg in California", "Vandenberg, en California"), x("Wallops in Virginia", "Wallops, en Virginia"), x("Cape Canaveral in Florida", "Cabo Cañaveral, en Florida")), 0, x("NASA calls Vandenberg its preferred site for polar orbit satellites.", "La NASA llama a Vandenberg su sitio preferido para satélites de órbita polar.")),
        (x("About how many rockets has Wallops launched?", "¿Cuántos cohetes ha lanzado más o menos Wallops?"), (x("More than 16,000", "Más de 16.000"), x("Only about 160", "Solo unos 160"), x("Only about 1,600", "Solo unos 1,600")), 0, x("NASA says more than 16,000.", "La NASA dice que más de 16.000.")),
        (x("Where is Kodiak Island?", "¿Dónde está la isla Kodiak?"), (x("Alaska", "Alaska"), x("Hawaii", "Hawái"), x("Maine", "Maine")), 0, x("NASA's Launch Services Program lists Kodiak Island, Alaska.", "El Programa de Servicios de Lanzamiento de la NASA incluye la isla Kodiak, en Alaska."))),
       (LSP, LOPS, KHIST, VAN, WAL)),
    _l("sites-world", x("Launch sites in other countries", "Sitios de lanzamiento en otros países"),
       x("Europe, Kazakhstan, India, Japan, China and New Zealand each launch from a place chosen for its own reasons.", "Europa, Kazajistán, India, Japón, China y Nueva Zelanda lanzan cada uno desde un lugar elegido por sus propias razones."),
       ((x("Kourou", "Kourou"), x("ESA's page says Kourou is financed and run by ESA and CNES. It is home to the Ariane and Vega rocket families, and CNES was prime contractor to ESA for the Ariane 6 launch base.", "La página de la ESA dice que Kourou lo financian y operan la ESA y el CNES. Es el hogar de las familias de cohetes Ariane y Vega, y el CNES fue contratista principal de la ESA para la base de lanzamiento del Ariane 6."), ()),
        (x("Baikonur", "Baikonur"), x("Baikonur lies in the flat grasslands of Kazakhstan at 45.6 degrees north. Construction of the secret missile site began in 1955, and Sputnik 1 and Yuri Gagarin both launched from there.", "Baikonur está en las llanuras de Kazajistán, a 45,6 grados norte. La construcción del sitio secreto de misiles comenzó en 1955, y de allí despegaron el Sputnik 1 y Yuri Gagarin."), ()),
        (x("A rented city", "Una ciudad alquilada"), x("NASA says the city of Baikonur is in Kazakhstan but rented and administered by the Russian Federation to serve the cosmodrome.", "La NASA dice que la ciudad de Baikonur está en Kazajistán, pero la alquila y administra la Federación Rusa para dar servicio al cosmódromo."), ()),
        (x("India and Japan", "India y Japón"), x("ISRO's Satish Dhawan Space Centre is on India's east coast, 80 kilometers from Chennai and just above the equator, with two launch complexes. NASA describes Tanegashima as the largest rocket launch complex in Japan.", "El Centro Espacial Satish Dhawan de la ISRO está en la costa este de India, a 80 kilómetros de Chennai y justo por encima del ecuador, con dos complejos de lanzamiento. La NASA describe a Tanegashima como el mayor complejo de lanzamiento de cohetes de Japón."), ()),
        (x("China and New Zealand", "China y Nueva Zelanda"), x("China's Jiuquan, Taiyuan and Xichang centers are landlocked in the west or north. Wenchang, on Hainan, has the lowest latitude, and the CNSA says rockets there use less fuel to reach orbit. NASA also lists Rocket Lab's Launch Complex 1 on the Mahia Peninsula, New Zealand.", "Los centros chinos de Jiuquan, Taiyuan y Xichang están tierra adentro, en el oeste o el norte. Wenchang, en Hainan, tiene la latitud más baja, y la CNSA dice que allí los cohetes gastan menos combustible para llegar a órbita. La NASA también incluye el Complejo de Lanzamiento 1 de Rocket Lab, en la península de Mahia, Nueva Zelanda."), ())),
       ((x("Which two firsts launched from Baikonur?", "¿Qué dos hitos despegaron de Baikonur?"), (x("Sputnik 1 and Yuri Gagarin", "El Sputnik 1 y Yuri Gagarin"), x("Apollo 11 and Voyager 1", "Apolo 11 y Voyager 1"), x("Hubble and Webb telescopes", "Los telescopios Hubble y Webb")), 0, x("ESA says Sputnik 1 and Yuri Gagarin both launched from Baikonur.", "La ESA dice que el Sputnik 1 y Yuri Gagarin despegaron de Baikonur.")),
        (x("Who finances and runs Kourou?", "¿Quién financia y opera Kourou?"), (x("ESA and CNES", "La ESA y el CNES"), x("Only Roscosmos", "Solo Roscosmos"), x("Only ISRO", "Solo la ISRO")), 0, x("ESA's page says it is financed and run by ESA and CNES.", "La página de la ESA dice que lo financian y operan la ESA y el CNES.")),
        (x("Which Chinese launch center has the lowest latitude?", "¿Qué centro de lanzamiento chino tiene la latitud más baja?"), (x("Wenchang", "Wenchang"), x("Jiuquan", "Jiuquan"), x("Taiyuan", "Taiyuan")), 0, x("The CNSA says Wenchang, on Hainan, is the lowest latitude center.", "La CNSA dice que Wenchang, en Hainan, es el centro de latitud más baja."))),
       (KOU, KOUA, A6, BAI, BAIN, ISRO, GND, CNSA, LSP)),
    _l("sites-orbit", x("Choosing a site for an orbit", "Elegir un sitio según la órbita"),
       x("The orbit a mission needs decides which site can reach it cheaply.", "La órbita que necesita una misión decide qué sitio puede alcanzarla con menos costo."),
       ((x("No free boost", "Sin impulso gratis"), x("NASA says a spacecraft headed for a high inclination orbit has no free boost from Earth's rotation. The rocket must supply much or all of the orbital energy.", "La NASA dice que una nave que va a una órbita de alta inclinación no recibe impulso gratis de la rotación de la Tierra. El cohete debe aportar buena parte o toda la energía orbital."), ()),
        (x("Polar orbits cost more", "Las órbitas polares cuestan más"), x("A polar orbit gets no help from Earth's spin, so it takes more energy than an equatorial orbit.", "Una órbita polar no recibe ayuda del giro de la Tierra, así que requiere más energía que una órbita ecuatorial."), ()),
        (x("East coast, west coast", "Costa este, costa oeste"), x("NASA says east coast launches from Kennedy suit only low inclination orbits, so high inclination launches go from Vandenberg on the west coast. Its Launch Services Program adds that equatorial orbits typically launch from Cape Canaveral.", "La NASA dice que los lanzamientos de la costa este desde Kennedy sirven solo para órbitas de baja inclinación, así que los de alta inclinación salen de Vandenberg, en la costa oeste. Su Programa de Servicios de Lanzamiento añade que las órbitas ecuatoriales suelen lanzarse desde Cabo Cañaveral."), ()),
        (x("Baikonur's reach", "El alcance de Baikonur"), x("NASA's orbit catalog says Baikonur is frequently used to launch into polar and Molniya orbits.", "El catálogo de órbitas de la NASA dice que Baikonur se usa con frecuencia para lanzar a órbitas polares y Molniya."), ()),
        (x("The path matters too", "El camino también importa"), x("A vehicle should not fly over populated areas in case of accidents, so the downrange path matters as much as the latitude.", "Un vehículo no debe sobrevolar zonas pobladas por si hay accidentes, así que el camino de vuelo importa tanto como la latitud."), ())),
       ((x("Which site do high inclination launches use, says NASA?", "¿Qué sitio usan los lanzamientos de alta inclinación, según la NASA?"), (x("Vandenberg on the west coast", "Vandenberg, en la costa oeste"), x("Kennedy on Florida's east coast", "Kennedy en la costa este de Florida"), x("Any site works equally well", "Cualquier sitio sirve igual de bien")), 0, x("NASA says high inclination launches go from Vandenberg.", "La NASA dice que los lanzamientos de alta inclinación salen de Vandenberg.")),
        (x("Which orbit takes more energy?", "¿Qué órbita requiere más energía?"), (x("A polar orbit", "Una órbita polar"), x("An equatorial orbit", "Una órbita ecuatorial"), x("They take the same", "Requieren lo mismo")), 0, x("A polar orbit gets no help from the spin.", "Una órbita polar no recibe ayuda del giro.")),
        (x("What else must a launch path avoid?", "¿Qué más debe evitar el camino de un lanzamiento?"), (x("Heavily populated areas", "Zonas muy pobladas"), x("Open water far offshore", "Mar abierto lejos de la costa"), x("Clear skies overhead", "Cielos despejados arriba")), 0, x("NASA says a vehicle should not fly over populated areas in case of accidents.", "La NASA dice que un vehículo no debe sobrevolar zonas pobladas por si hay accidentes."))),
       (SPIN, ORB, LOPS, LSP)),
)

ES["Why sites sit near the equator and the sea, the United States, the world and which orbit each reaches, in the words of NASA, ESA, ISRO and the CNSA."] = "Por qué los sitios están cerca del ecuador y del mar, Estados Unidos, el mundo y qué órbita alcanza cada uno, con las palabras de la NASA, la ESA, la ISRO y la CNSA."
UI_ES = {"Launch sites around the world": "Sitios de lanzamiento por el mundo"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Launch sites lessons (academy_sites.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-sites.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
