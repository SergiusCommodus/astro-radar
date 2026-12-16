"""Astro Academy, topic 6: Mars and beyond (/academy/<slug>/, Spanish from es_site.py). Four lessons of 5 short steps, a three question quiz and a badge kept only in
this browser. Every fact is on a NASA page listed under Sources, read on the day in academy_lessons.CHECKED (research and gaps: docs/ACADEMY.md,
docs/research_mars.json). Our own words; no hyphens in copy. x(english, spanish) keeps each string beside its Spanish; the Spanish file is made from ES
(`python3 academy_mars.py --es`)."""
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
PATH = src("NASA: Mars Pathfinder and Sojourner", "NASA: Mars Pathfinder y Sojourner", "https://science.nasa.gov/mission/mars-pathfinder/")
MER = src("NASA: Spirit and Opportunity", "NASA: Spirit y Opportunity", "https://science.nasa.gov/mission/mars-exploration-rovers-spirit-and-opportunity/")
MSL = src("NASA: Curiosity", "NASA: Curiosity", "https://science.nasa.gov/mission/msl-curiosity/")
PERS = src("NASA: Perseverance", "NASA: Perseverance", "https://science.nasa.gov/mission/mars-2020-perseverance/")
INGE = src("NASA: the Ingenuity helicopter", "NASA: el helicóptero Ingenuity", "https://science.nasa.gov/mission/mars-2020-perseverance/ingenuity-mars-helicopter/")
EDL = src("NASA JPL: Perseverance landing press kit", "NASA JPL: dossier de prensa del aterrizaje de Perseverance", "https://www.jpl.nasa.gov/news/press_kits/mars_2020/landing/mission/")
TIME = src("NASA: Mars mission timeline", "NASA: cronología de misiones a Marte", "https://science.nasa.gov/planetary-science/programs/mars-exploration/mission-timeline/")
RAD = src("NASA: radiation exposure and a Mars trip", "NASA: exposición a la radiación y un viaje a Marte", "https://science.nasa.gov/resource/radiation-exposure-comparisons-with-mars-trip-calculation/")
MARS = src("NASA: Mars", "NASA: Marte", "https://science.nasa.gov/mars/")
ART = src("NASA: Artemis", "NASA: Artemis", "https://www.nasa.gov/humans-in-space/artemis/")
POD = src("NASA: Rendezvous with Mars (podcast)", "NASA: Rendezvous with Mars (pódcast)", "https://www.nasa.gov/podcasts/houston-we-have-a-podcast/rendezvous-with-mars/")
EUR = src("NASA: Europa Clipper", "NASA: Europa Clipper", "https://science.nasa.gov/mission/europa-clipper/")
CAS = src("NASA: Cassini", "NASA: Cassini", "https://science.nasa.gov/mission/cassini/")
ENC = src("NASA: Enceladus", "NASA: Encélado", "https://science.nasa.gov/saturn/moons/enceladus/")
TIT = src("NASA: Titan", "NASA: Titán", "https://science.nasa.gov/saturn/moons/titan/")
V1 = src("NASA: Voyager 1", "NASA: Voyager 1", "https://science.nasa.gov/mission/voyager/voyager-1/")
V2 = src("NASA: Voyager", "NASA: Voyager", "https://science.nasa.gov/mission/voyager/")
NH = src("NASA: New Horizons", "NASA: New Horizons", "https://science.nasa.gov/mission/new-horizons/")

