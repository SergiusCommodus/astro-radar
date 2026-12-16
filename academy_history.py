"""Astro Academy, topic 4: History of rockets and famous rockets (/academy/<slug>/, Spanish from es_site.py). Seven lessons of 4 or 5 short steps, a three
question quiz and a badge kept only in this browser. Every fact is on a NASA, ESA or Smithsonian page, or a provider's own page, listed under Sources, read
on the day in academy_lessons.CHECKED (research: docs/ACADEMY.md, docs/research_rockets_history.json). Our own words; no hyphens in copy (V 2, R 7, Soyuz FG).
The heights drawn in the scale lesson are only ones a page states. Starship's height is left out: no page could be read. x(english, spanish) keeps each
string beside its Spanish; the Spanish file is made from ES (`python3 academy_history.py --es`) so the two cannot drift."""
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
SMI = src("Smithsonian: the first fireworks and the origins of the rocket", "Smithsonian: los primeros fuegos artificiales y el origen del cohete", "https://airandspace.si.edu/stories/editorial/first-fireworks-origins-rocket")
HIST = src("NASA Glenn: a brief history of rockets", "NASA Glenn: breve historia de los cohetes", "https://www.grc.nasa.gov/www/k-12/rocket/TRCRocket/history_of_rockets.html")
GODD = src("NASA: Goddard's first liquid fueled rocket", "NASA: el primer cohete de combustible líquido de Goddard", "https://www.nasa.gov/history/95-years-ago-goddards-first-liquid-fueled-rocket/")
V2M = src("Smithsonian: the V 2 missile", "Smithsonian: el misil V 2", "https://airandspace.si.edu/collection-objects/missile-surface-surface-v-2-4/nasm_A19600342000")
V2R = src("Smithsonian: restoring the V 2", "Smithsonian: la restauración del V 2", "https://airandspace.si.edu/stories/editorial/restoring-museums-v-2-missile")
DAWN = src("NASA: the dawn of the space age", "NASA: el amanecer de la era espacial", "https://www.nasa.gov/history/dawn-of-the-space-age/")
HARF = src("NASA: Sputnik and the R 7", "NASA: el Sputnik y el R 7", "https://www.nasa.gov/history/sputnik/harford.html")
GAG = src("NASA Science: Yuri Gagarin, first human in space", "NASA Science: Yuri Gagarin, el primer humano en el espacio", "https://science.nasa.gov/resource/yuri-gagarin-first-human-in-space/")
SOY = src("ESA: facts about the Soyuz", "ESA: datos sobre la Soyuz", "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/MagISStra/Facts_about_the_Soyuz")
SAT = src("NASA: what was the Saturn V?", "NASA: ¿qué fue el Saturn V?", "https://www.nasa.gov/learning-resources/for-kids-and-students/what-was-the-saturn-v-grades-5-8/")
AP4 = src("NASA: Apollo 4, the first flight of the Saturn V", "NASA: Apollo 4, el primer vuelo del Saturn V", "https://www.nasa.gov/history/55-years-ago-apollo-4-the-first-flight-of-the-saturn-v/")
SKY = src("NASA: the launch of Skylab", "NASA: el lanzamiento del Skylab", "https://www.nasa.gov/history/50-years-ago-the-launch-of-skylab-americas-first-space-station/")
STS1 = src("NASA: STS 1", "NASA: STS 1", "https://www.nasa.gov/mission/sts-1/")
STS135 = src("NASA: STS 135, the shuttle's grand finale", "NASA: STS 135, el gran final del transbordador", "https://www.nasa.gov/history/10-years-ago-sts-135-the-space-shuttles-grand-finale/")
SHUT = src("NASA: the Space Shuttle", "NASA: el transbordador espacial", "https://www.nasa.gov/space-shuttle/")
SHUTB = src("NASA: Shuttle basics", "NASA: nociones básicas del transbordador", "https://www.nasa.gov/reference/the-space-shuttle/")
CCR = src("NASA: Commercial Crew rockets", "NASA: cohetes del programa de tripulación comercial", "https://www.nasa.gov/humans-in-space/spaceships-and-rockets/commercial-crew-rockets/")
ORB2 = src("SpaceX: ORBCOMM 2", "SpaceX: ORBCOMM 2", "https://www.spacex.com/launches/orbcomm2")
DEMO2 = src("NASA: Demo 2 launches NASA astronauts from American soil", "NASA: Demo 2 lanza astronautas de la NASA desde suelo estadounidense", "https://www.nasa.gov/news-release/nasa-astronauts-launch-from-america-in-historic-test-flight-of-spacex-crew-dragon/")
LSP = src("NASA: Launch Services Program rockets", "NASA: cohetes del Programa de Servicios de Lanzamiento", "https://www.nasa.gov/launch-services-program-rockets/")
SSF3 = src("NASA: Starship test flight progress", "NASA: avance del vuelo de prueba de Starship", "https://www.nasa.gov/directorates/esdmd/artemis-campaign-development-division/human-landing-system-program/nasa-artemis-mission-progresses-with-spacex-starship-test-flight/")
HLS = src("NASA: astronauts practice the next giant leap", "NASA: astronautas practican el próximo gran salto", "https://www.nasa.gov/directorates/esdmd/artemis-campaign-development-division/human-landing-system-program/nasa-astronauts-practice-next-giant-leap-for-artemis/")


