"""Astro Academy, topic: The International Space Station's parts and modules (/academy/<slug>/, Spanish from es_site.py). Six lessons of 5 or 6 short steps, a three question quiz and a
badge kept only in this browser. Every fact is from a NASA, ESA, JAXA or Canadian Space Agency page named under Sources and read on 16 December 2026 (docs/research_issparts.json). NASA's
list of assembly elements gives launch and install dates, and where it names a provider we say "NASA lists". Gaps, left out on purpose: who built Zarya, Unity, Zvezda, Harmony,
Tranquility, Destiny and the Poisk, Rassvet and Nauka modules (no official page read says); Columbus's builder and mass; the Kibo parts' sizes; any radiator number; the Pirs
removal day (two pages read differ by a few days, so only July 2021 is used). Our own words; no hyphens in copy.
x(english, spanish) keeps its Spanish; the Spanish file is made from ES (`python3 academy_issparts.py --es`)."""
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
ASM = src("NASA: International Space Station assembly elements", "NASA: elementos de ensamblaje de la Estación Espacial Internacional", "https://www.nasa.gov/international-space-station/international-space-station-assembly-elements/")
FACTS = src("NASA: Space station facts and figures", "NASA: datos y cifras de la estación espacial", "https://www.nasa.gov/international-space-station/space-station-facts-and-figures/")
REF = src("NASA: International Space Station reference", "NASA: referencia de la Estación Espacial Internacional", "https://www.nasa.gov/reference/international-space-station/")
HOME = src("NASA: International Space Station", "NASA: la Estación Espacial Internacional", "https://www.nasa.gov/international-space-station/")
DES = src("NASA: Destiny laboratory module", "NASA: el módulo laboratorio Destiny", "https://www.nasa.gov/international-space-station/destiny-laboratory-module/")
COL = src("ESA: Columbus laboratory", "ESA: el laboratorio Columbus", "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/International_Space_Station/Columbus_laboratory")
CUP = src("ESA: Cupola", "ESA: la Cúpula (Cupola)", "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/International_Space_Station/Cupola")
KIBO = src("JAXA: Kibo, the Japanese Experiment Module", "JAXA: Kibo, el módulo japonés de experimentos", "https://iss.jaxa.jp/en/kibo/about/kibo/")
CSA = src("Canadian Space Agency: Canadarm2", "Agencia Espacial Canadiense: Canadarm2", "https://www.asc-csa.gc.ca/eng/iss/canadarm2/about.asp")
BEAM = src("NASA: Bigelow Expandable Activity Module (BEAM)", "NASA: el módulo expandible Bigelow (BEAM)", "https://www.nasa.gov/international-space-station/bigelow-expandable-activity-module-beam/")
NAUKA = src("NASA: Nauka docks to the Zvezda service module", "NASA: Nauka se acopla al módulo de servicio Zvezda", "https://www.nasa.gov/image-article/nauka-docks-zvezda-service-module/")


def box(x0, y0, w, h, arc=False):
    return f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="6"' + (' class="arc"' if arc else "") + " " + S + "/>"


def dots(*pts):
    return "".join(f'<circle cx="{a}" cy="{b}" r="7" class="dot"/>' for a, b in pts)


def g(n, body):
    return f'<g data-from="{n}">{body}</g>'