DIAGRAMS = {
    "mars-rovers": ('<path d="M40 320 H320" stroke="currentColor" stroke-width="2" opacity=".35"/>'
                    + "".join(f'<g data-from="{i + 1}"><rect x="{x0}" y="{300 - h}" width="{w}" height="{h}" rx="5" ' + S + f'/><circle cx="{x0 + 8}" cy="310" r="6" ' + S + f'/><circle cx="{x0 + w - 8}" cy="310" r="6" ' + S + '/></g>'
                              for i, (x0, w, h) in enumerate(((50, 34, 16), (110, 48, 24), (184, 62, 34), (264, 62, 36)))) + '<g data-from="5"><path d="M270 240 L300 240 M285 240 V222" ' + S + '/></g>'),
    "mars-landing": ('<circle cx="180" cy="420" r="240" fill="currentColor" opacity=".12"/><g data-from="1"><path d="M150 40 C160 90 170 130 180 170" class="arc dash" ' + S + '/></g>'
                     '<g data-from="2"><circle cx="180" cy="190" r="10" ' + S + '/></g><g data-from="3"><path d="M180 200 C140 150 220 150 180 200 M165 170 L180 200 L195 170" ' + S + '/></g>'
                     '<g data-from="4"><path d="M180 240 V285 M170 285 H190" ' + S + '/><rect x="168" y="290" width="24" height="14" rx="3" ' + S + '/></g>'),
    "mars-people": ('<circle cx="70" cy="190" r="30" fill="currentColor" opacity=".25"/><circle cx="290" cy="190" r="18" fill="currentColor" opacity=".25"/>'
                    '<g data-from="2"><path d="M100 180 C160 100 230 110 268 176" class="arc" ' + S + '/></g><g data-from="3"><path d="M100 200 C160 280 230 270 268 204" class="arc dash" ' + S + '/></g>'),
    "mars-outer": ('<circle cx="60" cy="190" r="14" ' + S + '/>'
                   '<g data-from="1"><circle cx="130" cy="190" r="26" ' + S + '/></g><g data-from="2"><circle cx="200" cy="190" r="22" ' + S + '/><path d="M170 190 H230" ' + S + '/></g>'
                   '<g data-from="4"><path d="M240 190 H330 M318 178 L330 190 L318 202" ' + S + '/></g><g data-from="5"><circle cx="270" cy="250" r="6" class="dot"/></g>'),
}
LABELS = ()

