"""Astro Academy, topic 5: How SpaceX changed the game (/academy/<slug>/, Spanish from es_site.py). Four lessons of 4 or 5 short steps, a three question quiz and a
badge kept only in this browser. Facts come from NASA pages (its inspector general, its picture of the day, a NASA hosted paper) and from two SpaceX documents
(the Falcon Payload User's Guide and its June 2026 investor deck, which says its figures are the company's own claims; every such step says "SpaceX says").
Research and its gaps: docs/ACADEMY.md, docs/research_spacex.json. Our own words; no hyphens in copy. x(english, spanish) keeps each string beside its Spanish;
the Spanish file is made from ES (`python3 academy_spacex.py --es`)."""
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
APOD = src("NASA: Falcon 9 first stage landing (picture of the day, December 28, 2015)", "NASA: aterrizaje de la primera etapa del Falcon 9 (imagen del día, 28 de diciembre de 2015)", "https://science.nasa.gov/image-article/apod-2015-december-28-falcon-9-first-stage-landing")
GUIDE = src("SpaceX: Falcon Payload User's Guide (May 2025)", "SpaceX: guía del usuario de carga útil del Falcon (mayo de 2025)", "https://content.spacex.com/cms-assets/assets/falcon-users-guide-2025-05-09.pdf")
GRAPH = src("NASA: Falcon 9 launch and landing graphic", "NASA: gráfico del lanzamiento y aterrizaje del Falcon 9", "https://www.nasa.gov/wp-content/uploads/2020/08/falcon9_launch_and_landing.pdf")
CREW11 = src("NASA: Crew 11 launch, Falcon 9 first stage lands", "NASA: lanzamiento de Crew 11, aterriza la primera etapa del Falcon 9", "https://www.nasa.gov/blogs/spacestation/2025/08/01/falcon-9-first-stage-lands-successfully-3/")
OIG20 = src("NASA Inspector General: Commercial Crew Program management (2019)", "Inspector General de la NASA: gestión del Programa de Tripulación Comercial (2019)", "https://oig.nasa.gov/docs/IG-20-005.pdf")
JONES = src("NASA hosted paper by Harry Jones on launch costs (2018)", "Artículo de Harry Jones alojado por la NASA sobre costos de lanzamiento (2018)", "https://ntrs.nasa.gov/citations/20200001093")
SHUT = src("NASA: the Space Shuttle", "NASA: el transbordador espacial", "https://www.nasa.gov/missions/space-shuttle/")
DECK = src("SpaceX: investor roadshow deck (June 2026)", "SpaceX: presentación para inversionistas (junio de 2026)", "https://content.spacex.com/cms-assets/FINAL_Documents%20and%20Updates/SpaceX_IPO_Roadshow_Final.pdf")
OIG26 = src("NASA Inspector General: Human Landing System contracts (March 2026)", "Inspector General de la NASA: contratos del sistema de aterrizaje humano (marzo de 2026)", "https://oig.nasa.gov/wp-content/uploads/2026/03/final-report-ig-26-004-nasas-management-of-the-human-landing-system-contracts.pdf")

DIAGRAMS = {
    "spacex-reuse": ('<path d="M40 330 H320" stroke="currentColor" stroke-width="2" opacity=".35"/><g data-from="1"><path d="M110 330 V110" class="arc" ' + S + '/></g>'
                     '<g data-from="2"><path d="M110 110 C150 70 210 70 230 110" class="arc dash" ' + S + '/></g>'
                     '<g data-from="3"><path d="M230 110 V320 M218 306 L230 320 L242 306" ' + S + '/></g><g data-from="4"><path d="M214 334 L206 346 M246 334 L254 346" ' + S + '/></g>'),
    "spacex-cost": ('<path d="M50 320 H320 M50 320 V60" stroke="currentColor" stroke-width="2" opacity=".35"/>'
                    '<g data-from="1"><rect x="90" y="80" width="40" height="240" rx="6" ' + S + '/></g><g data-from="3"><rect x="170" y="290" width="40" height="30" rx="6" fill="currentColor" opacity=".3"/><rect x="170" y="290" width="40" height="30" rx="6" ' + S + '/></g>'),
    "spacex-cadence": ('<path d="M40 330 H320" stroke="currentColor" stroke-width="2" opacity=".35"/>'
                       '<g data-from="1"><rect x="70" y="270" width="30" height="60" rx="5" ' + S + '/></g><g data-from="2"><rect x="150" y="150" width="30" height="180" rx="5" ' + S + '/></g>'
                       '<g data-from="3"><circle cx="260" cy="120" r="30" ' + S + '/><circle cx="280" cy="100" r="5" class="dot"/><circle cx="245" cy="130" r="5" class="dot"/><circle cx="268" cy="140" r="5" class="dot"/></g>'),
    "spacex-starship": ('<path d="M40 330 H320" stroke="currentColor" stroke-width="2" opacity=".35"/>'
                        '<g data-from="1"><path d="M110 330 V150 L130 110 L150 150 V330" ' + S + '/></g><g data-from="3"><path d="M200 330 V120 M200 120 L230 120 M200 140 H230" ' + S + '/><path d="M150 330 V270" class="fl" ' + S + '/></g>'),
}
LABELS = ()