def rocket(cx, h, w, tag):
    """a plain line rocket standing on the ground line (y 330): h pixels tall, w wide, fins, drawn at the same scale as its neighbours"""
    top = 330 - h
    return (f'<g data-from="{tag}"><path d="M{cx} {top} C{cx + w / 2:.0f} {top + h * .12:.0f} {cx + w / 2:.0f} {top + h * .3:.0f} {cx + w / 2:.0f} {330 - 4} H{cx - w / 2:.0f} '
            f'C{cx - w / 2:.0f} {top + h * .3:.0f} {cx - w / 2:.0f} {top + h * .12:.0f} {cx} {top}Z" {S}/></g>')


# heights in metres from the pages above (Goddard's flight rose 12.5 m but is not a rocket's length, so it is not drawn); 2.7 pixels to the metre
SC = 2.7
DIAGRAMS = {
    "history-early": '<path d="M60 320 H300" stroke="currentColor" stroke-width="2" opacity=".35"/><g data-from="2"><path d="M70 250 L150 230" ' + S + '/><path d="M150 230 l-12 -2 m12 2 l-8 -10" ' + S + '/></g><g data-from="4"><path d="M200 320 V270" class="arc" ' + S + '/><circle cx="200" cy="262" r="6" class="dot"/></g>',
    "history-v2": '<path d="M60 320 H300" stroke="currentColor" stroke-width="2" opacity=".35"/>' + rocket(180, 13.5 * SC * 2, 24, 1) + '<g data-from="3"><path d="M120 330 L150 250 M240 330 L210 250" ' + S + '/></g>',
    "history-sputnik": '<circle cx="180" cy="190" r="110" fill="currentColor" opacity=".12"/><circle cx="180" cy="190" r="110" ' + S + '/><g data-from="2"><circle cx="270" cy="130" r="8" class="dot"/></g><g data-from="4"><path d="M240 100 C300 150 300 240 240 280" class="arc dash" ' + S + '/></g>',
    "history-saturn": '<path d="M60 330 H300" stroke="currentColor" stroke-width="2" opacity=".35"/>' + rocket(180, 111 * SC, 30, 1) + '<g data-from="2"><path d="M154 332 L146 350 M206 332 L214 350" class="fl" ' + S + '/></g>',
    "history-shuttle": '<path d="M60 330 H300" stroke="currentColor" stroke-width="2" opacity=".35"/>' + rocket(180, 56 * SC * 2, 40, 1) + '<g data-from="3"><path d="M140 330 L128 350 M220 330 L232 350" class="fl" ' + S + '/></g>',
    "history-reuse": '<path d="M60 330 H300" stroke="currentColor" stroke-width="2" opacity=".35"/>' + rocket(180, 70 * SC * 1.7, 22, 1) + '<g data-from="3"><path d="M250 300 V150 M238 164 L250 150 L262 164" ' + S + '/></g><g data-from="4"><path d="M100 150 V300 M88 286 L100 300 L112 286" class="arc dash" ' + S + '/></g>',
    "history-scale": ('<path d="M20 330 H340" stroke="currentColor" stroke-width="2" opacity=".35"/>'
                      + rocket(50, 13.5 * SC, 8, 1) + rocket(110, 49.5 * SC, 14, 2) + rocket(170, 56 * SC, 16, 3) + rocket(235, 70 * SC, 14, 4) + rocket(310, 111 * SC, 22, 5)),
}
LABELS = ()