LESSONS = (
    {"slug": "mars-rovers", "title": x("The Mars rovers", "Los rovers de Marte"),
     "intro": x("Five robots have driven on Mars, each bigger and bolder than the last. Here is what each one did.", "Cinco robots han rodado por Marte, cada uno más grande y atrevido que el anterior. Esto es lo que hizo cada uno."),
     "steps": (
         (x("1997: Sojourner", "1997: Sojourner"), x("Sojourner rode to Mars on the Pathfinder lander, which landed on July 4, 1997. It was the first robotic rover on Mars, weighed 23 pounds, and returned about 550 images and more than 15 chemical analyses of rock and soil.", "Sojourner viajó a Marte en el módulo Pathfinder, que aterrizó el 4 de julio de 1997. Fue el primer rover robótico en Marte, pesaba 23 libras y envió unas 550 imágenes y más de 15 análisis químicos de rocas y suelo."), ()),
         (x("2004: Spirit and Opportunity", "2004: Spirit y Opportunity"), x("Spirit landed on January 3, 2004 and Opportunity on January 24. Their rock studies showed water was long standing on the surface of Mars in ancient times. Opportunity last called Earth on June 10, 2018, in a planet wide dust storm, after driving 28.06 miles.", "Spirit aterrizó el 3 de enero de 2004 y Opportunity el 24 de enero. Sus estudios de rocas mostraron que hubo agua estable en la superficie de Marte en tiempos antiguos. Opportunity se comunicó por última vez con la Tierra el 10 de junio de 2018, en una tormenta de polvo global, tras recorrer 28,06 millas."), ()),
         (x("2012: Curiosity", "2012: Curiosity"), x("Curiosity landed on August 6, 2012 after launching on November 26, 2011. It is about the size of a small SUV, carries 17 cameras, and found long chain organic molecules in a rock sample.", "Curiosity aterrizó el 6 de agosto de 2012 tras lanzarse el 26 de noviembre de 2011. Tiene el tamaño de un SUV pequeño, lleva 17 cámaras y encontró moléculas orgánicas de cadena larga en una muestra de roca."), ()),
         (x("2021: Perseverance", "2021: Perseverance"), x("Perseverance landed on February 18, 2021 in Jezero Crater to search for signs of ancient microbial life and collect rock samples. It has collected more than two dozen. On October 11, 2026 it passed Opportunity's driving record, reaching 28.10 miles.", "Perseverance aterrizó el 18 de febrero de 2021 en el cráter Jezero para buscar señales de vida microbiana antigua y recoger muestras de roca. Ya ha recogido más de dos docenas. El 11 de octubre de 2026 superó el récord de recorrido de Opportunity, con 28,10 millas."), ()),
         (x("The helicopter", "El helicóptero"), x("Ingenuity made the first powered, controlled flight on another planet on April 19, 2021. It completed 72 flights, the last on January 18, 2024.", "Ingenuity hizo el primer vuelo propulsado y controlado en otro planeta el 19 de abril de 2021. Completó 72 vuelos, el último el 18 de enero de 2024."), ()),
     ),
     "quiz": (
         (x("Which was the first rover on Mars?", "¿Cuál fue el primer rover en Marte?"), (x("Sojourner", "Sojourner"), x("Curiosity", "Curiosity"), x("Perseverance", "Perseverance")), 0, x("Sojourner landed with Pathfinder on July 4, 1997.", "Sojourner aterrizó con Pathfinder el 4 de julio de 1997.")),
         (x("What did Spirit and Opportunity show about Mars?", "¿Qué mostraron Spirit y Opportunity sobre Marte?"), (x("Water was long standing on the surface in ancient times", "Hubo agua estable en la superficie en tiempos antiguos"), x("It has deep oceans of liquid water today", "Hoy tiene océanos profundos de agua líquida"), x("It has no rocks and never had water on it", "No tiene rocas y nunca tuvo agua")), 0, x("Their rock studies showed water was long standing in ancient times.", "Sus estudios de rocas mostraron que hubo agua estable en tiempos antiguos.")),
         (x("What did Ingenuity do?", "¿Qué hizo Ingenuity?"), (x("Made the first powered flight on another planet", "Hizo el primer vuelo propulsado en otro planeta"), x("Drove 28 miles across the Martian plains", "Condujo 28 millas por las llanuras marcianas"), x("Carried the rover down to the surface", "Llevó el rover hasta la superficie")), 0, x("It flew on April 19, 2021 and made 72 flights.", "Voló el 19 de abril de 2021 e hizo 72 vuelos.")),
     ),
     "sources": (PATH, MER, MSL, PERS, INGE), "also": ()},
    {"slug": "mars-landing", "title": x("How a landing on Mars works", "Cómo es un aterrizaje en Marte"),
     "intro": x("No one can steer the landing from Earth, so the spacecraft does it all alone. These are the steps NASA lists for Perseverance.", "Nadie puede dirigir el aterrizaje desde la Tierra, así que la nave lo hace sola. Estos son los pasos que la NASA indica para Perseverance."),
     "steps": (
         (x("Seven minutes of terror", "Siete minutos de terror"), x("Engineers call it the seven minutes of terror: about seven minutes from the top of the atmosphere until the rover sits still. The spacecraft must do it on its own because of communication delays.", "Los ingenieros lo llaman los siete minutos de terror: unos siete minutos desde lo alto de la atmósfera hasta que el rover queda quieto. La nave debe hacerlo sola por los retrasos en la comunicación."), ()),
         (x("The heat shield", "El escudo térmico"), x("The heat shield takes peak heating about 75 seconds after entry, when its outer surface reaches roughly 2,370 degrees Fahrenheit. It drops away about 20 seconds after the parachute opens.", "El escudo térmico soporta el calor máximo unos 75 segundos después de la entrada, cuando su superficie exterior llega a unos 2.370 grados Fahrenheit. Se desprende unos 20 segundos después de abrirse el paracaídas."), ()),
         (x("The parachute", "El paracaídas"), x("The parachute is 70.5 feet across. It opens about 240 seconds after entry, at about 7 miles up and roughly 940 miles per hour.", "El paracaídas mide 70,5 pies de ancho. Se abre unos 240 segundos después de la entrada, a unas 7 millas de altura y unas 940 millas por hora."), ()),
         (x("The sky crane", "La grúa celeste"), x("The descent stage hovers about 65 feet up and lowers the rover on nylon cords 25 feet long. After touchdown, blades cut the cords and the stage flies off.", "La etapa de descenso se mantiene a unos 65 pies de altura y baja el rover con cuerdas de nailon de 25 pies. Tras el contacto con el suelo, unas cuchillas cortan las cuerdas y la etapa se aleja volando."), ()),
         (x("News that is already old", "Noticias que ya son viejas"), x("Signals take time to cross from Mars. At Perseverance's landing, events on the spacecraft had happened 11 minutes and 22 seconds before the times NASA listed for Earth.", "Las señales tardan en llegar desde Marte. En el aterrizaje de Perseverance, los hechos en la nave habían ocurrido 11 minutos y 22 segundos antes de las horas que la NASA daba para la Tierra."), ()),
     ),
     "quiz": (
         (x("Why can the landing not be steered from Earth?", "¿Por qué no se puede dirigir el aterrizaje desde la Tierra?"), (x("Signals take too long to cross", "Las señales tardan demasiado en cruzar"), x("Nobody on Earth is watching the landing", "Nadie en la Tierra está mirando el aterrizaje"), x("The rover has no computer to steer with", "El rover no tiene computadora para guiarse")), 0, x("Because of communication delays the spacecraft must do it on its own.", "Por los retrasos en la comunicación la nave debe hacerlo sola.")),
         (x("What slows the rover first, after the heat shield?", "¿Qué frena al rover después del escudo térmico?"), (x("The parachute", "El paracaídas"), x("Wheels", "Las ruedas"), x("A runway", "Una pista")), 0, x("The 70.5 foot parachute opens next.", "Luego se abre el paracaídas de 70,5 pies.")),
         (x("How does the rover reach the ground?", "¿Cómo llega el rover al suelo?"), (x("Lowered on cords from a hovering stage", "Bajado con cuerdas desde una etapa en vuelo estacionario"), x("It rolls down a long ramp from the orbiter", "Baja rodando por una rampa larga desde el orbitador"), x("It is dropped from 7 miles up onto airbags", "Cae desde 7 millas de altura sobre bolsas de aire")), 0, x("The sky crane hovers about 65 feet up and lowers the rover.", "La grúa celeste se mantiene a unos 65 pies y baja el rover.")),
     ),
     "sources": (EDL,), "also": ()},
    {"slug": "mars-people", "title": x("Getting people to Mars", "Llevar personas a Marte"),
     "intro": x("A trip with people is far harder than one with a rover. Here is what NASA says about timing, time away and radiation.", "Un viaje con personas es mucho más difícil que uno con un rover. Esto es lo que dice la NASA sobre los tiempos, la duración y la radiación."),
     "steps": (
         (x("A window every 26 months", "Una ventana cada 26 meses"), x("Earth and Mars line up for the most energy efficient trip about once every 26 months. Perseverance launched on July 30, 2020 and landed on February 18, 2021, a cruise of about 200 days.", "La Tierra y Marte se alinean para el viaje más eficiente en energía más o menos cada 26 meses. Perseverance se lanzó el 30 de julio de 2020 y aterrizó el 18 de febrero de 2021, un viaje de unos 200 días."), ()),
         (x("About 860 days away", "Unos 860 días fuera"), x("A NASA reference mission for people has a 180 day trip to Mars, a 500 day stay and a 180 day return, about 860 days in total. A NASA podcast gave a longer range, about 900 to 1,100 days.", "Una misión de referencia de la NASA para personas tiene un viaje de 180 días a Marte, una estancia de 500 días y un regreso de 180 días, unos 860 días en total. Un pódcast de la NASA dio un rango mayor, de unos 900 a 1.100 días."), ()),
         (x("Radiation", "Radiación"), x("Measurements by Curiosity's radiation detector suggest a full Mars expedition would expose astronauts to about 1 sievert of radiation, in roughly equal parts across the trip out, the stay and the return.", "Las mediciones del detector de radiación de Curiosity sugieren que una expedición completa a Marte expondría a los astronautas a cerca de 1 sievert de radiación, en partes más o menos iguales entre el viaje de ida, la estancia y el regreso."), ()),
         (x("Robots go first", "Los robots van primero"), x("NASA calls Mars its horizon goal for human exploration. It says Mars is inhospitable to humans, so robots go first, and that Perseverance and the Mars Reconnaissance Orbiter are pathfinders for getting astronauts to the surface.", "La NASA llama a Marte su meta en el horizonte para la exploración humana. Dice que Marte es inhóspito para los humanos, así que los robots van primero, y que Perseverance y el Mars Reconnaissance Orbiter abren camino para llevar astronautas a la superficie."), ()),
         (x("The Moon comes first", "Primero la Luna"), x("NASA's Artemis page describes the Moon as groundwork for the first crewed missions to Mars. Artemis II flew around the Moon in April 2026, and Artemis IV, planned for 2028, is to bring the first crewed landing.", "La página de Artemis de la NASA describe a la Luna como la base para las primeras misiones tripuladas a Marte. Artemis II voló alrededor de la Luna en abril de 2026, y Artemis IV, prevista para 2028, llevará el primer alunizaje tripulado."), ()),
     ),
     "quiz": (
         (x("How often does the best Mars trip window open?", "¿Cada cuánto se abre la mejor ventana para viajar a Marte?"), (x("About every 26 months", "Más o menos cada 26 meses"), x("Every month", "Cada mes"), x("Every 10 years", "Cada 10 años")), 0, x("Earth and Mars line up about once every 26 months.", "La Tierra y Marte se alinean más o menos cada 26 meses.")),
         (x("About how long is NASA's reference trip for people?", "¿Cuánto dura aproximadamente el viaje de referencia de la NASA para personas?"), (x("About 860 days", "Unos 860 días"), x("About 8 days", "Unos 8 días"), x("About 86 hours", "Unas 86 horas")), 0, x("180 days out, 500 on Mars and 180 back.", "180 días de ida, 500 en Marte y 180 de regreso.")),
         (x("Why do robots go first?", "¿Por qué van primero los robots?"), (x("Mars is inhospitable to humans", "Marte es inhóspito para los humanos"), x("Robots are cheaper than rockets", "Los robots son más baratos que los cohetes"), x("Humans are not allowed", "Los humanos no tienen permiso")), 0, x("NASA says Mars is inhospitable to humans, so robots go first.", "La NASA dice que Marte es inhóspito para los humanos, así que los robots van primero.")),
     ),
     "sources": (TIME, RAD, MARS, ART, POD), "also": ()},
    {"slug": "mars-outer", "title": x("The outer planets and their moons", "Los planetas exteriores y sus lunas"),
     "intro": x("Beyond Mars the planets are gas and ice giants. The most exciting places there are small, icy moons.", "Más allá de Marte los planetas son gigantes de gas y hielo. Los lugares más emocionantes son lunas pequeñas y heladas."),
     "steps": (
         (x("Europa and its ocean", "Europa y su océano"), x("Scientists think a saltwater ocean lies under Europa's icy surface, possibly holding more than twice as much liquid water as all of Earth's oceans combined. Europa Clipper launched on October 14, 2024, reaches Jupiter in April 2030 and will make 49 close flybys of Europa.", "Los científicos creen que bajo la superficie helada de Europa hay un océano de agua salada, que podría tener más del doble del agua líquida de todos los océanos de la Tierra juntos. Europa Clipper se lanzó el 14 de octubre de 2024, llega a Júpiter en abril de 2030 y hará 49 sobrevuelos cercanos de Europa."), ()),
         (x("Saturn and Cassini", "Saturno y Cassini"), x("Cassini launched on October 15, 1997, was the first spacecraft to orbit Saturn, spent 13 years in the Saturn system, and ended by plunging into Saturn on September 15, 2017.", "Cassini se lanzó el 15 de octubre de 1997, fue la primera nave en orbitar Saturno, pasó 13 años en el sistema de Saturno y terminó al sumergirse en Saturno el 15 de septiembre de 2017."), ()),
         (x("Enceladus erupts", "Encélado hace erupción"), x("In 2005 Cassini found that Enceladus, a moon about 310 miles wide, erupts icy plumes at about 800 miles per hour from tiger stripe fractures, and hides a global ocean.", "En 2005 Cassini descubrió que Encélado, una luna de unas 310 millas de ancho, lanza chorros de hielo a unas 800 millas por hora desde las fracturas llamadas rayas de tigre, y oculta un océano global."), ()),
         (x("Titan", "Titán"), x("Titan is Saturn's largest moon and the only moon with a thick atmosphere. Its surface has rivers, lakes and seas of methane and ethane. NASA's Dragonfly rotorcraft is scheduled to launch there in 2028.", "Titán es la luna más grande de Saturno y la única con una atmósfera densa. Su superficie tiene ríos, lagos y mares de metano y etano. El rotor Dragonfly de la NASA está programado para lanzarse hacia allí en 2028."), ()),
         (x("Voyager and New Horizons", "Voyager y New Horizons"), x("Voyager 2 launched on August 20, 1977 and flew past Jupiter, Saturn, Uranus and Neptune. Voyager 1 entered interstellar space on August 25, 2012. New Horizons passed about 4,800 miles above Pluto on July 14, 2015.", "Voyager 2 se lanzó el 20 de agosto de 1977 y pasó junto a Júpiter, Saturno, Urano y Neptuno. Voyager 1 entró en el espacio interestelar el 25 de agosto de 2012. New Horizons pasó a unas 4.800 millas sobre Plutón el 14 de julio de 2015."), ()),
     ),
     "quiz": (
         (x("What do scientists think lies under Europa's ice?", "¿Qué creen los científicos que hay bajo el hielo de Europa?"), (x("A saltwater ocean", "Un océano de agua salada"), x("Solid rock only", "Solo roca sólida"), x("A thick atmosphere", "Una atmósfera densa")), 0, x("NASA says a saltwater ocean may hold more than twice Earth's ocean water.", "La NASA dice que un océano de agua salada podría tener más del doble del agua de los océanos de la Tierra.")),
         (x("What does Titan have that no other moon has?", "¿Qué tiene Titán que ninguna otra luna tiene?"), (x("A thick atmosphere", "Una atmósfera densa"), x("A thin ring around it", "Un anillo delgado a su alrededor"), x("A rover on its surface", "Un rover en su superficie")), 0, x("Titan is the only moon with a thick atmosphere.", "Titán es la única luna con una atmósfera densa.")),
         (x("Which spacecraft passed Pluto in 2015?", "¿Qué nave pasó junto a Plutón en 2015?"), (x("New Horizons", "New Horizons"), x("Cassini", "Cassini"), x("Voyager 2", "Voyager 2")), 0, x("New Horizons passed about 4,800 miles above Pluto on July 14, 2015.", "New Horizons pasó a unas 4.800 millas sobre Plutón el 14 de julio de 2015.")),
     ),
     "sources": (EUR, CAS, ENC, TIT, V1, V2, NH), "also": ()},
)

ES["Rovers, landings, a trip with people, and the icy moons of the outer planets."] = "Rovers, aterrizajes, un viaje con personas y las lunas heladas de los planetas exteriores."
UI_ES = {"Mars and beyond": "Marte y más allá"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Mars and beyond lessons (academy_mars.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-mars.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
