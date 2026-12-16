"""Astro Academy, topic 20: Space agencies of the world (/academy/<slug>/, Spanish from es_site.py). Four lessons of 6 short steps, a three question quiz and a badge
kept only in this browser. Every fact is from a page named under Sources and read on 14 December 2026 (docs/research_agencies.json): NASA, ESA, ISRO, the Canadian Space
Agency, ULA and Arianespace. Gaps left out on purpose: JAXA (403), CNSA (connection reset), Roscosmos (did not resolve), SpaceX, Blue Origin and Rocket Lab (no facts could be
read), so for those the lessons only say that Radar has a provider page that links the official site where one was checked; no founding years for ISRO, the CSA, ULA or
Arianespace, no ISS size or speed, no Canadarm2 or Canadarm3, and no JAXA role in Artemis. Our own words; no hyphens in copy.
x(english, spanish) keeps its Spanish; the Spanish file is made from ES (`python3 academy_agencies.py --es`)."""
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
NASA = src("NASA: About NASA", "NASA: Acerca de la NASA", "https://www.nasa.gov/about/")
KSC = src("NASA: Kennedy Space Center", "NASA: Centro Espacial Kennedy", "https://www.nasa.gov/kennedy/")
ACC = src("NASA: Artemis Accords", "NASA: Acuerdos Artemis", "https://www.nasa.gov/artemis-accords/")
ISS = src("NASA: International Space Station", "NASA: Estación Espacial Internacional", "https://www.nasa.gov/international-space-station/")
ISSR = src("NASA: ISS research and technology", "NASA: investigación y tecnología en la ISS", "https://www.nasa.gov/international-space-station/space-station-research-and-technology/")
ART = src("NASA: Artemis", "NASA: Artemis", "https://www.nasa.gov/humans-in-space/artemis/")
EF = src("ESA: ESA facts", "ESA: datos de la ESA", "https://www.esa.int/About_Us/Corporate_news/ESA_facts")
EH = src("ESA: ESA history", "ESA: historia de la ESA", "https://www.esa.int/About_Us/ESA_history")
EKS = src("ESA: Europe's Spaceport", "ESA: el puerto espacial de Europa", "https://www.esa.int/Enabling_Support/Space_Transportation/Europe_s_Spaceport")
ESM = src("ESA: European Service Module", "ESA: Módulo de Servicio Europeo", "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/Orion/European_Service_Module")
ISRO = src("ISRO: home page", "ISRO: página principal", "https://www.isro.gov.in/")
CSA = src("Canadian Space Agency: home page", "Agencia Espacial Canadiense: página principal", "https://www.asc-csa.gc.ca/eng/")
CARM = src("Canadian Space Agency: Canadarm", "Agencia Espacial Canadiense: Canadarm", "https://www.asc-csa.gc.ca/eng/canadarm/")
ULA = src("ULA: About ULA", "ULA: acerca de ULA", "https://www.ulalaunch.com/about")
VUL = src("ULA: Vulcan", "ULA: Vulcan", "https://www.ulalaunch.com/rockets/vulcan")
ARI = src("Arianespace: home page", "Arianespace: página principal", "https://www.arianespace.com/")