LESSONS = (
    {"slug": "spacex-reuse", "title": x("Landing and flying boosters again", "Aterrizar y volver a volar propulsores"),
     "intro": x("Before Falcon 9, a rocket's first stage fell into the sea after one use. Here is what changed, and how a booster comes back.", "Antes del Falcon 9, la primera etapa de un cohete caía al mar tras un solo uso. Esto es lo que cambió y cómo vuelve un propulsor."),
     "steps": (
         (x("December 2015: the first landing", "Diciembre de 2015: el primer aterrizaje"), x("NASA's picture of the day for December 28, 2015 says a Falcon 9 first stage had landed on a pad near its Florida launch site the week before. NASA calls that controlled landing the first of its kind.", "La imagen del día de la NASA del 28 de diciembre de 2015 dice que una primera etapa del Falcon 9 había aterrizado la semana anterior en una plataforma cerca de su sitio de lanzamiento en Florida. La NASA llama a ese aterrizaje controlado el primero de su tipo."), ("booster",)),
         (x("How a booster comes back", "Cómo regresa un propulsor"), x("NASA's graphic shows the order: a boostback burn, a flip by cold gas thrusters, grid fins that deploy and steer, an entry burn, then a vertical landing on a drone ship.", "El gráfico de la NASA muestra el orden: un encendido de regreso, un giro con propulsores de gas frío, aletas de rejilla que se despliegan y dirigen, un encendido de entrada y un aterrizaje vertical en un barco autónomo."), ("drone-ship",)),
         (x("Four fins and four legs", "Cuatro aletas y cuatro patas"), x("SpaceX says a Falcon 9 first stage carries four grid fins near its top and four deployable legs at its base.", "SpaceX dice que la primera etapa del Falcon 9 lleva cuatro aletas de rejilla cerca de la parte superior y cuatro patas desplegables en la base."), ()),
         (x("On land or at sea", "En tierra o en el mar"), x("NASA's blog for the Crew 11 launch, posted August 1, 2025, says the first stage landed at Landing Zone 1 at Cape Canaveral, a land landing and not on a ship.", "El blog de la NASA sobre el lanzamiento de Crew 11, publicado el 1 de agosto de 2025, dice que la primera etapa aterrizó en la Zona de Aterrizaje 1 de Cabo Cañaveral, en tierra y no en un barco."), ("rtls",)),
         (x("Flying the same booster again", "Volar el mismo propulsor otra vez"), x("SpaceX says it reflew an orbital class rocket for the first time in 2017, and that by February 2025 it had reflown Falcon first stages more than 384 times, all successful. These are SpaceX's own figures.", "SpaceX dice que volvió a volar un cohete de clase orbital por primera vez en 2017 y que en febrero de 2025 había reutilizado primeras etapas del Falcon más de 384 veces, todas con éxito. Son cifras de la propia SpaceX."), ()),
     ),
     "quiz": (
         (x("What did NASA call the December 2015 landing?", "¿Cómo llamó la NASA al aterrizaje de diciembre de 2015?"), (x("The first controlled landing of its kind", "El primer aterrizaje controlado de su tipo"), x("A failed test that ended in an explosion", "Una prueba fallida que terminó en una explosión"), x("The first crewed flight of a Falcon 9", "El primer vuelo con tripulación de un Falcon 9")), 0, x("NASA's picture of the day called it the first of its kind.", "La imagen del día de la NASA lo llamó el primero de su tipo.")),
         (x("What steers a booster as it falls?", "¿Qué dirige a un propulsor mientras cae?"), (x("Grid fins", "Aletas de rejilla"), x("Wings", "Alas"), x("A parachute only", "Solo un paracaídas")), 0, x("The grid fins deploy and steer it down.", "Las aletas de rejilla se despliegan y lo dirigen hacia abajo.")),
         (x("Where did the Crew 11 booster land?", "¿Dónde aterrizó el propulsor de Crew 11?"), (x("Landing Zone 1 on land", "En la Zona de Aterrizaje 1, en tierra"), x("In the sea, on a drone ship", "En el mar, sobre una barcaza autónoma"), x("On a runway at the launch site", "En una pista del sitio de lanzamiento")), 0, x("NASA says it landed at Landing Zone 1, on land.", "La NASA dice que aterrizó en la Zona de Aterrizaje 1, en tierra.")),
     ),
     "sources": (APOD, GRAPH, GUIDE, CREW11), "also": ("rtls", "drone-ship")},
    {"slug": "spacex-cost", "title": x("What a seat and a kilogram cost", "Cuánto cuesta un asiento y un kilogramo"),
     "intro": x("Reusing rockets is about money. These are the numbers NASA's own reports give, and what each one is.", "Reutilizar cohetes es cuestión de dinero. Estas son las cifras de los propios informes de la NASA, y qué es cada una."),
     "steps": (
         (x("Buying seats on Soyuz", "Comprar asientos en la Soyuz"), x("NASA's inspector general says NASA bought 70 Soyuz seats since 2006, worth about 3.9 billion dollars, an average of 55.4 million dollars a seat through 2020.", "El inspector general de la NASA dice que la NASA compró 70 asientos en la Soyuz desde 2006, por unos 3.900 millones de dólares, un promedio de 55,4 millones de dólares por asiento hasta 2020."), ()),
         (x("Later seats cost more", "Los asientos posteriores costaron más"), x("The same report says the 12 seats NASA used or contracted after 2017 cost about 1 billion dollars, an average of 79.7 million dollars a seat.", "El mismo informe dice que los 12 asientos que la NASA usó o contrató después de 2017 costaron unos 1.000 millones de dólares, un promedio de 79,7 millones de dólares por asiento."), ()),
         (x("An estimate for the new ships", "Una estimación para las naves nuevas"), x("The inspector general estimated, from public information and four astronauts a flight, about 90 million dollars a seat for Boeing and about 55 million for SpaceX. That is an estimate, from 2019.", "El inspector general estimó, con información pública y cuatro astronautas por vuelo, unos 90 millones de dólares por asiento para Boeing y unos 55 millones para SpaceX. Es una estimación, de 2019."), ()),
         (x("Cost for each kilogram", "Costo por cada kilogramo"), x("A 2018 paper hosted by NASA, by Harry Jones, puts the Space Shuttle at about 54,500 dollars a kilogram to low Earth orbit, and Falcon 9 at its advertised price at about 2,720 dollars, a drop of about twenty times. These are the author's figures, not a NASA price.", "Un artículo de 2018 alojado por la NASA, de Harry Jones, calcula el transbordador en unos 54.500 dólares por kilogramo a órbita baja y el Falcon 9, con su precio anunciado, en unos 2.720 dólares, una caída de unas veinte veces. Son cifras del autor, no un precio de la NASA."), ()),
     ),
     "quiz": (
         (x("What did NASA's average Soyuz seat cost through 2020?", "¿Cuánto costó en promedio un asiento de la Soyuz para la NASA hasta 2020?"), (x("About 55.4 million dollars", "Unos 55,4 millones de dólares"), x("About 5 dollars", "Unos 5 dólares"), x("About 5 billion dollars", "Unos 5.000 millones de dólares")), 0, x("The inspector general gives an average of 55.4 million dollars.", "El inspector general da un promedio de 55,4 millones de dólares.")),
         (x("Is the 90 and 55 million dollar seat figure a final price?", "¿Es el dato de 90 y 55 millones de dólares por asiento un precio final?"), (x("No, it is an estimate from 2019", "No, es una estimación de 2019"), x("Yes, it is the signed contract price", "Sí, es el precio del contrato firmado"), x("It is a price per kilogram launched", "Es un precio por kilogramo lanzado")), 0, x("The inspector general calls it an estimate built from public information.", "El inspector general lo presenta como una estimación hecha con información pública.")),
         (x("Who made the cost for each kilogram comparison?", "¿Quién hizo la comparación del costo por kilogramo?"), (x("A paper's author, hosted by NASA", "El autor de un artículo, alojado por la NASA"), x("The launch provider, in a price list", "El proveedor de lanzamiento, en una lista de precios"), x("The FAA, in a licensing report", "La FAA, en un informe de licencias")), 0, x("It is Harry Jones's 2018 paper, not an official NASA price.", "Es el artículo de 2018 de Harry Jones, no un precio oficial de la NASA.")),
     ),
     "sources": (OIG20, JONES), "also": ()},
    {"slug": "spacex-cadence", "title": x("How often rockets fly, and Starlink", "Con qué frecuencia vuelan los cohetes, y Starlink"),
     "intro": x("Cheaper launches meant more of them. Here is how the pace compares with the Space Shuttle, and what Starlink has to do with it.", "Lanzamientos más baratos significaron más lanzamientos. Aquí se compara el ritmo con el del transbordador y se explica qué tiene que ver Starlink."),
     "steps": (
         (x("The shuttle's pace", "El ritmo del transbordador"), x("NASA says the Space Shuttle fleet flew 135 missions across 30 years, from April 12, 1981 to the final landing on July 21, 2011.", "La NASA dice que la flota del transbordador voló 135 misiones en 30 años, desde el 12 de abril de 1981 hasta el último aterrizaje el 21 de julio de 2011."), ()),
         (x("Falcon in one year", "El Falcon en un año"), x("SpaceX's June 2026 investor deck charts 165 Falcon family launches in 2025 and says more than 95 percent of its 2025 missions flew with at least one reused booster. These are SpaceX's own figures.", "La presentación para inversionistas de SpaceX de junio de 2026 muestra 165 lanzamientos de la familia Falcon en 2025 y dice que más del 95 por ciento de sus misiones de 2025 usaron al menos un propulsor reutilizado. Son cifras de la propia SpaceX."), ()),
         (x("A busy rocket", "Un cohete muy ocupado"), x("SpaceX says it had completed over 430 Falcon launches by the end of 2024. Its deck, with data to March 31, 2026, gives about 620 Falcon 9 flights and 11 Falcon Heavy flights.", "SpaceX dice que había completado más de 430 lanzamientos del Falcon a finales de 2024. Su presentación, con datos hasta el 31 de marzo de 2026, da unos 620 vuelos del Falcon 9 y 11 del Falcon Heavy."), ()),
         (x("Starlink", "Starlink"), x("SpaceX's deck calls Starlink the world's largest satellite internet network, with more than 9,600 satellites and about 10.3 million subscribers for the twelve months to March 31, 2026. Falcon 9 launches the satellites. These are SpaceX's own claims.", "La presentación de SpaceX llama a Starlink la mayor red de internet por satélite del mundo, con más de 9.600 satélites y unos 10,3 millones de suscriptores en los doce meses hasta el 31 de marzo de 2026. El Falcon 9 lanza los satélites. Son afirmaciones de la propia SpaceX."), ("leo",)),
     ),
     "quiz": (
         (x("How many missions did the Space Shuttle fly in 30 years?", "¿Cuántas misiones voló el transbordador en 30 años?"), (x("135", "135"), x("1,350", "1.350"), x("13", "13")), 0, x("NASA counts 135 missions from 1981 to 2011.", "La NASA cuenta 135 misiones de 1981 a 2011.")),
         (x("Where do the 165 Falcon launches in 2025 come from?", "¿De dónde sale el dato de 165 lanzamientos del Falcon en 2025?"), (x("SpaceX's own investor deck", "La presentación de SpaceX para inversionistas"), x("An official count kept by NASA", "Un conteo oficial de la NASA"), x("A launch license from the FAA", "Una licencia de lanzamiento de la FAA")), 0, x("It is a chart in SpaceX's own deck, so it is the company's claim.", "Es un gráfico de la propia presentación de SpaceX, así que es una afirmación de la empresa.")),
         (x("What launches the Starlink satellites?", "¿Qué lanza los satélites Starlink?"), (x("Falcon 9", "El Falcon 9"), x("The Space Shuttle", "El transbordador"), x("Soyuz", "La Soyuz")), 0, x("SpaceX's deck lists Starlink satellites as a use of Falcon 9.", "La presentación de SpaceX incluye a los satélites Starlink como un uso del Falcon 9.")),
     ),
     "sources": (SHUT, GUIDE, DECK), "also": ()},
    {"slug": "spacex-starship", "title": x("Starship: catching a booster", "Starship: atrapar un propulsor"),
     "intro": x("Starship aims to reuse the whole rocket. Here is what a NASA report and SpaceX itself say has been done, and what is still ahead.", "Starship busca reutilizar todo el cohete. Esto es lo que dicen un informe de la NASA y la propia SpaceX sobre lo logrado y lo que falta."),
     "steps": (
         (x("The goal", "La meta"), x("SpaceX's deck calls Starship the first heavy lift rocket built for full and rapid reusability. Its stated goal is airline like operations, with methane and liquid oxygen as the only marginal cost of a launch. This is SpaceX's claim.", "La presentación de SpaceX llama a Starship el primer cohete de carga pesada construido para reutilización total y rápida. Su meta declarada son operaciones como las de una aerolínea, con metano y oxígeno líquido como único costo marginal de un lanzamiento. Es una afirmación de SpaceX."), ()),
         (x("June 6, 2024: Flight 4", "6 de junio de 2024: Vuelo 4"), x("NASA's inspector general says Flight 4 saw the first successful controlled landings of the Starship and the booster.", "El inspector general de la NASA dice que el Vuelo 4 logró los primeros aterrizajes controlados exitosos de la nave Starship y del propulsor."), ()),
         (x("October 13, 2024: the catch", "13 de octubre de 2024: la captura"), x("The same report says Flight 5 demonstrated catching the Super Heavy booster at the launch pad using the tower arms.", "El mismo informe dice que el Vuelo 5 demostró la captura del propulsor Super Heavy en la plataforma de lanzamiento con los brazos de la torre."), ()),
         (x("Still to prove", "Lo que falta por demostrar"), x("SpaceX's deck says the booster's reusability is proven after 12 test flights, and that catching and reflying the ship is still ahead.", "La presentación de SpaceX dice que la reutilización del propulsor está demostrada tras 12 vuelos de prueba, y que atrapar y volver a volar la nave aún está por venir."), ()),
         (x("Starship and the Moon", "Starship y la Luna"), x("In July 2021 NASA awarded SpaceX a firm fixed price contract worth about 3 billion dollars to develop a lunar lander for Artemis III. The inspector general says it has been delayed at least 2 years since.", "En julio de 2021 la NASA otorgó a SpaceX un contrato de precio fijo por unos 3.000 millones de dólares para desarrollar un módulo lunar para Artemis III. El inspector general dice que se ha retrasado al menos 2 años desde entonces."), ()),
     ),
     "quiz": (
         (x("What happened on Flight 5, October 13, 2024?", "¿Qué pasó en el Vuelo 5, el 13 de octubre de 2024?"), (x("The Super Heavy booster was caught by the tower arms", "Los brazos de la torre atraparon el propulsor Super Heavy"), x("Starship flew to the Moon and landed there", "Starship voló a la Luna y aterrizó allí"), x("The booster was thrown away into the ocean", "El propulsor se desechó en el océano")), 0, x("NASA's inspector general says Flight 5 demonstrated the catch.", "El inspector general de la NASA dice que el Vuelo 5 demostró la captura.")),
         (x("What does SpaceX say is still ahead?", "¿Qué dice SpaceX que falta?"), (x("Catching and reflying the ship", "Atrapar y volver a volar la nave"), x("Building the first launch pad", "Construir la primera plataforma de lanzamiento"), x("Choosing a name for the booster", "Elegir un nombre para el propulsor")), 0, x("The deck says the ship's catch and reflight remains.", "La presentación dice que la captura y el reuso de la nave aún faltan.")),
         (x("What did NASA contract SpaceX for in July 2021?", "¿Para qué contrató la NASA a SpaceX en julio de 2021?"), (x("A lunar lander for Artemis III", "Un módulo lunar para Artemis III"), x("A new space suit for the crew", "Un nuevo traje espacial para la tripulación"), x("A weather satellite for the Moon", "Un satélite meteorológico para la Luna")), 0, x("A firm fixed price contract worth about 3 billion dollars.", "Un contrato de precio fijo por unos 3.000 millones de dólares.")),
     ),
     "sources": (DECK, OIG26), "also": ()},
)

ES["From landing boosters to catching them: reuse, cost, pace and Starship."] = "De aterrizar propulsores a atraparlos: reutilización, costo, ritmo y Starship."
UI_ES = {"How SpaceX changed the game": "Cómo SpaceX cambió el juego"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "How SpaceX changed the game lessons (academy_spacex.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-spacex.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
