"""Astro Academy, topic 19: Artemis and the Moon today (/academy/<slug>/, Spanish from es_site.py). Four lessons of 6 short steps, a three question quiz and a badge
kept only in this browser. Every fact is from a NASA page (and one ESA page), named under Sources and read on the day in docs/research_moon.json (gaps listed there): NASA's
Artemis III page still carries 2023 text that predates the February 2026 plan, so the plan here is the one in NASA's March 2026 announcement and its Artemis hub; no JAXA or
Canadian Space Agency page could be read, and the Artemis II crew page and the Saturn V page answered 404, so no Saturn V number is used. Our own words; no hyphens in copy.
x(english, spanish) keeps its Spanish; the Spanish file is made from ES (`python3 academy_moon.py --es`)."""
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
HUB = src("NASA: Artemis", "NASA: Artemis", "https://www.nasa.gov/humans-in-space/artemis/")
ARCH = src("NASA: NASA strengthens Artemis, adds mission, refines overall architecture", "NASA: la NASA fortalece Artemis, añade una misión y ajusta la arquitectura general", "https://www.nasa.gov/directorates/esdmd/nasa-strengthens-artemis-adds-mission-refines-overall-architecture/")
M3 = src("NASA: Artemis III mission page", "NASA: página de la misión Artemis III", "https://www.nasa.gov/mission/artemis-iii/")
M3B = src("NASA: Artemis III", "NASA: Artemis III", "https://www.nasa.gov/humans-in-space/artemis/artemis-iii/")
M2 = src("NASA: Artemis II mission page", "NASA: página de la misión Artemis II", "https://www.nasa.gov/mission/artemis-ii/")
M1 = src("NASA: Artemis I", "NASA: Artemis I", "https://www.nasa.gov/mission/artemis-i/")
KIT = src("NASA: Artemis II press kit", "NASA: dossier de prensa del Artemis II", "https://www.nasa.gov/artemis-ii-press-kit/")
SLS = src("NASA: Space Launch System", "NASA: Space Launch System", "https://www.nasa.gov/humans-in-space/space-launch-system/")
ORI = src("NASA: Orion spacecraft", "NASA: nave Orion", "https://www.nasa.gov/humans-in-space/orion-spacecraft/")
ESM = src("ESA: European Service Module", "ESA: Módulo de Servicio Europeo", "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/Orion/European_Service_Module")
GAT = src("NASA: Gateway", "NASA: Gateway", "https://www.nasa.gov/gateway/")
ACC = src("NASA: The Artemis Accords", "NASA: Los Acuerdos Artemis", "https://www.nasa.gov/artemis-accords/")
APO = src("NASA: The Apollo program", "NASA: El programa Apollo", "https://www.nasa.gov/the-apollo-program/")