DIAGRAMS = {
    "agency-who": ('<g data-from="1"><circle cx="70" cy="90" r="24" ' + S + '/></g><g data-from="2"><circle cx="150" cy="90" r="24" ' + S + '/><path d="M70 114 V150 M150 114 V150" class="arc" ' + S + '/></g>'
                   '<g data-from="3"><circle cx="230" cy="90" r="24" class="arc" ' + S + '/><path d="M230 114 V150" class="arc" ' + S + '/></g><g data-from="4"><path d="M50 150 H250" ' + S + '/><circle cx="150" cy="200" r="8" class="dot"/></g>'
                   '<g data-from="5"><circle cx="90" cy="250" r="14" ' + S + '/></g><g data-from="6"><circle cx="210" cy="250" r="14" ' + S + '/><path d="M104 250 H196" class="arc dash" ' + S + '/></g>'),
    "agency-fly": ('<g data-from="1"><rect x="60" y="150" width="26" height="130" rx="6" ' + S + '/></g><g data-from="2"><rect x="120" y="120" width="26" height="160" rx="6" ' + S + '/></g>'
                   '<g data-from="3"><rect x="180" y="90" width="26" height="190" rx="6" ' + S + '/><path d="M170 280 H216" class="arc" ' + S + '/></g><g data-from="4"><rect x="240" y="110" width="26" height="170" rx="6" ' + S + '/></g>'
                   '<g data-from="5"><path d="M40 300 H290" ' + S + '/></g><g data-from="6"><circle cx="165" cy="60" r="8" class="dot"/><path d="M165 68 V84" class="arc" ' + S + '/></g>'),
    "agency-sites": ('<circle cx="160" cy="200" r="90" ' + S + '/><g data-from="1"><circle cx="120" cy="120" r="7" class="dot"/></g><g data-from="2"><path d="M70 200 H250" class="arc dash" ' + S + '/></g>'
                     '<g data-from="3"><circle cx="190" cy="210" r="7" class="dot"/></g><g data-from="4"><path d="M190 210 V250" class="arc" ' + S + '/><path d="M170 230 H210" class="arc" ' + S + '/></g>'
                     '<g data-from="5"><circle cx="230" cy="150" r="7" class="dot"/></g><g data-from="6"><circle cx="90" cy="160" r="7" class="dot"/></g>'),
    "agency-together": ('<g data-from="1"><circle cx="160" cy="190" r="26" ' + S + '/><circle cx="160" cy="190" r="50" class="arc dash" ' + S + '/></g><g data-from="2"><circle cx="70" cy="90" r="10" class="dot"/><circle cx="160" cy="70" r="10" class="dot"/><circle cx="250" cy="90" r="10" class="dot"/></g>'
                        '<g data-from="3"><path d="M70 100 L150 180 M160 80 V160 M250 100 L170 180" class="arc" ' + S + '/></g><g data-from="4"><rect x="90" y="270" width="140" height="22" rx="6" ' + S + '/></g>'
                        '<g data-from="5"><path d="M60 320 H110 M210 320 H260" ' + S + '/><circle cx="160" cy="320" r="8" class="dot"/></g><g data-from="6"><path d="M270 180 H300 M286 166 l14 14 l-14 14" class="arc" ' + S + '/></g>'),
}
LABELS = ()