LESSONS = (
    {"slug": "history-early", "title": x("Fire arrows to Goddard", "De las flechas de fuego a Goddard"),
     "intro": x("Rockets are about a thousand years old. For most of that time they were small, and nobody knew how to make them reach space.", "Los cohetes tienen unos mil años. Durante casi todo ese tiempo fueron pequeños, y nadie sabía cómo hacerlos llegar al espacio."),
     "steps": (
         (x("Rockets begin in China", "Los cohetes nacen en China"), x("The Smithsonian says the rocket is traditionally traced to Song Dynasty China, from 960 to 1279. Nobody knows exactly who built the first one, or when.", "El Smithsonian dice que el cohete se rastrea tradicionalmente hasta la China de la dinastía Song, entre 960 y 1279. Nadie sabe con exactitud quién construyó el primero, ni cuándo."), ()),
         (x("Arrows of flying fire", "Flechas de fuego volador"), x("NASA Glenn describes a 1232 battle where Chinese defenders used arrows of flying fire: tubes of gunpowder closed at one end and tied to a long stick. The Smithsonian notes the old words may mean burning spears, so the first true rocket is uncertain.", "NASA Glenn describe una batalla de 1232 en la que los defensores chinos usaron flechas de fuego volador: tubos de pólvora cerrados en un extremo y atados a un palo largo. El Smithsonian señala que las palabras antiguas pueden significar lanzas ardientes, así que el primer cohete verdadero es incierto."), ()),
         (x("Liquid fuel on paper", "Combustible líquido en el papel"), x("In a report published in 1903, Konstantin Tsiolkovsky proposed liquid propellants to give rockets a longer range.", "En un informe publicado en 1903, Konstantin Tsiolkovsky propuso propelentes líquidos para dar a los cohetes más alcance."), ()),
         (x("March 16, 1926", "16 de marzo de 1926"), x("Robert Goddard's rocket, burning gasoline and liquid oxygen, flew for about 2.5 seconds at a farm in Auburn, Massachusetts. It rose 41 feet and landed 184 feet away.", "El cohete de Robert Goddard, que quemaba gasolina y oxígeno líquido, voló unos 2,5 segundos en una granja de Auburn, Massachusetts. Subió 41 pies y cayó a 184 pies de distancia."), ()),
     ),
     "quiz": (
         (x("Where is the rocket traditionally traced to?", "¿A dónde se remonta tradicionalmente el cohete?"), (x("Song Dynasty China", "La China de la dinastía Song"), x("Ancient Rome", "La antigua Roma"), x("Nineteenth century France", "La Francia del siglo diecinueve")), 0, x("The Smithsonian traces it to Song Dynasty China, though the exact origin is unknown.", "El Smithsonian lo remonta a la China de la dinastía Song, aunque el origen exacto se desconoce.")),
         (x("What did Tsiolkovsky propose in 1903?", "¿Qué propuso Tsiolkovsky en 1903?"), (x("Liquid propellants for longer range", "Propelentes líquidos para mayor alcance"), x("A rocket powered only by wind and sails", "Un cohete impulsado solo por viento y velas"), x("A base on the Moon for launching", "Una base en la Luna para lanzar")), 0, x("He proposed liquid propellants to give rockets longer range.", "Propuso propelentes líquidos para dar a los cohetes más alcance.")),
         (x("How high did Goddard's 1926 rocket rise?", "¿Cuánto subió el cohete de Goddard en 1926?"), (x("41 feet", "41 pies"), x("41 miles", "41 millas"), x("4,100 feet", "4.100 pies")), 0, x("It rose 41 feet and landed 184 feet away, in about 2.5 seconds.", "Subió 41 pies y cayó a 184 pies, en unos 2,5 segundos.")),
     ),
     "sources": (SMI, HIST, GODD), "also": ()},
    {"slug": "history-v2", "title": x("The V 2: first into space", "El V 2: el primero en llegar al espacio"),
     "intro": x("The German V 2 was built for war, and it shaped the rockets that came after it in several countries.", "El V 2 alemán se construyó para la guerra, y marcó los cohetes que vinieron después en varios países."),
     "steps": (
         (x("October 3, 1942", "3 de octubre de 1942"), x("The first successful flight of the German A 4, later called the V 2, took place at Peenemunde. It reached about 60 miles up and about 125 miles of range.", "El primer vuelo exitoso del A 4 alemán, llamado después V 2, ocurrió en Peenemunde. Llegó a unas 60 millas de altura y unas 125 millas de alcance."), ()),
         (x("How big it was", "Qué tan grande era"), x("The Smithsonian's V 2 is 44 feet 5 inches long, about 13.5 metres, and weighs about 3,823 kilograms.", "El V 2 del Smithsonian mide 44 pies y 5 pulgadas de largo, unos 13,5 metros, y pesa unos 3.823 kilogramos."), ()),
         (x("A weapon with a human cost", "Un arma con un costo humano"), x("The V 2 was first used as a weapon in September 1944. The museum says at least 10,000 concentration camp workers died building it.", "El V 2 se usó por primera vez como arma en septiembre de 1944. El museo dice que al menos 10.000 trabajadores de campos de concentración murieron construyéndolo."), ()),
         (x("After the war", "Después de la guerra"), x("The United States took parts for about 100 V 2s. The first captured one launched at White Sands on April 16, 1946, and in 1949 a two stage test with a V 2 first stage reached about 244 miles.", "Estados Unidos se llevó piezas para unos 100 V 2. El primero capturado se lanzó en White Sands el 16 de abril de 1946, y en 1949 una prueba de dos etapas con un V 2 como primera etapa llegó a unas 244 millas."), ()),
         (x("A shared ancestor", "Un antepasado común"), x("The Smithsonian says the V 2 was the first human made object to enter space and shaped postwar rocket work in the United States, the Soviet Union and France.", "El Smithsonian dice que el V 2 fue el primer objeto hecho por humanos en entrar al espacio y marcó el trabajo con cohetes de la posguerra en Estados Unidos, la Unión Soviética y Francia."), ()),
     ),
     "quiz": (
         (x("When did the V 2 first fly successfully?", "¿Cuándo voló con éxito por primera vez el V 2?"), (x("October 3, 1942", "El 3 de octubre de 1942"), x("April 12, 1961", "El 12 de abril de 1961"), x("July 20, 1969", "El 20 de julio de 1969")), 0, x("The first successful flight was on October 3, 1942, at Peenemunde.", "El primer vuelo exitoso fue el 3 de octubre de 1942, en Peenemunde.")),
         (x("About how long was the V 2?", "¿Cuánto medía aproximadamente el V 2?"), (x("13.5 metres", "13,5 metros"), x("111 metres", "111 metros"), x("2 metres", "2 metros")), 0, x("The Smithsonian's V 2 is about 13.5 metres long.", "El V 2 del Smithsonian mide unos 13,5 metros.")),
         (x("What did the V 2 do for later rockets?", "¿Qué aportó el V 2 a los cohetes posteriores?"), (x("It shaped postwar rocket work in several countries", "Marcó el trabajo con cohetes de la posguerra en varios países"), x("Nothing at all, it was forgotten after the war", "Nada, se olvidó después de la guerra"), x("It was the rocket that first reached the Moon", "Fue el cohete que llegó primero a la Luna")), 0, x("The Smithsonian says it shaped postwar rocket work in the United States, the Soviet Union and France.", "El Smithsonian dice que marcó el trabajo con cohetes de la posguerra en Estados Unidos, la Unión Soviética y Francia.")),
     ),
     "sources": (V2M, V2R), "also": ()},
    {"slug": "history-sputnik", "title": x("Sputnik, Gagarin and Soyuz", "Sputnik, Gagarin y Soyuz"),
     "intro": x("In four years a small metal sphere and a person in a capsule started the space age. One of the rockets behind them is still flying.", "En cuatro años una pequeña esfera de metal y una persona en una cápsula iniciaron la era espacial. Uno de los cohetes que los llevó sigue volando."),
     "steps": (
         (x("October 4, 1957: Sputnik 1", "4 de octubre de 1957: Sputnik 1"), x("The Soviet Union launched Sputnik 1. It was about 58 centimetres wide, weighed 83.6 kilograms and circled the Earth in about 98 minutes.", "La Unión Soviética lanzó el Sputnik 1. Medía unos 58 centímetros de ancho, pesaba 83,6 kilogramos y daba una vuelta a la Tierra en unos 98 minutos."), ("orbit",)),
         (x("The R 7 rocket", "El cohete R 7"), x("Sputnik flew on the R 7, a missile rebuilt to lift heavier loads of about 1.5 tons. Sputnik reached roughly 8,000 metres per second and orbited more than 1,400 times in about three months.", "El Sputnik voló en el R 7, un misil reconstruido para levantar cargas más pesadas de unas 1,5 toneladas. El Sputnik alcanzó unos 8.000 metros por segundo y orbitó más de 1.400 veces en unos tres meses."), ()),
         (x("April 12, 1961: Vostok 1", "12 de abril de 1961: Vostok 1"), x("Yuri Gagarin flew Vostok 1 and became the first human in orbit. The flight lasted 108 minutes.", "Yuri Gagarin voló en la Vostok 1 y se convirtió en el primer humano en órbita. El vuelo duró 108 minutos."), ()),
         (x("The family that kept flying", "La familia que siguió volando"), x("ESA says Soyuz rockets trace their design back to the Vostok launcher that carried Gagarin, and have flown for over 40 years. The Soyuz FG stood 49.5 metres tall with a launch mass of 310 tonnes.", "La ESA dice que los cohetes Soyuz heredan su diseño del lanzador Vostok que llevó a Gagarin, y han volado durante más de 40 años. El Soyuz FG medía 49,5 metros de alto y tenía una masa de lanzamiento de 310 toneladas."), ()),
     ),
     "quiz": (
         (x("What was Sputnik 1?", "¿Qué fue el Sputnik 1?"), (x("The first satellite, launched in 1957", "El primer satélite, lanzado en 1957"), x("The first Moon lander, launched in 1959", "El primer módulo de aterrizaje lunar, lanzado en 1959"), x("A space station, launched in 1971", "Una estación espacial, lanzada en 1971")), 0, x("Sputnik 1 was launched on October 4, 1957.", "El Sputnik 1 se lanzó el 4 de octubre de 1957.")),
         (x("Who was the first human in orbit?", "¿Quién fue el primer humano en órbita?"), (x("Yuri Gagarin", "Yuri Gagarin"), x("Neil Armstrong", "Neil Armstrong"), x("Alan Shepard", "Alan Shepard")), 0, x("Yuri Gagarin flew Vostok 1 on April 12, 1961.", "Yuri Gagarin voló en la Vostok 1 el 12 de abril de 1961.")),
         (x("Which rocket family traces back to the Vostok launcher?", "¿Qué familia de cohetes viene del lanzador Vostok?"), (x("Soyuz", "Soyuz"), x("Saturn", "Saturn"), x("Ariane", "Ariane")), 0, x("ESA says Soyuz rockets trace their design to the Vostok launcher.", "La ESA dice que los cohetes Soyuz heredan su diseño del lanzador Vostok.")),
     ),
     "sources": (DAWN, HARF, GAG, SOY), "also": ()},
    {"slug": "history-saturn", "title": x("Saturn V", "Saturn V"),
     "intro": x("The tallest and most powerful rocket NASA ever flew to the Moon.", "El cohete más alto y más potente que la NASA voló a la Luna."),
     "steps": (
         (x("The numbers", "Las cifras"), x("The Saturn V stood 111 metres, 363 feet, tall and produced 34.5 million newtons, 7.6 million pounds, of thrust at launch.", "El Saturn V medía 111 metros, 363 pies, de alto y producía 34,5 millones de newtons, 7,6 millones de libras, de empuje al despegar."), ()),
         (x("November 9, 1967", "9 de noviembre de 1967"), x("The first Saturn V flew without a crew as Apollo 4. Its five F 1 engines gave 7.5 million pounds of thrust at liftoff.", "El primer Saturn V voló sin tripulación como Apollo 4. Sus cinco motores F 1 daban 7,5 millones de libras de empuje al despegar."), ()),
         (x("First with a crew", "El primero con tripulación"), x("The first crewed Saturn V flight was Apollo 8, which orbited the Moon without landing.", "El primer vuelo tripulado del Saturn V fue el Apollo 8, que orbitó la Luna sin alunizar."), ()),
         (x("May 14, 1973: the last one", "14 de mayo de 1973: el último"), x("Skylab lifted off from Pad 39A on the last Saturn V, the final flight of that rocket.", "El Skylab despegó de la plataforma 39A en el último Saturn V, el vuelo final de ese cohete."), ()),
     ),
     "quiz": (
         (x("How tall was the Saturn V?", "¿Qué altura tenía el Saturn V?"), (x("111 metres", "111 metros"), x("50 metres", "50 metros"), x("10 metres", "10 metros")), 0, x("NASA gives 111 metres, 363 feet.", "La NASA da 111 metros, 363 pies.")),
         (x("What was the first Saturn V flight?", "¿Cuál fue el primer vuelo del Saturn V?"), (x("Apollo 4, with no crew", "Apollo 4, sin tripulación"), x("Apollo 11, landing on the Moon", "Apollo 11, alunizando"), x("Skylab", "El Skylab")), 0, x("Apollo 4 flew on November 9, 1967 with no one on board.", "El Apollo 4 voló el 9 de noviembre de 1967 sin nadie a bordo.")),
         (x("What did the last Saturn V launch?", "¿Qué lanzó el último Saturn V?"), (x("The Skylab space station", "La estación espacial Skylab"), x("Apollo 17", "El Apollo 17"), x("The Space Shuttle", "El transbordador espacial")), 0, x("The last Saturn V launched Skylab on May 14, 1973.", "El último Saturn V lanzó el Skylab el 14 de mayo de 1973.")),
     ),
     "sources": (SAT, AP4, SKY), "also": ()},
    {"slug": "history-shuttle", "title": x("The Space Shuttle", "El transbordador espacial"),
     "intro": x("A winged spacecraft that launched like a rocket and landed like a plane, 135 times over 30 years.", "Una nave con alas que despegaba como un cohete y aterrizaba como un avión, 135 veces durante 30 años."),
     "steps": (
         (x("April 12, 1981: STS 1", "12 de abril de 1981: STS 1"), x("The first Space Shuttle mission launched Columbia with John Young and Robert Crippen. It landed at Edwards on April 14.", "La primera misión del transbordador lanzó el Columbia con John Young y Robert Crippen. Aterrizó en Edwards el 14 de abril."), ()),
         (x("How big it was", "Qué tan grande era"), x("NASA lists the full Space Shuttle at 184 feet, about 56 metres, in length. The orbiter itself was 122 feet long.", "La NASA da una longitud de 184 pies, unos 56 metros, para todo el transbordador. El orbitador medía 122 pies de largo."), ()),
         (x("135 missions", "135 misiones"), x("NASA says the shuttle flew 135 missions, from April 12, 1981 to the final landing on July 21, 2011.", "La NASA dice que el transbordador voló 135 misiones, desde el 12 de abril de 1981 hasta el último aterrizaje el 21 de julio de 2011."), ()),
         (x("The grand finale", "El gran final"), x("Atlantis launched on STS 135 on July 8, 2011 and landed on July 21, closing the 30 year program.", "El Atlantis despegó en STS 135 el 8 de julio de 2011 y aterrizó el 21 de julio, cerrando el programa de 30 años."), ()),
     ),
     "quiz": (
         (x("Which orbiter flew the first shuttle mission?", "¿Qué orbitador voló la primera misión del transbordador?"), (x("Columbia", "El Columbia"), x("Atlantis", "El Atlantis"), x("Endeavour", "El Endeavour")), 0, x("Columbia flew STS 1 in April 1981.", "El Columbia voló STS 1 en abril de 1981.")),
         (x("How many missions did the shuttle fly?", "¿Cuántas misiones voló el transbordador?"), (x("135", "135"), x("35", "35"), x("500", "500")), 0, x("NASA counts 135 missions from 1981 to 2011.", "La NASA cuenta 135 misiones de 1981 a 2011.")),
         (x("Which flight was the last?", "¿Cuál fue el último vuelo?"), (x("STS 135", "STS 135"), x("STS 1", "STS 1"), x("Apollo 4", "Apollo 4")), 0, x("STS 135 landed on July 21, 2011, ending the program.", "STS 135 aterrizó el 21 de julio de 2011, y terminó el programa.")),
     ),
     "sources": (STS1, STS135, SHUT, SHUTB), "also": ()},
    {"slug": "history-reuse", "title": x("Falcon 9 and Starship", "Falcon 9 y Starship"),
     "intro": x("The newest chapter is about flying the same rocket again. Here is what NASA and SpaceX say about it.", "El capítulo más reciente trata de volver a volar el mismo cohete. Esto es lo que dicen la NASA y SpaceX."),
     "steps": (
         (x("Falcon 9, built to fly again", "Falcon 9, hecho para volar otra vez"), x("NASA's Commercial Crew page lists Falcon 9 at 70 metres, 229.6 feet, tall and calls it the first orbital class rocket capable of reflight.", "La página de tripulación comercial de la NASA da al Falcon 9 una altura de 70 metros, 229,6 pies, y lo llama el primer cohete de clase orbital capaz de volver a volar."), ()),
         (x("December 21, 2015", "21 de diciembre de 2015"), x("SpaceX says a Falcon 9 first stage landed after launching the ORBCOMM 2 mission, the first recovery of an orbital class rocket.", "SpaceX dice que una primera etapa del Falcon 9 aterrizó tras lanzar la misión ORBCOMM 2, la primera recuperación de un cohete de clase orbital."), ("booster",)),
         (x("May 30, 2020: people again", "30 de mayo de 2020: personas otra vez"), x("Demo 2 launched from Launch Complex 39A. It was the first crewed flight of Falcon 9 and Crew Dragon, and the first launch of NASA astronauts from American soil on an American rocket since the shuttle ended in 2011.", "Demo 2 despegó del Complejo de Lanzamiento 39A. Fue el primer vuelo tripulado del Falcon 9 y la Crew Dragon, y el primer lanzamiento de astronautas de la NASA desde suelo estadounidense en un cohete estadounidense desde que terminó el transbordador en 2011."), ()),
         (x("Starship", "Starship"), x("NASA describes Starship, the Super Heavy booster plus the Starship spacecraft, as a fully reusable transportation system for crew and cargo. Its third integrated test flight launched on March 14, 2024 and the ship reached its expected orbit.", "La NASA describe a Starship, el propulsor Super Heavy más la nave Starship, como un sistema de transporte totalmente reutilizable para tripulación y carga. Su tercer vuelo de prueba integrado despegó el 14 de marzo de 2024 y la nave llegó a la órbita prevista."), ()),
         (x("Starship and the Moon", "Starship y la Luna"), x("For Artemis III, NASA says SpaceX will provide the Starship human landing system, which docks with Orion in lunar orbit and carries two astronauts to and from the Moon's surface.", "Para Artemis III, la NASA dice que SpaceX aportará el sistema de aterrizaje humano Starship, que se acopla con Orion en órbita lunar y lleva a dos astronautas a la superficie de la Luna y de regreso."), ()),
     ),
     "quiz": (
         (x("What did NASA call Falcon 9 on its Commercial Crew page?", "¿Cómo llamó la NASA al Falcon 9 en su página de tripulación comercial?"), (x("The first orbital class rocket capable of reflight", "El primer cohete de clase orbital capaz de volver a volar"), x("A one use rocket that is always thrown away", "Un cohete de un solo uso que siempre se desecha"), x("A solid rocket with no liquid fuel inside", "Un cohete sólido sin combustible líquido adentro")), 0, x("NASA calls it the first orbital class rocket capable of reflight.", "La NASA lo llama el primer cohete de clase orbital capaz de volver a volar.")),
         (x("What happened on December 21, 2015?", "¿Qué pasó el 21 de diciembre de 2015?"), (x("A Falcon 9 first stage landed after a launch", "Una primera etapa del Falcon 9 aterrizó tras un lanzamiento"), x("The shuttle flew its last mission to the station", "El transbordador voló su última misión a la estación"), x("Sputnik was launched into orbit around Earth", "Se lanzó el Sputnik a la órbita de la Tierra")), 0, x("SpaceX landed a first stage after the ORBCOMM 2 launch.", "SpaceX aterrizó una primera etapa tras el lanzamiento de ORBCOMM 2.")),
         (x("What will SpaceX provide for Artemis III?", "¿Qué aportará SpaceX para Artemis III?"), (x("The Starship human landing system", "El sistema de aterrizaje humano Starship"), x("The Orion capsule and its service module", "La cápsula Orion y su módulo de servicio"), x("The launch pad at Kennedy Space Center", "La plataforma de lanzamiento del Centro Espacial Kennedy")), 0, x("NASA says SpaceX will provide the Starship human landing system.", "La NASA dice que SpaceX aportará el sistema de aterrizaje humano Starship.")),
     ),
     "sources": (CCR, ORB2, DEMO2, LSP, SSF3, HLS), "also": ()},
    {"slug": "history-scale", "title": x("Famous rockets to scale", "Cohetes famosos a escala"),
     "intro": x("Five rockets side by side, drawn to the same scale from the heights NASA, ESA and the Smithsonian give.", "Cinco cohetes lado a lado, dibujados a la misma escala con las alturas que dan la NASA, la ESA y el Smithsonian."),
     "steps": (
         (x("The V 2: about 13.5 metres", "El V 2: unos 13,5 metros"), x("The small one on the left is the Smithsonian's V 2, about 13.5 metres long, the ancestor of many later rockets.", "El pequeño de la izquierda es el V 2 del Smithsonian, de unos 13,5 metros de largo, antepasado de muchos cohetes posteriores."), ()),
         (x("Soyuz FG: 49.5 metres", "Soyuz FG: 49,5 metros"), x("ESA lists the Soyuz FG at 49.5 metres, from the family that launched Gagarin.", "La ESA da al Soyuz FG 49,5 metros, de la familia que lanzó a Gagarin."), ()),
         (x("Space Shuttle: 56 metres", "Transbordador espacial: 56 metros"), x("NASA lists the full Space Shuttle at 184 feet, about 56 metres.", "La NASA da al transbordador completo 184 pies, unos 56 metros."), ()),
         (x("Falcon 9: 70 metres", "Falcon 9: 70 metros"), x("NASA lists Falcon 9 at 70 metres.", "La NASA da al Falcon 9 una altura de 70 metros."), ()),
         (x("Saturn V: 111 metres", "Saturn V: 111 metros"), x("The Saturn V towers over them all at 111 metres, 363 feet. Starship is left out because no official page we could read states its height.", "El Saturn V los supera a todos con 111 metros, 363 pies. Starship se deja fuera porque ninguna página oficial que pudimos leer indica su altura."), ()),
     ),
     "quiz": (
         (x("Which of these rockets is the tallest?", "¿Cuál de estos cohetes es el más alto?"), (x("Saturn V", "Saturn V"), x("Falcon 9", "Falcon 9"), x("Soyuz FG", "Soyuz FG")), 0, x("The Saturn V stood 111 metres tall.", "El Saturn V medía 111 metros.")),
         (x("Which is taller, Falcon 9 or the Space Shuttle?", "¿Cuál es más alto, el Falcon 9 o el transbordador?"), (x("Falcon 9, at 70 metres", "El Falcon 9, con 70 metros"), x("The Space Shuttle, at 56 metres", "El transbordador, con 56 metros"), x("They are the same", "Son iguales")), 0, x("Falcon 9 is listed at 70 metres and the shuttle at about 56.", "El Falcon 9 mide 70 metros y el transbordador unos 56.")),
         (x("How tall was the V 2?", "¿Qué altura tenía el V 2?"), (x("About 13.5 metres", "Unos 13,5 metros"), x("About 135 metres", "Unos 135 metros"), x("About 1.35 metres", "Unos 1,35 metros")), 0, x("The Smithsonian's V 2 is about 13.5 metres long.", "El V 2 del Smithsonian mide unos 13,5 metros.")),
     ),
     "sources": (V2M, SOY, SHUTB, CCR, SAT), "also": ()},
)

ES["From fire arrows to Starship: the famous rockets, and how big each one was."] = "De las flechas de fuego a Starship: los cohetes famosos y qué tan grande era cada uno."
UI_ES = {"History of rockets": "Historia de los cohetes"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "History of rockets lessons (academy_history.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-history.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