DIAGRAMS = {
    "moon-why": ('<circle cx="90" cy="250" r="34" ' + S + '/><g data-from="1"><circle cx="250" cy="110" r="48" ' + S + '/></g><g data-from="2"><path d="M120 230 C160 170 190 140 210 124" class="arc dash" ' + S + '/></g>'
                 '<g data-from="3"><circle cx="250" cy="150" r="7" class="dot"/></g><g data-from="4"><path d="M60 310 H300" ' + S + '/><circle cx="90" cy="310" r="6" class="dot"/><circle cx="180" cy="310" r="6" class="dot"/></g>'
                 '<g data-from="5"><circle cx="270" cy="310" r="6" class="dot"/></g><g data-from="6"><path d="M250 190 V226 M232 208 H268" class="arc" ' + S + '/></g>'),
    "moon-ships": ('<g data-from="1"><rect x="60" y="120" width="34" height="170" rx="6" ' + S + '/><path d="M60 180 H94" ' + S + '/></g><g data-from="2"><rect x="60" y="80" width="34" height="34" rx="4" class="arc" ' + S + '/></g>'
                   '<g data-from="3"><path d="M150 170 L180 120 L210 170 Z" ' + S + '/></g><g data-from="4"><rect x="150" y="176" width="60" height="34" rx="4" ' + S + '/><path d="M130 193 H150 M210 193 H230" class="arc" ' + S + '/></g>'
                   '<g data-from="5"><path d="M270 250 L290 210 L310 250 M270 250 H310" ' + S + '/></g><g data-from="6"><circle cx="270" cy="110" r="22" ' + S + '/><circle cx="270" cy="88" r="5" class="dot"/></g>'),
    "moon-flight": ('<circle cx="70" cy="260" r="30" ' + S + '/><circle cx="270" cy="150" r="40" ' + S + '/><g data-from="1"><path d="M70 230 V190" ' + S + '/></g><g data-from="2"><ellipse cx="70" cy="260" rx="52" ry="52" class="arc dash" ' + S + '/></g>'
                    '<g data-from="3"><path d="M90 210 C140 130 190 90 250 100" class="arc" ' + S + '/></g><g data-from="4"><circle cx="250" cy="100" r="7" class="dot"/></g><g data-from="5"><path d="M270 100 C300 200 200 260 110 270" class="arc dash" ' + S + '/></g>'
                    '<g data-from="6"><path d="M110 300 C130 290 150 290 170 300" ' + S + '/><path d="M140 270 V288" ' + S + '/></g>'),
    "moon-vs-apollo": ('<g data-from="1"><circle cx="100" cy="100" r="9" class="dot"/><circle cx="130" cy="100" r="9" class="dot"/><circle cx="160" cy="100" r="9" class="dot"/></g><g data-from="2"><circle cx="100" cy="150" r="9" class="dot"/><circle cx="130" cy="150" r="9" class="dot"/><circle cx="160" cy="150" r="9" class="dot"/><circle cx="190" cy="150" r="9" class="dot"/></g>'
                       '<g data-from="3"><circle cx="270" cy="230" r="46" ' + S + '/><path d="M270 184 V276" class="arc" ' + S + '/></g><g data-from="4"><path d="M60 230 H190" ' + S + '/><path d="M60 250 H190" class="arc dash" ' + S + '/></g>'
                       '<g data-from="5"><circle cx="70" cy="310" r="8" ' + S + '/><circle cx="130" cy="310" r="8" ' + S + '/><circle cx="190" cy="310" r="8" ' + S + '/></g><g data-from="6"><path d="M230 310 H300 M284 296 l16 14 l-16 14" ' + S + '/></g>'),
}
LABELS = ()


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("moon-why", x("Why the Moon, and why now", "Por qué la Luna, y por qué ahora"),
       x("NASA gives three reasons for Artemis, and a plan that changed in early 2026.", "La NASA da tres razones para Artemis, y un plan que cambió a principios de 2026."),
       ((x("A program of harder missions", "Un programa de misiones cada vez más difíciles"), x("Artemis is NASA's program to send astronauts on more and more difficult missions to the Moon.", "Artemis es el programa de la NASA para enviar astronautas en misiones cada vez más difíciles a la Luna."), ()),
        (x("Three reasons", "Tres razones"), x("NASA says the goals are scientific discovery, economic benefits and preparing for Mars, which it calls its horizon goal for human exploration.", "La NASA dice que las metas son el descubrimiento científico, los beneficios económicos y la preparación para Marte, que llama su meta de horizonte para la exploración humana."), ()),
        (x("A Moon base", "Una base lunar"), x("NASA plans a Moon Base, an outpost near the lunar South Pole, so that people can stay on the Moon for a long time. NASA expects to begin building it around the Artemis V mission.", "La NASA planea una Base Lunar, un puesto cerca del polo sur de la Luna, para que las personas puedan quedarse allí mucho tiempo. La NASA espera empezar a construirla alrededor de la misión Artemis V."), ()),
        (x("Shared rules", "Reglas compartidas"), x("The Artemis Accords are principles for exploring space in peace, set up in 2020 by NASA, the U.S. State Department and seven other nations. NASA now lists 79 signing nations. They include sharing science data and helping astronauts in distress.", "Los Acuerdos Artemis son principios para explorar el espacio en paz, creados en 2020 por la NASA, el Departamento de Estado de EE. UU. y otras siete naciones. La NASA ahora enumera 79 naciones firmantes. Incluyen compartir datos científicos y ayudar a astronautas en apuros."), ()),
        (x("Two flights done", "Dos vuelos hechos"), x("Artemis I flew with no crew and ended in December 2022. Artemis II carried four people on a trip of nearly ten days around the Moon in April 2026.", "Artemis I voló sin tripulación y terminó en diciembre de 2022. Artemis II llevó a cuatro personas en un viaje de casi diez días alrededor de la Luna en abril de 2026."), ()),
        (x("The plan today", "El plan de hoy"), x("In February 2026 NASA changed the order. Artemis III is now a test in low Earth orbit in mid 2027. Artemis IV aims for the first landing in early 2028, and after 2028 NASA wants about one Moon mission each year.", "En febrero de 2026 la NASA cambió el orden. Artemis III es ahora una prueba en órbita terrestre baja a mediados de 2027. Artemis IV apunta al primer alunizaje a principios de 2028, y después de 2028 la NASA quiere más o menos una misión lunar por año."), ())),
       ((x("Which of these is one of NASA's three goals for Artemis?", "¿Cuál de estas es una de las tres metas de la NASA para Artemis?"), (x("Preparing for Mars", "Prepararse para Marte"), x("Mining the Moon for sale", "Extraer la Luna para venderla"), x("Replacing the space station", "Reemplazar la estación espacial")), 0, x("NASA names scientific discovery, economic benefits and preparing for Mars.", "La NASA nombra el descubrimiento científico, los beneficios económicos y la preparación para Marte.")),
        (x("Where is the Moon Base planned?", "¿Dónde se planea la Base Lunar?"), (x("Near the lunar South Pole", "Cerca del polo sur lunar"), x("On the Moon's far side only", "Solo en la cara oculta de la Luna"), x("In low Earth orbit", "En órbita terrestre baja")), 0, x("The lesson says an outpost near the lunar South Pole.", "La lección dice un puesto cerca del polo sur lunar.")),
        (x("What is Artemis III now?", "¿Qué es ahora Artemis III?"), (x("A test in low Earth orbit", "Una prueba en órbita terrestre baja"), x("The first Moon landing", "El primer alunizaje"), x("An uncrewed flight like Artemis I", "Un vuelo sin tripulación como Artemis I")), 0, x("NASA changed it to a low Earth orbit test in mid 2027.", "La NASA lo cambió a una prueba en órbita terrestre baja a mediados de 2027."))),
       (HUB, ARCH, ACC, M1, M2)),
    _l("moon-ships", x("The rocket, the capsule and the landers", "El cohete, la cápsula y los módulos de aterrizaje"),
       x("A Moon trip needs a rocket, a spacecraft for the crew, a lander and maybe a station.", "Un viaje a la Luna necesita un cohete, una nave para la tripulación, un módulo de aterrizaje y quizá una estación."),
       ((x("The core stage", "La etapa central"), x("The SLS core stage is 212 feet tall with four RS 25 engines and tanks holding more than 733,000 gallons of super chilled propellant. It gives more than 2 million pounds of thrust for just over eight minutes.", "La etapa central del SLS mide 212 pies de alto, con cuatro motores RS 25 y tanques con más de 733,000 galones de propergol superenfriado. Da más de 2 millones de libras de empuje durante poco más de ocho minutos."), ()),
        (x("The whole stack", "El cohete completo"), x("With its side boosters, SLS makes more than 8.8 million pounds of thrust at liftoff, NASA's press kit says.", "Con sus propulsores laterales, el SLS produce más de 8.8 millones de libras de empuje al despegar, dice el dossier de prensa de la NASA."), ()),
        (x("A changing upper stage", "Una etapa superior que cambia"), x("The first three missions use an upper stage with one RL10 engine that makes 24,750 pounds of thrust. From Artemis IV NASA plans a new second stage, and it no longer plans to use the Exploration Upper Stage.", "Las primeras tres misiones usan una etapa superior con un motor RL10 que produce 24,750 libras de empuje. A partir de Artemis IV la NASA planea una nueva segunda etapa, y ya no planea usar la Etapa Superior de Exploración."), ()),
        (x("Orion", "Orion"), x("Orion carries four astronauts and has a crew module and a service module.", "Orion lleva a cuatro astronautas y tiene un módulo de tripulación y un módulo de servicio."), ()),
        (x("A European engine room", "Una sala de máquinas europea"), x("ESA provides Orion's service module, built by Airbus. Its solar wings span 19 meters, and it holds the engines plus oxygen, nitrogen and water for the crew.", "La ESA aporta el módulo de servicio de Orion, construido por Airbus. Sus alas solares miden 19 metros de punta a punta, y lleva los motores y también oxígeno, nitrógeno y agua para la tripulación."), ()),
        (x("Landers and Gateway", "Módulos de aterrizaje y Gateway"), x("Commercial landers from SpaceX and Blue Origin are meant to carry astronauts between lunar orbit and the surface. NASA calls Gateway the first space station around the Moon, with launch no earlier than 2027.", "Módulos de aterrizaje comerciales de SpaceX y Blue Origin deben llevar a los astronautas entre la órbita lunar y la superficie. La NASA llama a Gateway la primera estación espacial alrededor de la Luna, con lanzamiento no antes de 2027."), ())),
       ((x("How many astronauts does Orion carry?", "¿Cuántos astronautas lleva Orion?"), (x("Four", "Cuatro"), x("Two", "Dos"), x("Eight", "Ocho")), 0, x("The lesson says Orion carries four astronauts.", "La lección dice que Orion lleva cuatro astronautas.")),
        (x("Who provides Orion's service module?", "¿Quién aporta el módulo de servicio de Orion?"), (x("ESA", "La ESA"), x("SpaceX", "SpaceX"), x("Blue Origin", "Blue Origin")), 0, x("ESA provides it, and Airbus builds it.", "La ESA lo aporta y Airbus lo construye.")),
        (x("What is Gateway, per NASA?", "¿Qué es Gateway, según la NASA?"), (x("The first space station around the Moon", "La primera estación espacial alrededor de la Luna"), x("A new launch pad", "Una nueva plataforma de lanzamiento"), x("A Moon rover", "Un vehículo lunar")), 0, x("NASA calls it the first space station around the Moon.", "La NASA la llama la primera estación espacial alrededor de la Luna."))),
       (SLS, KIT, ARCH, ORI, ESM, GAT)),
    _l("moon-flight", x("Flying a Moon mission, step by step", "Volar una misión lunar, paso a paso"),
       x("Artemis II shows the order of a crewed trip around the Moon, from liftoff to splashdown.", "Artemis II muestra el orden de un viaje tripulado alrededor de la Luna, del despegue al amerizaje."),
       ((x("Up in eight minutes", "Arriba en ocho minutos"), x("The side boosters separate about 2 minutes after liftoff and the launch abort system is dropped at about 3 minutes 18 seconds. The core stage engines shut down at about 8 minutes, and the core stage separates from the upper stage.", "Los propulsores laterales se separan unos 2 minutos después del despegue y el sistema de aborto se suelta a los 3 minutos 18 segundos. Los motores de la etapa central se apagan a los 8 minutos más o menos, y la etapa central se separa de la etapa superior."), ()),
        (x("A day in Earth orbit", "Un día en órbita terrestre"), x("About 20 minutes after liftoff Orion unfolds its solar arrays. Burns raise the orbit, and the crew spends roughly 23 hours checking the ship in a high Earth orbit. Orion also practices flying close to the spent upper stage.", "Unos 20 minutos después del despegue Orion despliega sus paneles solares. Unos encendidos elevan la órbita, y la tripulación pasa unas 23 horas revisando la nave en una órbita terrestre alta. Orion también practica volar cerca de la etapa superior ya usada."), ()),
        (x("Leaving Earth", "Salir de la Tierra"), x("The translunar injection burn sends Orion toward the Moon. Three small correction burns on the way out keep it on course.", "El encendido de inyección translunar envía a Orion hacia la Luna. Tres pequeños encendidos de corrección en la ida lo mantienen en rumbo."), ()),
        (x("At the Moon", "En la Luna"), x("On Artemis II the plan had Orion pass the Moon on flight day 5, about 4,000 to 6,000 miles above the surface. The crew went 252,756 miles from Earth, which NASA says is a record for human distance in space.", "En Artemis II el plan era que Orion pasara junto a la Luna el día de vuelo 5, a unas 4,000 a 6,000 millas sobre la superficie. La tripulación llegó a 252,756 millas de la Tierra, lo que la NASA dice que es un récord de distancia humana en el espacio."), ()),
        (x("Coming home", "El regreso"), x("Three more correction burns steer Orion back. Before entry the crew module separates from the service module, and it enters the air at about 76 miles up with temperatures near 3,000 degrees Fahrenheit. Artemis I showed unexpected char loss on its heat shield, and NASA studied it for later flights.", "Otros tres encendidos de corrección guían a Orion de regreso. Antes de la entrada el módulo de tripulación se separa del módulo de servicio, y entra en la atmósfera a unas 76 millas de altura con temperaturas cercanas a 3,000 grados Fahrenheit. Artemis I mostró una pérdida inesperada de material en su escudo térmico, y la NASA la estudió para los vuelos siguientes."), ()),
        (x("Splashdown", "Amerizaje"), x("Two drogue parachutes open at 25,000 feet, then three main parachutes slow Orion to about 17 miles per hour. Artemis II lasted 9 days, 1 hour and 32 minutes, and the crew should reach the recovery ship within two hours.", "Dos paracaídas de arrastre se abren a 25,000 pies, y luego tres paracaídas principales frenan a Orion a unas 17 millas por hora. Artemis II duró 9 días, 1 hora y 32 minutos, y la tripulación debe llegar al barco de recuperación en unas dos horas."), ())),
       ((x("What happens about 20 minutes after liftoff?", "¿Qué pasa unos 20 minutos después del despegue?"), (x("Orion unfolds its solar arrays", "Orion despliega sus paneles solares"), x("Orion lands on the surface of the Moon", "Orion aterriza en la superficie de la Luna"), x("The crew module splashes down in the ocean", "El módulo de la tripulación cae al océano")), 0, x("The lesson says Orion unfolds its solar arrays then.", "La lección dice que Orion despliega sus paneles solares entonces.")),
        (x("How many correction burns are made on the way out to the Moon?", "¿Cuántos encendidos de corrección se hacen en la ida a la Luna?"), (x("Three", "Tres"), x("None", "Ninguno"), x("Thirty", "Treinta")), 0, x("The lesson says three small correction burns on the way out.", "La lección dice tres pequeños encendidos de corrección en la ida.")),
        (x("What slows Orion to about 17 miles per hour at the end?", "¿Qué frena a Orion a unas 17 millas por hora al final?"), (x("Three main parachutes", "Tres paracaídas principales"), x("Its main engine", "Su motor principal"), x("The Moon's gravity", "La gravedad de la Luna")), 0, x("Drogue parachutes open first, then three main parachutes slow it.", "Primero se abren los paracaídas de arrastre y luego tres principales lo frenan."))),
       (KIT, M2, M1, HUB)),
    _l("moon-vs-apollo", x("Who goes to the Moon, and what is new since Apollo", "Quién va a la Luna, y qué hay de nuevo desde Apollo"),
       x("Artemis is about staying longer, going to a new place and flying with partners.", "Artemis trata de quedarse más tiempo, ir a un lugar nuevo y volar con socios."),
       ((x("Apollo in numbers", "Apollo en números"), x("The Apollo program ran from 1962 to 1972. It had six landing missions, with two astronauts walking on the Moon each time, so 12 people in all.", "El programa Apollo funcionó de 1962 a 1972. Tuvo seis misiones de alunizaje, con dos astronautas caminando en la Luna cada vez, así que fueron 12 personas en total."), ()),
        (x("Artemis crews", "Las tripulaciones de Artemis"), x("Artemis II carried four people: Reid Wiseman, Victor Glover and Christina Koch of NASA, and Jeremy Hansen of the Canadian Space Agency. Apollo crews had three people.", "Artemis II llevó a cuatro personas: Reid Wiseman, Victor Glover y Christina Koch de la NASA, y Jeremy Hansen de la Agencia Espacial Canadiense. Las tripulaciones de Apollo eran de tres personas."), ()),
        (x("A new place to land", "Un lugar nuevo para alunizar"), x("Apollo landed in places such as the Sea of Tranquility, Fra Mauro and the Descartes Highlands. Artemis aims for the region near the lunar South Pole.", "Apollo alunizó en lugares como el Mar de la Tranquilidad, Fra Mauro y las Tierras Altas de Descartes. Artemis apunta a la región cercana al polo sur lunar."), ()),
        (x("Commercial landers", "Módulos de aterrizaje comerciales"), x("For Artemis IV the crew is to move from Orion to a commercial lunar lander, and which company flies it depends on which lander is ready first.", "En Artemis IV la tripulación pasará de Orion a un módulo de aterrizaje lunar comercial, y cuál empresa lo vuele dependerá de cuál módulo esté listo primero."), ()),
        (x("Partners", "Socios"), x("ESA builds Orion's service module. Gateway has Canadian, European, Japanese and Emirati partners, and 79 nations have signed the Artemis Accords.", "La ESA construye el módulo de servicio de Orion. Gateway tiene socios de Canadá, Europa, Japón y Emiratos, y 79 naciones han firmado los Acuerdos Artemis."), ()),
        (x("Staying", "Quedarse"), x("Apollo ended after six landings. NASA wants about one lunar mission a year after 2028 and a Moon base to follow, so people can stay.", "Apollo terminó después de seis alunizajes. La NASA quiere más o menos una misión lunar por año después de 2028 y una base lunar después, para que las personas puedan quedarse."), ())),
       ((x("How many people walked on the Moon during Apollo?", "¿Cuántas personas caminaron en la Luna durante Apollo?"), (x("12", "12"), x("4", "4"), x("24", "24")), 0, x("Six landings with two walkers each makes 12.", "Seis alunizajes con dos caminantes cada uno son 12.")),
        (x("Which agency's astronaut flew on Artemis II besides NASA's?", "¿Astronauta de qué otra agencia, además de la NASA, voló en Artemis II?"), (x("The Canadian Space Agency", "La Agencia Espacial Canadiense"), x("JAXA", "JAXA"), x("Roscosmos", "Roscosmos")), 0, x("Jeremy Hansen of the Canadian Space Agency flew.", "Voló Jeremy Hansen de la Agencia Espacial Canadiense.")),
        (x("Where does Artemis aim to land?", "¿Dónde apunta a alunizar Artemis?"), (x("Near the lunar South Pole", "Cerca del polo sur lunar"), x("The Sea of Tranquility", "El Mar de la Tranquilidad"), x("The Descartes Highlands", "Las Tierras Altas de Descartes")), 0, x("The lesson says the region near the lunar South Pole.", "La lección dice la región cercana al polo sur lunar."))),
       (APO, M2, HUB, M3B, ARCH, GAT, ACC, ESM)),
)

ES["Artemis and the Moon today"] = "Artemis y la Luna hoy"
ES["Why NASA is going back, the rocket and spacecraft, how a Moon mission is flown and what is new since Apollo, in the words of NASA and ESA."] = "Por qué la NASA vuelve, el cohete y la nave, cómo se vuela una misión lunar y qué hay de nuevo desde Apollo, con las palabras de la NASA y la ESA."
UI_ES = {"Artemis and the Moon today": "Artemis y la Luna hoy"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Artemis and the Moon today lessons (academy_moon.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-moon.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