DIAGRAMS = {
    "iss-m-first": (g(1, box(30, 150, 80, 50, True)) + g(2, box(130, 150, 60, 50) + '<path d="M110 175 H130" ' + S + '/>') + g(3, dots((150, 120), (160, 120), (170, 120)))
                    + g(4, '<path d="M120 215 C130 245 160 245 170 215" class="arc dash" ' + S + '/><circle cx="145" cy="246" r="9" ' + S + '/>') + g(5, box(210, 150, 120, 50, True) + '<path d="M190 175 H210" ' + S + '/>')),
    "iss-m-labs": (g(1, box(130, 150, 100, 50)) + g(2, '<path d="M145 165 H215 M145 185 H215" class="arc" ' + S + '/>') + g(3, box(20, 150, 90, 50, True) + '<path d="M110 175 H130" ' + S + '/>')
                   + g(4, dots((50, 130), (65, 130), (80, 130))) + g(5, box(250, 150, 90, 50, True) + '<path d="M230 175 H250" ' + S + '/>') + g(6, box(250, 90, 90, 40) + '<path d="M295 130 V150" ' + S + '/>')),
    "iss-m-nodes": (g(1, '<rect x="140" y="140" width="80" height="80" rx="10" ' + S + '/>') + g(2, '<path d="M140 180 H90 M220 180 H270 M180 140 V90" ' + S + '/><circle cx="80" cy="180" r="8" class="dot"/><circle cx="280" cy="180" r="8" class="dot"/>')
                    + g(3, box(150, 260, 60, 50, True) + '<path d="M180 220 V260" ' + S + '/>') + g(4, '<path d="M150 70 C160 40 200 40 210 70 Z" ' + S + '/><path d="M180 70 V90" ' + S + '/>')
                    + g(5, '<circle cx="165" cy="58" r="4" class="dot"/><circle cx="180" cy="52" r="4" class="dot"/><circle cx="195" cy="58" r="4" class="dot"/>') + g(6, box(260, 250, 80, 50, True) + '<path d="M300 250 V220" ' + S + '/>')),
    "iss-m-russia": (g(1, box(130, 150, 100, 50)) + g(2, box(20, 150, 90, 50, True) + '<path d="M110 175 H130" ' + S + '/>') + g(3, box(130, 230, 100, 40, True) + '<path d="M180 200 V230" ' + S + '/>')
                     + g(4, box(250, 150, 90, 50, True) + '<path d="M230 175 H250" ' + S + '/>') + g(5, dots((140, 100), (160, 100), (180, 100), (200, 100), (220, 100)) + '<path d="M180 108 V150" ' + S + '/>')),
    "iss-m-truss": (g(1, '<path d="M30 190 H330" ' + S + '/><path d="M30 170 H330" ' + S + '/>') + g(2, '<path d="M170 170 V110 M190 170 V110" ' + S + '/><rect x="170" y="90" width="20" height="20" class="arc" ' + S + '/>')
                    + g(3, box(155, 160, 50, 40, True)) + g(4, '<path d="M60 170 V190 M90 170 V190 M120 170 V190 M240 170 V190 M270 170 V190 M300 170 V190" class="arc" ' + S + '/>')
                    + g(5, '<rect x="30" y="230" width="60" height="30" ' + S + '/><rect x="270" y="230" width="60" height="30" ' + S + '/><rect x="30" y="100" width="60" height="30" ' + S + '/><rect x="270" y="100" width="60" height="30" ' + S + '/>')
                    + g(6, '<rect x="100" y="270" width="160" height="14" class="arc dash" ' + S + '/>')),
    "iss-m-arm": (g(1, '<path d="M60 280 L120 200 L200 220" ' + S + '/><circle cx="60" cy="280" r="9" class="dot"/><circle cx="120" cy="200" r="9" ' + S + '/>') + g(2, '<rect x="200" y="200" width="60" height="40" class="arc" ' + S + '/><path d="M200 220 H190" ' + S + '/>')
                  + g(3, '<path d="M260 160 V110 M240 110 H280" class="arc" ' + S + '/><circle cx="260" cy="160" r="9" ' + S + '/>') + g(4, '<circle cx="90" cy="120" r="30" class="arc" ' + S + '/><circle cx="90" cy="120" r="14" ' + S + '/>')
                  + g(5, box(280, 280, 50, 40) + box(210, 290, 50, 30, True)) + g(6, dots((150, 40), (170, 40), (190, 40), (210, 40), (230, 40), (250, 40), (270, 40), (290, 40)))),
}
LABELS = ()


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("iss-m-first", x("Zarya, Unity and Zvezda: the first pieces", "Zarya, Unity y Zvezda: las primeras piezas"),
       x("The station began as a few modules joined in orbit, starting in 1998.", "La estación empezó como unos pocos módulos unidos en órbita, desde 1998."),
       ((x("Zarya goes first", "Zarya va primero"), x("NASA calls Zarya the first element of the station, launched on 20 November 1998. NASA lists Roscosmos as its provider and says it handled early orientation control, communications and power.", "La NASA llama a Zarya el primer elemento de la estación, lanzado el 20 de noviembre de 1998. La NASA lista a Roscosmos como su proveedor y dice que se encargó al principio del control de orientación, las comunicaciones y la energía."), ()),
        (x("Unity joins it", "Unity se une a él"), x("Unity, also called Node 1, was launched on 4 December 1998 and installed on 6 December. NASA lists it as a NASA element and the first U.S. piece, with living and working space.", "Unity, también llamado Nodo 1, se lanzó el 4 de diciembre de 1998 y se instaló el 6 de diciembre. La NASA lo lista como un elemento de la NASA y la primera pieza de Estados Unidos, con espacio para vivir y trabajar."), ()),
        (x("Packed with parts", "Lleno de piezas"), x("NASA says Unity holds over 50,000 mechanical items, 216 lines for fluids and gas and 121 cables. Those cables add up to about six miles of wire.", "La NASA dice que Unity tiene más de 50,000 piezas mecánicas, 216 líneas para fluidos y gas y 121 cables. Esos cables suman unas seis millas de alambre."), ()),
        (x("A first spacewalk", "Una primera caminata espacial"), x("On 7 December 1998, during the STS 88 mission, astronauts Jerry Ross and James Newman connected electrical and data cables between Zarya and Unity. NASA calls it the first station spacewalk.", "El 7 de diciembre de 1998, durante la misión STS 88, los astronautas Jerry Ross y James Newman conectaron cables eléctricos y de datos entre Zarya y Unity. La NASA la llama la primera caminata espacial de la estación."), ()),
        (x("Zvezda, the service module", "Zvezda, el módulo de servicio"), x("Zvezda was launched on 12 July 2000 and installed on 25 July. NASA says it provides living quarters, life support, power distribution, flight control, propulsion and docking ports.", "Zvezda se lanzó el 12 de julio de 2000 y se instaló el 25 de julio. La NASA dice que da alojamiento, soporte vital, distribución de energía, control de vuelo, propulsión y puertos de acoplamiento."), ())),
       ((x("Which piece was launched first, on 20 November 1998?", "¿Qué pieza se lanzó primero, el 20 de noviembre de 1998?"), (x("Zarya", "Zarya"), x("Zvezda", "Zvezda"), x("Destiny", "Destiny")), 0, x("Step 1 says Zarya was the first element.", "El paso 1 dice que Zarya fue el primer elemento.")),
        (x("What did Jerry Ross and James Newman connect on 7 December 1998?", "¿Qué conectaron Jerry Ross y James Newman el 7 de diciembre de 1998?"), (x("Cables between Zarya and Unity", "Cables entre Zarya y Unity"), x("A new solar panel on the Zarya module", "Un panel solar nuevo en el módulo Zarya"), x("A viewing window for the crew cabin", "Una ventana de observación para la cabina de la tripulación")), 0, x("Step 4 describes the cable work.", "El paso 4 describe el trabajo con cables.")),
        (x("About how much wire is in Unity's 121 cables?", "¿Cuánto alambre hay en los 121 cables de Unity, más o menos?"), (x("About six miles", "Unas seis millas"), x("About six feet", "Unos seis pies"), x("About six hundred miles", "Unas seiscientas millas")), 0, x("Step 3 says about six miles of wire.", "El paso 3 dice unas seis millas de alambre."))),
       (ASM, REF, HOME)),
    _l("iss-m-labs", x("Three labs: Destiny, Columbus and Kibo", "Tres laboratorios: Destiny, Columbus y Kibo"),
       x("The United States, Europe and Japan each added a laboratory, so research runs inside and outside.", "Estados Unidos, Europa y Japón añadieron cada uno un laboratorio, así que se investiga por dentro y por fuera."),
       ((x("Destiny", "Destiny"), x("Destiny is the primary U.S. research laboratory. NASA lists its launch on 7 February 2001 and its installation on 10 February 2001.", "Destiny es el laboratorio principal de investigación de Estados Unidos. La NASA lista su lanzamiento el 7 de febrero de 2001 y su instalación el 10 de febrero de 2001."), ()),
        (x("Destiny in numbers", "Destiny en números"), x("NASA's Destiny page gives 28 feet long, 14 feet across and 32,000 pounds. It has 24 equipment racks: 13 for science and 11 for station systems.", "La página de Destiny de la NASA da 28 pies de largo, 14 de diámetro y 32,000 libras. Tiene 24 estantes de equipo: 13 para ciencia y 11 para sistemas de la estación."), ()),
        (x("Columbus", "Columbus"), x("Columbus was launched on 7 February 2008 and installed on 11 February, says NASA's list. ESA calls it its largest single contribution to the station.", "Columbus se lanzó el 7 de febrero de 2008 y se instaló el 11 de febrero, según la lista de la NASA. La ESA lo llama su mayor contribución individual a la estación."), ()),
        (x("Inside Columbus", "Dentro de Columbus"), x("ESA says Columbus has 75 cubic metres of space and ten standard racks: eight along the sidewalls and two overhead. ESA has five payload racks inside it.", "La ESA dice que Columbus tiene 75 metros cúbicos de espacio y diez estantes estándar: ocho en las paredes laterales y dos en el techo. La ESA tiene cinco estantes de carga útil dentro."), ()),
        (x("Kibo's parts", "Las partes de Kibo"), x("Kibo is Japan's lab. JAXA lists six parts: a pressurized module, an exposed facility, two logistics modules, a robotic arm and a communication system. NASA lists a logistics module launched on 11 March 2008 and the main Kibo module on 31 May 2008.", "Kibo es el laboratorio de Japón. La JAXA lista seis partes: un módulo presurizado, una plataforma expuesta, dos módulos de logística, un brazo robótico y un sistema de comunicación. La NASA lista un módulo de logística lanzado el 11 de marzo de 2008 y el módulo principal de Kibo el 31 de mayo de 2008."), ()),
        (x("Open to space", "Abierta al espacio"), x("The Exposed Facility is a platform for experiments in the open environment of space. NASA lists its launch on 15 July 2009. Kibo's robotic arm has two arms, each with six articulating joints.", "La plataforma expuesta es un soporte para experimentos en el entorno abierto del espacio. La NASA lista su lanzamiento el 15 de julio de 2009. El brazo robótico de Kibo tiene dos brazos, cada uno con seis articulaciones."), ())),
       ((x("How many equipment racks does Destiny have, according to NASA?", "¿Cuántos estantes de equipo tiene Destiny, según la NASA?"), (x("24", "24"), x("4", "4"), x("240", "240")), 0, x("Step 2 says 24 racks.", "El paso 2 dice 24 estantes.")),
        (x("How much space does ESA say Columbus has?", "¿Cuánto espacio dice la ESA que tiene Columbus?"), (x("75 cubic metres", "75 metros cúbicos"), x("7 cubic metres", "7 metros cúbicos"), x("750 cubic metres", "750 metros cúbicos")), 0, x("Step 4 gives 75 cubic metres.", "El paso 4 da 75 metros cúbicos.")),
        (x("What is Kibo's Exposed Facility for?", "¿Para qué sirve la plataforma expuesta de Kibo?"), (x("Experiments in the open environment of space", "Experimentos en el entorno abierto del espacio"), x("Sleeping quarters for the crew in orbit", "Dormitorios para la tripulación en órbita"), x("Storing food and trash for the crew", "Guardar comida y basura para la tripulación")), 0, x("Step 6 explains it.", "El paso 6 lo explica."))),
       (DES, ASM, COL, KIBO)),
    _l("iss-m-nodes", x("Nodes, windows and an airlock", "Nodos, ventanas y una esclusa"),
       x("Nodes join the modules together, and the Cupola and the Quest airlock give the crew a view and a door.", "Los nodos unen los módulos, y la Cupola y la esclusa Quest dan a la tripulación una vista y una puerta."),
       ((x("What a node is", "Qué es un nodo"), x("A node is a module that joins other modules together. NASA says three nodes join the modules of the station: Unity, Harmony and Tranquility.", "Un nodo es un módulo que une otros módulos. La NASA dice que tres nodos unen los módulos de la estación: Unity, Harmony y Tranquility."), ()),
        (x("Harmony", "Harmony"), x("Harmony was launched on 23 October 2007 and installed on 26 October. NASA says it gives living and working space, a passageway to the labs and ports for commercial crew and cargo ships. Dragon cargo ships dock to its forward port.", "Harmony se lanzó el 23 de octubre de 2007 y se instaló el 26 de octubre. La NASA dice que da espacio para vivir y trabajar, un pasaje a los laboratorios y puertos para naves comerciales de tripulación y carga. Las naves de carga Dragon se acoplan a su puerto delantero."), ()),
        (x("Tranquility", "Tranquility"), x("Tranquility was launched on 8 February 2010 and installed on 12 February. NASA says it holds life support, a bathroom and exercise gear, and opens to the Cupola, Bishop, BEAM and the PMM.", "Tranquility se lanzó el 8 de febrero de 2010 y se instaló el 12 de febrero. La NASA dice que tiene soporte vital, un baño y equipo de ejercicio, y se abre hacia la Cupola, Bishop, BEAM y el PMM."), ()),
        (x("The Cupola", "La Cupola"), x("The Cupola is an observation module with seven windows: six on the sides and one on top. It was launched on 8 February 2010 on STS 130 and installed on 15 February. ESA gives its size as 1500 millimetres high and 2955 millimetres across.", "La Cupola es un módulo de observación con siete ventanas: seis a los lados y una arriba. Se lanzó el 8 de febrero de 2010 en la STS 130 y se instaló el 15 de febrero. La ESA da su tamaño como 1500 milímetros de alto y 2955 milímetros de ancho."), ()),
        (x("Made in Europe", "Hecha en Europa"), x("ESA says Alenia Spazio of Italy was the prime contractor for the Cupola, and that ESA gave it to NASA in exchange for carrying five external payloads. Crews use it to control the robotic arms and to watch Earth and visiting vehicles.", "La ESA dice que Alenia Spazio, de Italia, fue la contratista principal de la Cupola, y que la ESA se la dio a la NASA a cambio de llevar cinco cargas externas. Las tripulaciones la usan para controlar los brazos robóticos y mirar la Tierra y las naves que llegan."), ()),
        (x("The Quest airlock", "La esclusa Quest"), x("Quest was launched on 12 July 2001 and installed on 15 July. NASA lists two compartments, an equipment lock and a crew lock, for spacesuit upkeep and for leaving and entering on a spacewalk. The first walk from Quest was on 20 July 2001.", "Quest se lanzó el 12 de julio de 2001 y se instaló el 15 de julio. La NASA lista dos compartimentos, una esclusa de equipo y una de tripulación, para el mantenimiento de los trajes y para salir y entrar en una caminata espacial. La primera caminata desde Quest fue el 20 de julio de 2001."), ())),
       ((x("How many windows does the Cupola have?", "¿Cuántas ventanas tiene la Cupola?"), (x("Seven", "Siete"), x("Two", "Dos"), x("Seventy", "Setenta")), 0, x("Step 4 says six on the sides and one on top.", "El paso 4 dice seis a los lados y una arriba.")),
        (x("Where do Dragon cargo ships dock, according to NASA?", "¿Dónde se acoplan las naves de carga Dragon, según la NASA?"), (x("Harmony's forward port", "El puerto delantero de Harmony"), x("The Cupola's window ring", "El anillo de ventanas de la Cupola"), x("The Quest airlock hatch", "La escotilla de la esclusa Quest")), 0, x("Step 2 names Harmony's forward port.", "El paso 2 nombra el puerto delantero de Harmony.")),
        (x("What is the Quest airlock used for?", "¿Para qué se usa la esclusa Quest?"), (x("Spacesuit upkeep and spacewalk exits and entries", "El mantenimiento de trajes y la salida y entrada de caminatas espaciales"), x("Growing plants and vegetables for the crew", "Cultivar plantas y verduras para la tripulación"), x("Cooking and heating hot meals for the whole crew", "Cocinar y calentar comidas para toda la tripulación")), 0, x("Step 6 describes its two compartments and their jobs.", "El paso 6 describe sus dos compartimentos y su trabajo."))),
       (ASM, REF, HOME, CUP)),
    _l("iss-m-russia", x("The Russian segment: ports and labs", "El segmento ruso: puertos y laboratorios"),
       x("Several small Russian modules add docking ports, an airlock and lab space.", "Varios módulos rusos pequeños añaden puertos de acoplamiento, una esclusa y espacio de laboratorio."),
       ((x("Poisk: a port and a door", "Poisk: un puerto y una puerta"), x("Poisk was launched on 10 November 2009 and installed on 12 November. NASA lists it as a docking port, an airlock for staging spacewalks and extra science space.", "Poisk se lanzó el 10 de noviembre de 2009 y se instaló el 12 de noviembre. La NASA lo lista como un puerto de acoplamiento, una esclusa para preparar caminatas espaciales y espacio científico extra."), ()),
        (x("Rassvet", "Rassvet"), x("Rassvet was launched on 14 May 2010 and installed on 18 May. NASA lists it for cargo storage, payload work and as a docking port.", "Rassvet se lanzó el 14 de mayo de 2010 y se instaló el 18 de mayo. La NASA lo lista para guardar carga, trabajar con cargas útiles y como puerto de acoplamiento."), ()),
        (x("Pirs", "Pirs"), x("Pirs was launched on 14 September 2001 and installed on 16 September. NASA lists it as an airlock and a docking place for Soyuz and Progress ships. It was detached in July 2021.", "Pirs se lanzó el 14 de septiembre de 2001 y se instaló el 16 de septiembre. La NASA lo lista como una esclusa y un lugar de acoplamiento para las naves Soyuz y Progress. Se separó en julio de 2021."), ()),
        (x("Nauka", "Nauka"), x("Nauka, the Multipurpose Laboratory Module, was launched on 21 July 2021 and installed on 29 July. NASA lists it at 43 feet long and 23 tons, a new science facility for the Russian segment. A NASA photo shows it docked to Zvezda's Earth facing port.", "Nauka, el Módulo de Laboratorio Multipropósito, se lanzó el 21 de julio de 2021 y se instaló el 29 de julio. La NASA lo lista con 43 pies de largo y 23 toneladas, una nueva instalación científica del segmento ruso. Una foto de la NASA lo muestra acoplado al puerto de Zvezda que mira a la Tierra."), ()),
        (x("Prichal", "Prichal"), x("Prichal was launched on 24 November 2021 and installed on 26 November. NASA says it has five docking ports and can pass fuel to Nauka. NASA's facts page calls it the most recent module.", "Prichal se lanzó el 24 de noviembre de 2021 y se instaló el 26 de noviembre. La NASA dice que tiene cinco puertos de acoplamiento y puede pasar combustible a Nauka. La página de datos de la NASA lo llama el módulo más reciente."), ())),
       ((x("Which module docked to Zvezda's Earth facing port in July 2021?", "¿Qué módulo se acopló al puerto de Zvezda que mira a la Tierra en julio de 2021?"), (x("Nauka", "Nauka"), x("Rassvet", "Rassvet"), x("Prichal", "Prichal")), 0, x("Step 4 says Nauka.", "El paso 4 dice Nauka.")),
        (x("How many docking ports does Prichal have?", "¿Cuántos puertos de acoplamiento tiene Prichal?"), (x("Five", "Cinco"), x("One", "Uno"), x("Twelve", "Doce")), 0, x("Step 5 says five.", "El paso 5 dice cinco.")),
        (x("What does NASA say Poisk can stage?", "¿Qué dice la NASA que se puede preparar en Poisk?"), (x("Spacewalks", "Caminatas espaciales"), x("Rocket launches", "Lanzamientos de cohetes"), x("Movie nights", "Noches de cine")), 0, x("Step 1 lists an airlock for staging spacewalks.", "El paso 1 lista una esclusa para preparar caminatas espaciales."))),
       (ASM, FACTS, NAUKA)),
    _l("iss-m-truss", x("The truss and the solar arrays", "La armadura y los paneles solares"),
       x("A long frame of beams carries the solar arrays, and it grew one piece at a time.", "Un marco largo de vigas lleva los paneles solares, y creció una pieza a la vez."),
       ((x("The backbone", "La columna vertebral"), x("A truss is a frame of joined beams. NASA says the station's truss is 310 feet (94 metres) long, 11 segments plus a separate Z1 truss. NASA says its segments are attachment points for arrays, radiators and experiments.", "Una armadura es un marco de vigas unidas. La NASA dice que la armadura de la estación mide 310 pies (94 metros) de largo, con 11 segmentos más una armadura Z1 aparte. La NASA dice que sus segmentos son puntos de unión para paneles, radiadores y experimentos."), ()),
        (x("The first pieces", "Las primeras piezas"), x("NASA lists the Z1 truss launched on 11 October 2000 and installed on 14 October. The P6 truss and its solar arrays launched on 30 November 2000 and were installed on 2 December.", "La NASA lista la armadura Z1 lanzada el 11 de octubre de 2000 e instalada el 14 de octubre. La armadura P6 y sus paneles solares se lanzaron el 30 de noviembre de 2000 y se instalaron el 2 de diciembre."), ()),
        (x("The middle", "El centro"), x("The S0 truss, which NASA says sits on Unity, launched on 8 April 2002. The S1 truss followed on 7 October 2002 and the P1 truss on 23 November 2002.", "La armadura S0, que según la NASA descansa sobre Unity, se lanzó el 8 de abril de 2002. La armadura S1 siguió el 7 de octubre de 2002 y la P1 el 23 de noviembre de 2002."), ()),
        (x("Growing outward", "Creciendo hacia afuera"), x("The P3 and P4 truss launched on 9 September 2006 and the S3 and S4 on 8 June 2007, each with solar arrays. The S6 truss launched on 15 March 2009, and NASA says it completed the truss structure.", "Las armaduras P3 y P4 se lanzaron el 9 de septiembre de 2006 y la S3 y S4 el 8 de junio de 2007, cada una con paneles solares. La armadura S6 se lanzó el 15 de marzo de 2009, y la NASA dice que completó la estructura de armaduras."), ()),
        (x("Power from the Sun", "Energía del Sol"), x("NASA says eight solar arrays give the station 75 to 90 kilowatts. Its reference page says the arrays cover 2,247 square metres (24,187 square feet).", "La NASA dice que ocho paneles solares dan a la estación de 75 a 90 kilovatios. Su página de referencia dice que los paneles cubren 2,247 metros cuadrados (24,187 pies cuadrados)."), ()),
        (x("Roll out arrays", "Paneles enrollables"), x("A roll out solar array unrolls from a tube. NASA says these new arrays add to the eight main ones, and lists each at over 20 kilowatts. The 2B and 4B pair launched on 3 June 2021.", "Un panel solar enrollable se despliega desde un tubo. La NASA dice que estos paneles nuevos se suman a los ocho principales, y los lista con más de 20 kilovatios cada uno. El par 2B y 4B se lanzó el 3 de junio de 2021."), ())),
       ((x("How long is the station's truss, according to NASA?", "¿Qué largo tiene la armadura de la estación, según la NASA?"), (x("310 feet (94 metres)", "310 pies (94 metros)"), x("31 feet (9.4 metres)", "31 pies (9.4 metros)"), x("3,100 feet (940 metres)", "3,100 pies (940 metros)")), 0, x("Step 1 gives 310 feet.", "El paso 1 da 310 pies.")),
        (x("Which piece launched on 15 March 2009 and completed the truss?", "¿Qué pieza se lanzó el 15 de marzo de 2009 y completó la armadura?"), (x("S6", "S6"), x("Z1", "Z1"), x("P6", "P6")), 0, x("Step 4 says S6.", "El paso 4 dice S6.")),
        (x("How many main solar arrays does NASA say the station has?", "¿Cuántos paneles solares principales dice la NASA que tiene la estación?"), (x("Eight", "Ocho"), x("Two", "Dos"), x("Eighteen", "Dieciocho")), 0, x("Step 5 says eight.", "El paso 5 dice ocho."))),
       (ASM, FACTS, REF)),
    _l("iss-m-arm", x("Robot arms and newer add ons", "Brazos robóticos y añadidos recientes"),
       x("Robot arms build and repair the station, and newer pieces test new ideas.", "Los brazos robóticos construyen y reparan la estación, y las piezas nuevas prueban ideas nuevas."),
       ((x("Canadarm2", "Canadarm2"), x("Canadarm2 is the station's big robot arm. The Canadian Space Agency says MDA of Brampton, Ontario built it and that it is 17 metres long. NASA lists its launch on 19 April 2001 and installation on 21 April.", "Canadarm2 es el gran brazo robótico de la estación. La Agencia Espacial Canadiense dice que lo construyó MDA, de Brampton, Ontario, y que mide 17 metros de largo. La NASA lista su lanzamiento el 19 de abril de 2001 y su instalación el 21 de abril."), ()),
        (x("What it does", "Qué hace"), x("NASA lists Canadarm2 for assembly, moving spacewalkers and capturing and installing cargo vehicles. The Canadian Space Agency says it can move loads of up to 116,000 kilograms.", "La NASA lista a Canadarm2 para el ensamblaje, mover a quienes caminan en el espacio y capturar e instalar naves de carga. La Agencia Espacial Canadiense dice que puede mover cargas de hasta 116,000 kilogramos."), ()),
        (x("Dextre and the base", "Dextre y la base"), x("Dextre, a robot with two small arms, launched on 11 March 2008 for maintenance such as swapping batteries and cameras. The Mobile Base System, a work platform that carries Canadarm2 and Dextre along the trusses, was installed on 10 June 2002.", "Dextre, un robot con dos brazos pequeños, se lanzó el 11 de marzo de 2008 para mantenimiento, como cambiar baterías y cámaras. El Sistema de Base Móvil, una plataforma de trabajo que lleva a Canadarm2 y a Dextre por las armaduras, se instaló el 10 de junio de 2002."), ()),
        (x("BEAM, a room that inflates", "BEAM, un cuarto que se infla"), x("BEAM launched on 8 April 2016 and was installed on Tranquility on 16 April. It expanded on 28 May with over seven hours and 25 short bursts of air. NASA says it has 565 cubic feet of living space and calls it an expandable habitat technology demonstration.", "BEAM se lanzó el 8 de abril de 2016 y se instaló en Tranquility el 16 de abril. Se expandió el 28 de mayo con más de siete horas y 25 ráfagas cortas de aire. La NASA dice que tiene 565 pies cúbicos de espacio habitable y lo llama una demostración tecnológica de hábitat expandible."), ()),
        (x("Bishop and Leonardo", "Bishop y Leonardo"), x("NASA lists the Bishop Airlock from NanoRacks, launched on 6 December 2020, for outside research, releasing satellites and passing tools. The Permanent Multipurpose Module launched on 24 February 2011 and is used for cargo storage and science.", "La NASA lista la esclusa Bishop de NanoRacks, lanzada el 6 de diciembre de 2020, para investigación exterior, soltar satélites y pasar herramientas. El Módulo Permanente Multipropósito se lanzó el 24 de febrero de 2011 y se usa para guardar carga y hacer ciencia."), ()),
        (x("Eight ships at once", "Ocho naves a la vez"), x("NASA says eight spaceships can be connected to the station at once. The whole station is 356 feet (109 metres) end to end and weighs 925,335 pounds (419,725 kilograms).", "La NASA dice que ocho naves pueden estar conectadas a la estación a la vez. La estación completa mide 356 pies (109 metros) de punta a punta y pesa 925,335 libras (419,725 kilogramos)."), ())),
       ((x("How long is Canadarm2, according to the Canadian Space Agency?", "¿Qué largo tiene Canadarm2, según la Agencia Espacial Canadiense?"), (x("17 metres", "17 metros"), x("1.7 metres", "1.7 metros"), x("170 metres", "170 metros")), 0, x("Step 1 gives 17 metres.", "El paso 1 da 17 metros.")),
        (x("What was BEAM built to test?", "¿Qué se construyó BEAM para probar?"), (x("An expandable habitat", "Un hábitat expandible"), x("A new kind of rocket engine", "Un nuevo tipo de motor de cohete"), x("A large solar sail panel", "Un panel grande de vela solar")), 0, x("Step 4 calls it an expandable habitat technology demonstration.", "El paso 4 lo llama una demostración tecnológica de hábitat expandible.")),
        (x("How many spaceships can connect to the station at once?", "¿Cuántas naves pueden conectarse a la estación a la vez?"), (x("Eight", "Ocho"), x("Two", "Dos"), x("Twenty", "Veinte")), 0, x("Step 6 says eight.", "El paso 6 dice ocho."))),
       (CSA, ASM, BEAM, FACTS)),
)