GLOSSARY = (
    ("space agency", "agency-who", 0, "agencia espacial"),
    ("intergovernmental organization", "agency-who", 3, "organización intergubernamental"),
    ("spaceport", "agency-sites", 0, "puerto espacial"),
    ("International Partners", "agency-together", 0, "socios internacionales"),
    ("Artemis Accords", "agency-together", 2, "Acuerdos Artemis"),
)


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("agency-who", x("Who runs space, from NASA to ISRO", "Quién maneja el espacio, de la NASA a la ISRO"),
       x("A space agency is a group that plans and runs missions, and each one has its own story.", "Una agencia espacial es un grupo que planea y dirige misiones, y cada una tiene su propia historia."),
       ((x("What an agency is", "Qué es una agencia"), x("A space agency is an organization that plans and runs missions beyond Earth. NASA is the United States one, and it began operations on October 1, 1958.", "Una agencia espacial es una organización que planea y dirige misiones más allá de la Tierra. La NASA es la de Estados Unidos, y comenzó a operar el 1 de octubre de 1958."), ()),
        (x("NASA's job", "El trabajo de la NASA"), x("NASA says it explores the unknown in air and space, innovates for the benefit of humanity and inspires the world through discovery.", "La NASA dice que explora lo desconocido en el aire y el espacio, innova en beneficio de la humanidad e inspira al mundo con sus descubrimientos."), ()),
        (x("Many places", "Muchos lugares"), x("NASA lists 20 centers and facilities. They include Johnson in Houston, Marshall in Huntsville, the Jet Propulsion Laboratory in Pasadena and Wallops in Virginia.", "La NASA enumera 20 centros e instalaciones. Entre ellos están Johnson en Houston, Marshall en Huntsville, el Laboratorio de Propulsión a Chorro en Pasadena y Wallops en Virginia."), ()),
        (x("ESA, Europe's agency", "La ESA, la agencia de Europa"), x("ESA is an intergovernmental organization, which means it is run by many countries together. It has had that status since 1975, and its headquarters are in Paris.", "La ESA es una organización intergubernamental, lo que significa que la dirigen muchos países juntos. Tiene ese estatus desde 1975 y su sede está en París."), ()),
        (x("ESA's members", "Los miembros de la ESA"), x("ESA has 23 Member States, and four more countries are Associate Members. Its 2025 budget was 7.68 billion euros.", "La ESA tiene 23 Estados miembros, y otros cuatro países son miembros asociados. Su presupuesto de 2025 fue de 7,680 millones de euros."), ()),
        (x("Canada and India", "Canadá e India"), x("The Canadian Space Agency says it promotes the peaceful use of space. India's ISRO uses the Satish Dhawan Space Centre at Sriharikota and names the PSLV, GSLV and LVM3 rockets.", "La Agencia Espacial Canadiense dice que promueve el uso pacífico del espacio. La ISRO de India usa el Centro Espacial Satish Dhawan en Sriharikota y nombra los cohetes PSLV, GSLV y LVM3."), ())),
       ((x("When did NASA begin operations?", "¿Cuándo comenzó a operar la NASA?"), (x("October 1, 1958", "El 1 de octubre de 1958"), x("May 30, 1975", "El 30 de mayo de 1975"), x("July 1, 1962", "El 1 de julio de 1962")), 0, x("The lesson gives October 1, 1958 for NASA.", "La lección da el 1 de octubre de 1958 para la NASA.")),
        (x("Where are ESA's headquarters?", "¿Dónde está la sede de la ESA?"), (x("Houston", "Houston"), x("Paris", "París"), x("Sriharikota", "Sriharikota")), 1, x("The lesson says ESA's headquarters are in Paris.", "La lección dice que la sede de la ESA está en París.")),
        (x("How many Member States does ESA have?", "¿Cuántos Estados miembros tiene la ESA?"), (x("7", "7"), x("10", "10"), x("23", "23")), 2, x("ESA has 23 Member States, plus four Associate Members.", "La ESA tiene 23 Estados miembros, más cuatro miembros asociados."))),
       (NASA, EF, CSA, ISRO)),
    _l("agency-fly", x("Rocket companies and what they fly", "Empresas de cohetes y qué vuelan"),
       x("Agencies pick rockets from many makers, and Radar has a page for each launch provider.", "Las agencias eligen cohetes de muchos fabricantes, y Radar tiene una página para cada proveedor de lanzamientos."),
       ((x("NASA's big rocket", "El gran cohete de la NASA"), x("NASA describes SLS as the only rocket that can send Orion, its crew and cargo straight to the Moon in one launch.", "La NASA describe al SLS como el único cohete que puede enviar a Orion, su tripulación y su carga directo a la Luna en un solo lanzamiento."), ()),
        (x("A company in two places", "Una empresa en dos lugares"), x("ULA flies from Cape Canaveral in Florida and Vandenberg in California. It flies Atlas V and the Vulcan family.", "ULA vuela desde Cabo Cañaveral en Florida y Vandenberg en California. Vuela el Atlas V y la familia Vulcan."), ()),
        (x("A long streak", "Una larga racha"), x("ULA says it has made more than 150 launches in a row since 2006. It says about 2,700 people work there.", "ULA dice que ha hecho más de 150 lanzamientos seguidos desde 2006. Dice que allí trabajan unas 2,700 personas."), ()),
        (x("Vulcan's load", "La carga del Vulcan"), x("ULA says Vulcan can carry 25,800 kilograms to low Earth orbit, the orbit the ISS flies in. It uses six solid boosters and a fairing 5.4 meters wide.", "ULA dice que el Vulcan puede llevar 25,800 kilogramos a órbita terrestre baja, la órbita en la que vuela la ISS. Usa seis propulsores sólidos y una cofia de 5.4 metros de ancho."), ()),
        (x("Europe's rocket", "El cohete de Europa"), x("Arianespace names Ariane 6 as its new heavy launcher. It says it has served customers for over 40 years and that Ariane 6 weighs 862 tonnes at liftoff.", "Arianespace nombra al Ariane 6 como su nuevo lanzador pesado. Dice que atiende a clientes desde hace más de 40 años y que el Ariane 6 pesa 862 toneladas al despegar."), ()),
        (x("More providers on Radar", "Más proveedores en Radar"), x("Astro Radar also has pages for providers such as SpaceX, Blue Origin, Rocket Lab, JAXA, CNSA and Roscosmos. Each page links the official site where Radar could check one.", "Astro Radar también tiene páginas de proveedores como SpaceX, Blue Origin, Rocket Lab, JAXA, CNSA y Roscosmos. Cada página enlaza el sitio oficial donde Radar pudo comprobar uno."), ())),
       ((x("Which rocket does NASA describe as the only one that can send Orion straight to the Moon?", "¿Qué cohete describe la NASA como el único que puede enviar a Orion directo a la Luna?"), (x("Vulcan", "Vulcan"), x("SLS", "SLS"), x("Ariane 6", "Ariane 6")), 1, x("The lesson says NASA describes SLS that way.", "La lección dice que la NASA describe así al SLS.")),
        (x("From which two places does ULA fly?", "¿Desde qué dos lugares vuela ULA?"), (x("Florida and California", "Florida y California"), x("Texas and Virginia", "Texas y Virginia"), x("Paris and Kourou", "París y Kourou")), 0, x("The lesson says Cape Canaveral in Florida and Vandenberg in California.", "La lección dice Cabo Cañaveral en Florida y Vandenberg en California.")),
        (x("What does Arianespace call Ariane 6?", "¿Cómo llama Arianespace al Ariane 6?"), (x("Its new heavy launcher", "Su nuevo lanzador pesado"), x("Its first rocket", "Su primer cohete"), x("Its crew capsule", "Su cápsula de tripulación")), 0, x("The lesson says it names Ariane 6 as its new heavy launcher.", "La lección dice que nombra al Ariane 6 como su nuevo lanzador pesado."))),
       (ART, ULA, VUL, ARI)),
    _l("agency-sites", x("Spaceports, where rockets leave Earth", "Puertos espaciales, de donde salen los cohetes"),
       x("A spaceport is a launch site, and where it sits changes what a rocket can do.", "Un puerto espacial es un sitio de lanzamiento, y dónde está cambia lo que un cohete puede hacer."),
       ((x("What a spaceport is", "Qué es un puerto espacial"), x("A spaceport is a place built for launching rockets, with pads and ground facilities. Florida's Kennedy Space Center, founded on July 1, 1962, is NASA's primary launch site.", "Un puerto espacial es un lugar hecho para lanzar cohetes, con plataformas e instalaciones en tierra. El Centro Espacial Kennedy de Florida, fundado el 1 de julio de 1962, es el principal sitio de lanzamiento de la NASA."), ()),
        (x("Kennedy and its neighbor", "Kennedy y su vecino"), x("Kennedy works next to Cape Canaveral Space Force Station. NASA says Kennedy supports more space missions than any other launch complex on the planet.", "Kennedy trabaja junto a la Estación de la Fuerza Espacial en Cabo Cañaveral. La NASA dice que Kennedy apoya más misiones espaciales que cualquier otro complejo de lanzamiento del planeta."), ()),
        (x("Europe's spaceport", "El puerto espacial de Europa"), x("Europe's Spaceport is at Kourou in French Guiana, just over 500 kilometers north of the equator.", "El puerto espacial de Europa está en Kourou, en la Guayana Francesa, a poco más de 500 kilómetros al norte del ecuador."), ()),
        (x("Why near the equator", "Por qué cerca del ecuador"), x("France chose Kourou in 1964. Near the equator, rockets gain about 460 meters per second from Earth's spin, and the ocean to the east means launches fly over no land.", "Francia eligió Kourou en 1964. Cerca del ecuador, los cohetes ganan unos 460 metros por segundo por el giro de la Tierra, y el océano al este hace que los lanzamientos no pasen sobre tierra."), ()),
        (x("A busy site", "Un sitio activo"), x("More than 300 launches have flown from Kourou since 1979. Soyuz first launched there in 2011, Vega C in 2022 and Ariane 6 in 2024. ESA pays two thirds of the spaceport's yearly budget.", "Desde 1979 han volado más de 300 lanzamientos desde Kourou. El Soyuz despegó allí por primera vez en 2011, el Vega C en 2022 y el Ariane 6 en 2024. La ESA paga dos tercios del presupuesto anual del puerto espacial."), ()),
        (x("India's spaceport", "El puerto espacial de India"), x("ISRO's launch site is the Satish Dhawan Space Centre at Sriharikota, which its page calls the Space Port of India. On Radar you can open a page for each launch pad.", "El sitio de lanzamiento de la ISRO es el Centro Espacial Satish Dhawan en Sriharikota, que su página llama el Puerto Espacial de India. En Radar puedes abrir una página para cada plataforma de lanzamiento."), ())),
       ((x("Which is NASA's primary launch site?", "¿Cuál es el principal sitio de lanzamiento de la NASA?"), (x("Kourou in French Guiana", "Kourou, en la Guayana Francesa"), x("Kennedy Space Center", "El Centro Espacial Kennedy"), x("Sriharikota in India", "Sriharikota, en la India")), 1, x("The lesson calls Kennedy NASA's primary launch site.", "La lección llama a Kennedy el principal sitio de lanzamiento de la NASA.")),
        (x("About how much speed do rockets gain near the equator from Earth's spin?", "¿Cuánta velocidad ganan los cohetes cerca del ecuador por el giro de la Tierra?"), (x("About 460 meters per second", "Unos 460 metros por segundo"), x("About 46 meters per second", "Unos 46 metros por segundo"), x("None, Earth's spin gives no boost", "Ninguna, el giro de la Tierra no da impulso")), 0, x("The lesson says about 460 meters per second.", "La lección dice unos 460 metros por segundo.")),
        (x("Where is Europe's Spaceport?", "¿Dónde está el puerto espacial de Europa?"), (x("Kourou in French Guiana", "Kourou, en la Guayana Francesa"), x("Paris", "París"), x("Houston", "Houston")), 0, x("The lesson says Kourou in French Guiana.", "La lección dice Kourou, en la Guayana Francesa."))),
       (KSC, EKS, ISRO, ULA)),
    _l("agency-together", x("Working side by side in space", "Trabajar codo a codo en el espacio"),
       x("Big space projects are built by many countries, from the ISS to the Moon.", "Los grandes proyectos espaciales los construyen muchos países, de la ISS a la Luna."),
       ((x("The station's partners", "Los socios de la estación"), x("The International Partners are the agencies that share the ISS: the United States, Russia, Europe, Japan and Canada. Over 280 people from 26 countries have visited.", "Los socios internacionales son las agencias que comparten la ISS: Estados Unidos, Rusia, Europa, Japón y Canadá. Más de 280 personas de 26 países la han visitado."), ()),
        (x("Always occupied", "Siempre ocupada"), x("The first piece of the ISS launched in 1998. On November 2, 2025 it marked 25 years of continuous human presence, orbiting more than 320 kilometers above Earth.", "La primera pieza de la ISS se lanzó en 1998. El 2 de noviembre de 2025 cumplió 25 años de presencia humana continua, en órbita a más de 320 kilómetros sobre la Tierra."), ()),
        (x("Rules for the Moon", "Reglas para la Luna"), x("The Artemis Accords are shared principles for exploring space and the Moon in peace. NASA and the US State Department set them up in 2020 with seven other nations, and Kazakhstan became the 79th to sign on December 13, 2026.", "Los Acuerdos Artemis son principios compartidos para explorar el espacio y la Luna en paz. La NASA y el Departamento de Estado de EE. UU. los crearon en 2020 con otras siete naciones, y Kazajistán fue el 79.º en firmar el 13 de diciembre de 2026."), ()),
        (x("What the Accords cover", "Qué cubren los Acuerdos"), x("They include peaceful purposes, openness, emergency help, registering space objects, sharing science data and caring for orbital debris.", "Incluyen fines pacíficos, transparencia, ayuda en emergencias, registrar objetos espaciales, compartir datos científicos y cuidar los desechos orbitales."), ()),
        (x("Europe and Canada fly to the Moon", "Europa y Canadá vuelan a la Luna"), x("Canadian astronaut Jeremy Hansen flew on Artemis II. ESA builds Orion's European Service Module, with Airbus as main contractor, and ESA astronaut Luca Parmitano is assigned to Artemis III.", "El astronauta canadiense Jeremy Hansen voló en Artemis II. La ESA construye el Módulo de Servicio Europeo de Orion, con Airbus como contratista principal, y el astronauta de la ESA Luca Parmitano está asignado a Artemis III."), ()),
        (x("Tools and teammates", "Herramientas y compañeros"), x("The first Canadarm flew from 1981 until it was decommissioned in 2011. ISRO is preparing a Moon mission with JAXA, and one of its rockets put ESA's PROBA 3 satellites in orbit in 2024.", "El primer Canadarm voló desde 1981 hasta que fue dado de baja en 2011. La ISRO prepara una misión lunar con la JAXA, y uno de sus cohetes puso en órbita los satélites PROBA 3 de la ESA en 2024."), ())),
       ((x("Which countries or regions are ISS International Partners?", "¿Qué países o regiones son socios internacionales de la ISS?"), (x("United States, Russia, Europe, Japan and Canada", "Estados Unidos, Rusia, Europa, Japón y Canadá"), x("Only the United States", "Solo Estados Unidos"), x("Only Europe and India", "Solo Europa e India")), 0, x("The lesson lists those five.", "La lección menciona esos cinco.")),
        (x("Who flew on Artemis II from the Canadian Space Agency?", "¿Quién voló en Artemis II por la Agencia Espacial Canadiense?"), (x("Luca Parmitano", "Luca Parmitano"), x("Jeremy Hansen", "Jeremy Hansen"), x("Victor Glover", "Victor Glover")), 1, x("The lesson says Jeremy Hansen flew on Artemis II.", "La lección dice que Jeremy Hansen voló en Artemis II.")),
        (x("What are the Artemis Accords?", "¿Qué son los Acuerdos Artemis?"), (x("A rocket design", "El diseño de un cohete"), x("Shared principles for exploring space in peace", "Principios compartidos para explorar el espacio en paz"), x("A launch pad in Florida", "Una plataforma de lanzamiento en Florida")), 1, x("The lesson calls them shared principles for exploring space and the Moon in peace.", "La lección los llama principios compartidos para explorar el espacio y la Luna en paz."))),
       (ISS, ISSR, ACC, ART, ESM, CARM, ISRO)),
)

ES["Space agencies of the world"] = "Agencias espaciales del mundo"
ES["Who the main space agencies and launch companies are, where they launch from and how they work together, in the words of NASA, ESA, ISRO and the companies themselves."] = "Quiénes son las principales agencias espaciales y empresas de lanzamiento, desde dónde lanzan y cómo trabajan juntas, con las palabras de la NASA, la ESA, la ISRO y las propias empresas."
UI_ES = {"Space agencies of the world": "Agencias espaciales del mundo"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Space agencies of the world lessons (academy_agencies.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-agencies.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