# (term, lesson slug, step index from 0, Spanish name): each is defined in its own words by that step
GLOSSARY = (
    ("Node", "iss-m-nodes", 0, "Nodo"),
    ("Cupola", "iss-m-nodes", 3, "Cupola"),
    ("Truss", "iss-m-truss", 0, "Armadura"),
    ("Roll out solar array", "iss-m-truss", 5, "Panel solar enrollable"),
    ("Canadarm2", "iss-m-arm", 0, "Canadarm2"),
)

ES["The International Space Station's parts and modules"] = "Las partes y los módulos de la Estación Espacial Internacional"
ES["The modules and segments one by one: who provided each, when it arrived and how the truss, arrays, robot arms and ports fit together, in the words of NASA, ESA, JAXA and the CSA."] = "Los módulos y segmentos uno por uno: quién aportó cada uno, cuándo llegó y cómo encajan la armadura, los paneles, los brazos robóticos y los puertos, con las palabras de la NASA, la ESA, la JAXA y la CSA."
ES["Written in our own words and checked against these pages on December 16, 2026."] = "Escrito con nuestras propias palabras y revisado con estas páginas el 16 de diciembre de 2026."
UI_ES = {"The International Space Station's parts and modules": "Las partes y los módulos de la Estación Espacial Internacional"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "The International Space Station's parts and modules lessons (academy_issparts.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-issparts.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
