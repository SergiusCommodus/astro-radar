"""Astro Academy, topic: Spacewalks and working in space (/academy/<slug>/, Spanish from es_site.py). Five lessons of 6 short steps, a three question quiz and a badge
kept only in this browser. Every fact is from a NASA or ESA page named under Sources and read on 14 December 2026 (docs/research_spacewalks.json). Gaps, left out on purpose:
the date of the longest spacewalk (NASA's own page gives two dates); the training ratio is NASA's lab sheet only (7 hours in the pool per hour of spacewalk), the podcast's
roughly equal pool session length is stated apart; the 286 count is NASA's blog and its page also says over 280; Leonov's walk time is ESA's wording; no
JAXA or CSA page, no suit battery hours, no Quest camp out prebreathe, no pistol grip tool and no Canadarm2 details beyond its foot restraint were read, so none is used.
Several NASA pages (what is a spacewalk, the EMU page, the NBL page) answered 404. Our own words; no hyphens in copy.
x(english, spanish) keeps its Spanish; the Spanish file is made from ES (`python3 academy_spacewalks.py --es`)."""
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
LIST = src("NASA: International Space Station spacewalks", "NASA: caminatas espaciales de la Estación Espacial Internacional", "https://www.nasa.gov/international-space-station/space-station-spacewalks/")
WALK = src("NASA: Walking in space", "NASA: Caminar en el espacio", "https://www.nasa.gov/gallery/walking-in-space/")
ESAHIST = src("ESA: EVA, a chronology of Europeans walking in space", "ESA: EVA, una cronología de europeos caminando en el espacio", "https://www.esa.int/articles/about-us/who-we-are/history/eva-a-chronology-of-europeans-walking-in-space")
B_NOV = src("NASA: Astronauts suit up for final power upgrade spacewalk (5 November 2026)", "NASA: Astronautas se preparan para la última caminata de mejora de energía (5 de noviembre de 2026)", "https://www.nasa.gov/blogs/spacestation/2026/11/05/astronauts-suit-up-for-final-power-upgrade-spacewalk/")
B_JUN = src("NASA: Astronauts prepare to exit station for robotics repair spacewalk (30 June 2026)", "NASA: Astronautas se preparan para salir de la estación en una caminata de reparación robótica (30 de junio de 2026)", "https://www.nasa.gov/blogs/spacestation/2026/06/30/astronauts-prepare-to-exit-station-for-robotics-repair-spacewalk/")
B_AUG = src("NASA: NASA, ESA astronauts wrap up station spacewalk (18 August 2026)", "NASA: Astronautas de la NASA y la ESA terminan una caminata espacial (18 de agosto de 2026)", "https://www.nasa.gov/blogs/spacestation/2026/08/18/nasa-esa-astronauts-wrap-up-station-spacewalk/")
EMU = src("NASA: Extravehicular Mobility Unit fact sheet", "NASA: hoja técnica de la Unidad de Movilidad Extravehicular", "https://www.nasa.gov/wp-content/uploads/2015/07/2019_07_ea_emu.pdf")
KIDS = src("NASA: What is a spacesuit?", "NASA: ¿Qué es un traje espacial?", "https://www.nasa.gov/learning-resources/for-kids-and-students/what-is-a-spacesuit-2/")
NBLPDF = src("NASA: Diving down deep, a lab activity about the NBL", "NASA: Diving down deep, una actividad de laboratorio sobre el NBL", "https://www.nasa.gov/wp-content/uploads/2021/06/739531main_ap_ed_chem_divingdowndeep.pdf")
NBLHIST = src("NASA: Building on a mission, neutral buoyancy facilities", "NASA: Building on a mission, instalaciones de flotabilidad neutra", "https://www.nasa.gov/history/building-on-a-mission-neutral-buoyancy-facilities-for-spacewalk-training/")
POOL = src("NASA: The astronaut training pool", "NASA: La piscina de entrenamiento de astronautas", "https://www.nasa.gov/podcasts/curious-universe/the-astronaut-training-pool/")
PESQ = src("ESA: Spacewalk overview (Thomas Pesquet)", "ESA: Resumen de una caminata espacial (Thomas Pesquet)", "https://blogs.esa.int/thomas-pesquet/2017/01/11/spacewalk-overview/")
PEAKE = src("ESA: Tim Peake's spacewalk overview", "ESA: Resumen de la caminata espacial de Tim Peake", "https://blogs.esa.int/tim-peake/2016/01/07/tim-peakes-spacewalk-overview/")
GERST = src("ESA: How to get rid of nitrogen (Alexander Gerst)", "ESA: Cómo eliminar el nitrógeno (Alexander Gerst)", "https://blogs.esa.int/alexander-gerst/2014/10/07/how-to-get-rid-of-nitrogen/")

DIAGRAMS = {
    "walk-why": ('<rect x="130" y="170" width="100" height="40" rx="6" ' + S + '/><g data-from="1"><path d="M110 190 H130 M230 190 H250" ' + S + '/><rect x="40" y="170" width="70" height="40" rx="6" class="arc" ' + S + '/><rect x="250" y="170" width="70" height="40" rx="6" class="arc" ' + S + '/></g>'
                 '<g data-from="2"><circle cx="70" cy="90" r="9" class="dot"/><circle cx="110" cy="90" r="9" class="dot"/><circle cx="150" cy="90" r="9" class="dot"/><circle cx="190" cy="90" r="9" class="dot"/></g>'
                 '<g data-from="3"><circle cx="280" cy="90" r="22" ' + S + '/><path d="M258 90 H302" class="arc" ' + S + '/></g><g data-from="4"><path d="M170 230 V270 M150 250 H190" class="arc" ' + S + '/></g>'
                 '<g data-from="5"><rect x="60" y="290" width="60" height="26" rx="4" ' + S + '/><rect x="130" y="290" width="60" height="26" rx="4" ' + S + '/></g><g data-from="6"><path d="M230 300 H300 M284 286 l16 14 l-16 14" ' + S + '/></g>'),
    "walk-suit": ('<g data-from="1"><circle cx="180" cy="90" r="30" ' + S + '/></g><g data-from="2"><rect x="140" y="124" width="80" height="110" rx="16" ' + S + '/></g><g data-from="3"><rect x="228" y="130" width="40" height="90" rx="8" class="arc" ' + S + '/></g>'
                  '<g data-from="4"><path d="M150 150 C165 170 195 130 210 150 M150 180 C165 200 195 160 210 180" class="arc" ' + S + '/></g><g data-from="5"><path d="M150 234 V290 M210 234 V290" ' + S + '/><path d="M110 150 L140 180 M250 150 L220 180" ' + S + '/></g>'
                  '<g data-from="6"><path d="M168 86 H192" class="arc" ' + S + '/><circle cx="90" cy="300" r="9" class="dot"/></g>'),
    "walk-train": ('<rect x="40" y="130" width="280" height="150" rx="12" ' + S + '/><g data-from="1"><path d="M50 160 C90 150 130 170 170 160 C210 150 250 170 310 160" class="arc" ' + S + '/></g><g data-from="2"><circle cx="110" cy="215" r="14" ' + S + '/></g>'
                   '<g data-from="3"><path d="M200 200 H280 V250 H200 Z" ' + S + '/></g><g data-from="4"><circle cx="150" cy="250" r="6" class="dot"/><circle cx="130" cy="262" r="6" class="dot"/><circle cx="90" cy="262" r="6" class="dot"/></g>'
                   '<g data-from="5"><rect x="60" y="60" width="14" height="50" class="arc" ' + S + '/><rect x="90" y="60" width="14" height="50" class="arc" ' + S + '/><rect x="120" y="60" width="14" height="50" class="arc" ' + S + '/></g><g data-from="6"><path d="M200 80 H300" ' + S + '/><path d="M200 100 H260" class="arc dash" ' + S + '/></g>'),
    "walk-out": ('<g data-from="1"><circle cx="180" cy="60" r="26" ' + S + '/></g><g data-from="2"><rect x="40" y="130" width="90" height="70" rx="8" ' + S + '/><path d="M130 165 H170" class="arc dash" ' + S + '/></g><g data-from="3"><rect x="230" y="130" width="90" height="70" rx="8" class="arc" ' + S + '/></g>'
                 '<g data-from="4"><path d="M130 190 C170 240 210 240 250 200" class="arc dash" ' + S + '/><circle cx="250" cy="200" r="6" class="dot"/></g><g data-from="5"><path d="M60 290 H300" ' + S + '/><circle cx="110" cy="290" r="7" class="dot"/><circle cx="200" cy="290" r="7" class="dot"/></g>'
                 '<g data-from="6"><circle cx="270" cy="270" r="18" ' + S + '/><path d="M252 270 H288" class="arc" ' + S + '/></g>'),
    "walk-day": ('<circle cx="180" cy="190" r="70" ' + S + '/><g data-from="1"><path d="M180 120 A70 70 0 0 1 180 260" class="arc" ' + S + '/></g><g data-from="2"><path d="M60 40 H120 M60 60 H100" ' + S + '/></g><g data-from="3"><rect x="240" y="40" width="70" height="40" rx="6" ' + S + '/><path d="M250 56 H300 M250 68 H280" class="arc" ' + S + '/></g>'
                '<g data-from="4"><path d="M100 300 C110 280 130 280 140 300" ' + S + '/></g><g data-from="5"><path d="M60 330 H300" ' + S + '/><circle cx="60" cy="330" r="6" class="dot"/><circle cx="300" cy="330" r="6" class="dot"/></g><g data-from="6"><circle cx="270" cy="300" r="14" ' + S + '/><circle cx="270" cy="300" r="4" class="dot"/></g>'),
}
LABELS = ()


def _l(slug, title, intro, steps, quiz, srcs):
    return {"slug": slug, "title": title, "intro": intro, "steps": steps, "quiz": quiz, "sources": srcs, "also": ()}


LESSONS = (
    _l("walk-why", x("Why people step outside the station", "Por qué las personas salen de la estación"),
       x("Spacewalks are work trips: fixing, building and upgrading things that cannot be reached from inside.", "Las caminatas espaciales son viajes de trabajo: arreglar, construir y mejorar cosas a las que no se llega desde dentro."),
       ((x("Station upkeep", "Mantenimiento de la estación"), x("NASA lists spacewalks at the International Space Station since December 1998. It says they support station maintenance and assembly.", "La NASA enumera las caminatas espaciales en la Estación Espacial Internacional desde diciembre de 1998. Dice que apoyan el mantenimiento y el montaje de la estación."), ()),
        (x("A long list", "Una lista larga"), x("A NASA blog called the walk on 5 November 2026 the 286th spacewalk supporting station assembly, maintenance and upgrades.", "Un blog de la NASA llamó a la caminata del 5 de noviembre de 2026 la caminata número 286 que apoya el montaje, el mantenimiento y las mejoras de la estación."), ()),
        (x("Beyond the station", "Más allá de la estación"), x("NASA says spacewalks have been used for repairs and construction, such as servicing Hubble, and for retrieving satellites. ESA adds freeing a stuck solar panel on Skylab.", "La NASA dice que las caminatas espaciales se han usado para reparar y construir, como el mantenimiento del Hubble, y para recuperar satélites. La ESA añade liberar un panel solar atascado del Skylab."), ()),
        (x("Fixing the robot arm", "Arreglar el brazo robótico"), x("The Canadarm2 robot arm had a problem on 27 May 2026. On 30 June two astronauts walked out to replace its wrist joint with a spare already on the station.", "El brazo robótico Canadarm2 tuvo un problema el 27 de mayo de 2026. El 30 de junio dos astronautas salieron a cambiar su articulación de muñeca por una de repuesto que ya estaba en la estación."), ()),
        (x("More power", "Más energía"), x("The walk on 5 November 2026 was to install the eighth and final roll out solar array. NASA says the extra power supports key station jobs, including its safe, controlled deorbit.", "La caminata del 5 de noviembre de 2026 era para instalar el octavo y último panel solar enrollable. La NASA dice que la energía extra apoya tareas clave de la estación, incluida su caída controlada y segura."), ()),
        (x("Work that runs long", "Trabajo que se alarga"), x("On 18 August 2026 a crew removed a failed antenna in 6 hours 23 minutes. Cable and bolt work took longer than planned, so the new antenna had to wait for a later walk.", "El 18 de agosto de 2026 una tripulación quitó una antena averiada en 6 horas 23 minutos. El trabajo con cables y tornillos tomó más de lo planeado, así que la antena nueva tuvo que esperar a otra caminata."), ())),
       ((x("What do NASA's pages say spacewalks at the station support?", "¿Qué dicen las páginas de la NASA que apoyan las caminatas en la estación?"), (x("Maintenance and assembly", "Mantenimiento y montaje"), x("Only filming", "Solo filmar"), x("Only training", "Solo entrenamiento")), 0, x("Step 1 says maintenance and assembly.", "El paso 1 dice mantenimiento y montaje.")),
        (x("What did the walk on 30 June 2026 replace?", "¿Qué cambió la caminata del 30 de junio de 2026?"), (x("A wrist joint on Canadarm2", "Una articulación de muñeca de Canadarm2"), x("A window", "Una ventana"), x("A whole module", "Un módulo entero")), 0, x("The spare wrist joint was already on the station.", "La articulación de repuesto ya estaba en la estación.")),
        (x("Why did the new antenna wait for a later walk?", "¿Por qué la antena nueva esperó a otra caminata?"), (x("Cable and bolt work ran longer than planned", "El trabajo con cables y tornillos tomó más de lo planeado"), x("The antenna was lost during the earlier walk", "La antena se perdió durante la caminata anterior"), x("The crew went home early for the holidays", "La tripulación volvió a casa antes por las fiestas")), 0, x("That work took longer, so the install moved.", "Ese trabajo tomó más tiempo, así que la instalación se movió."))),
       (LIST, WALK, ESAHIST, B_NOV, B_JUN, B_AUG)),
    _l("walk-suit", x("The suit is a one person spacecraft", "El traje es una nave para una sola persona"),
       x("A spacewalk suit gives an astronaut air, warmth, cooling and a way to talk, all in one outfit.", "Un traje para caminatas espaciales da aire, abrigo, enfriamiento y una forma de hablar, todo en una sola prenda."),
       ((x("The EMU", "El EMU"), x("The suit used on the station is called the EMU, short for Extravehicular Mobility Unit. NASA describes it as really a one person spacecraft.", "El traje usado en la estación se llama EMU, por Unidad de Movilidad Extravehicular. La NASA lo describe como una nave espacial para una sola persona."), ()),
        (x("Layers and temperatures", "Capas y temperaturas"), x("The flexible parts have several layers, and each has a job, like holding oxygen in or stopping dust impacts. In orbit it can be as cold as minus 250 degrees Fahrenheit or as hot as 250 in sunlight.", "Las partes flexibles tienen varias capas, y cada una tiene un trabajo, como retener el oxígeno o frenar impactos de polvo. En órbita puede hacer hasta menos 250 grados Fahrenheit o hasta 250 bajo el sol."), ()),
        (x("The backpack", "La mochila"), x("The backpack stores breathing oxygen and removes the carbon dioxide you breathe out. It also supplies electricity and holds a tank of cooling water, and a fan moves the oxygen around.", "La mochila guarda el oxígeno para respirar y quita el dióxido de carbono que exhalas. También da electricidad y lleva un tanque de agua para enfriar, y un ventilador mueve el oxígeno."), ()),
        (x("A cooling garment", "Una prenda de enfriamiento"), x("Under the suit the astronaut wears a stretchy mesh garment with water tubes. Water flows through it to carry heat away from the body, everywhere except the head, hands and feet.", "Debajo del traje el astronauta usa una prenda elástica de malla con tubos de agua. El agua corre por ella y se lleva el calor del cuerpo, en todas partes menos en la cabeza, las manos y los pies."), ()),
        (x("Helmet and fit", "Casco y ajuste"), x("The helmet and visor protect the head, give a wide view and shield the eyes from sunlight. The torso, arms and gloves come in three sizes that are mixed to fit each astronaut.", "El casco y la visera protegen la cabeza, dan una vista amplia y protegen los ojos del sol. El torso, los brazos y los guantes vienen en tres tallas que se combinan para ajustarse a cada astronauta."), ()),
        (x("Drink and talk", "Beber y hablar"), x("Inside the suit is a drink bag with 21 ounces of water. A cap with earphones and a microphone, called the Snoopy Cap, lets the astronaut talk with the crew and hear warning tones.", "Dentro del traje hay una bolsa de bebida con 21 onzas de agua. Una gorra con auriculares y micrófono, llamada Snoopy Cap, deja que el astronauta hable con la tripulación y oiga tonos de aviso."), ())),
       ((x("What does NASA call the EMU?", "¿Cómo llama la NASA al EMU?"), (x("A one person spacecraft", "Una nave para una sola persona"), x("A space tent", "Una carpa espacial"), x("A rocket stage", "Una etapa de cohete")), 0, x("Step 1 gives NASA's own description.", "El paso 1 da la descripción de la propia NASA.")),
        (x("What does the backpack do with the air you breathe out?", "¿Qué hace la mochila con el aire que exhalas?"), (x("Removes the carbon dioxide", "Quita el dióxido de carbono"), x("Turns it into drinking water for the crew", "Lo convierte en agua potable para la tripulación"), x("Sends it all out into space", "Lo envía todo al espacio")), 0, x("Step 3 says it removes exhaled carbon dioxide.", "El paso 3 dice que quita el dióxido de carbono exhalado.")),
        (x("What carries heat away in the cooling garment?", "¿Qué se lleva el calor en la prenda de enfriamiento?"), (x("Water flowing through tubes", "Agua que corre por tubos"), x("Ice packs", "Bolsas de hielo"), x("Cold air only", "Solo aire frío")), 0, x("Step 4 says water flows through tubes in the garment.", "El paso 4 dice que el agua corre por tubos en la prenda."))),
       (EMU, KIDS)),
    _l("walk-train", x("Practicing in a giant pool", "Practicar en una piscina gigante"),
       x("Astronauts rehearse spacewalks underwater, where heavy things feel almost weightless.", "Los astronautas ensayan las caminatas bajo el agua, donde las cosas pesadas se sienten casi sin peso."),
       ((x("The pool", "La piscina"), x("NASA's Neutral Buoyancy Laboratory in Houston is 202 feet long, 102 feet wide and 40 feet deep. It holds about 6.2 million gallons and was dedicated on 19 May 1997.", "El Laboratorio de Flotabilidad Neutra de la NASA en Houston mide 202 pies de largo, 102 de ancho y 40 de profundidad. Contiene unos 6.2 millones de galones y se inauguró el 19 de mayo de 1997."), ()),
        (x("Neutral buoyancy", "Flotabilidad neutra"), x("With weights and floats, a person or object can neither sink nor rise. NASA says this feels like weightlessness, so heavy objects are easy to move.", "Con pesas y flotadores, una persona o un objeto no se hunde ni sube. La NASA dice que se siente como la ausencia de peso, así que los objetos pesados se mueven con facilidad."), ()),
        (x("It started in 1966", "Empezó en 1966"), x("Neutral buoyancy training began in 1966. Buzz Aldrin was the first astronaut to train this way, for Gemini XII.", "El entrenamiento en flotabilidad neutra empezó en 1966. Buzz Aldrin fue el primer astronauta en entrenar así, para Gemini XII."), ()),
        (x("A heavy suit and helpers", "Un traje pesado y ayudantes"), x("Trainees wear pressurized EMU suits that weigh about 280 pounds out of the water. At least four support divers help them.", "Los astronautas en entrenamiento usan trajes EMU presurizados que pesan unas 280 libras fuera del agua. Los ayudan al menos cuatro buzos de apoyo."), ()),
        (x("Full size practice", "Práctica a tamaño real"), x("Full scale copies of station parts sit underwater for practice. A practice walk runs about six hours, close to a real one, and suiting up takes about 45 minutes.", "Hay copias a tamaño real de partes de la estación bajo el agua para practicar. Una caminata de práctica dura unas seis horas, parecido a una real, y ponerse el traje toma unos 45 minutos."), ()),
        (x("Hours of practice", "Horas de práctica"), x("A NASA lab sheet says that for each hour of a real spacewalk, the dive team spends seven hours training in the water. On a training day astronauts normally spend up to six hours in the pool in a row.", "Una hoja de laboratorio de la NASA dice que por cada hora de una caminata real, el equipo de buceo pasa siete horas entrenando en el agua. En un día de entrenamiento los astronautas suelen pasar hasta seis horas seguidas en la piscina."), ())),
       ((x("Who was the first astronaut to train in neutral buoyancy?", "¿Quién fue el primer astronauta en entrenar en flotabilidad neutra?"), (x("Buzz Aldrin", "Buzz Aldrin"), x("Neil Armstrong", "Neil Armstrong"), x("Alan Shepard", "Alan Shepard")), 0, x("Step 3 says Aldrin, for Gemini XII.", "El paso 3 dice Aldrin, para Gemini XII.")),
        (x("Why are heavy objects easy to move in the pool?", "¿Por qué los objetos pesados se mueven con facilidad en la piscina?"), (x("Neutral buoyancy feels like weightlessness", "La flotabilidad neutra se siente como no tener peso"), x("The water is very warm", "El agua está muy tibia"), x("The objects are empty", "Los objetos están vacíos")), 0, x("Step 2 explains it.", "El paso 2 lo explica.")),
        (x("How long does a practice walk in the pool run?", "¿Cuánto dura una caminata de práctica en la piscina?"), (x("About six hours", "Unas seis horas"), x("About ten minutes", "Unos diez minutos"), x("About three days", "Unos tres días")), 0, x("Step 5 says about six hours.", "El paso 5 dice unas seis horas."))),
       (NBLPDF, NBLHIST, POOL, EMU)),
    _l("walk-out", x("Out the hatch: air, airlocks and tethers", "Por la escotilla: aire, esclusas y amarres"),
       x("Before the hatch opens, the crew gets rid of nitrogen, lowers the pressure and clips on.", "Antes de abrir la escotilla, la tripulación elimina el nitrógeno, baja la presión y se amarra."),
       ((x("Breathing pure oxygen", "Respirar oxígeno puro"), x("Before a spacewalk astronauts breathe pure oxygen for two hours. This is called prebreathing, and it purges nitrogen from the body to avoid decompression sickness.", "Antes de una caminata espacial los astronautas respiran oxígeno puro durante dos horas. Se llama prerrespiración, y saca el nitrógeno del cuerpo para evitar la enfermedad por descompresión."), ()),
        (x("Lower pressure suits", "Trajes de menor presión"), x("EMU suits are kept at a lower pressure than the station, which is why prebreathing can start up to two hours before going outside.", "Los trajes EMU se mantienen a una presión menor que la de la estación, y por eso la prerrespiración puede empezar hasta dos horas antes de salir."), ()),
        (x("The airlock", "La esclusa de aire"), x("An airlock is a small room between the inside and outer space. The crew enters the Quest airlock and the pressure is lowered. After the walk it takes about five minutes to bring the pressure back.", "Una esclusa de aire es un cuarto pequeño entre el interior y el espacio exterior. La tripulación entra a la esclusa Quest y se baja la presión. Después de la caminata toma unos cinco minutos volver a subirla."), ()),
        (x("Two doors out", "Dos puertas de salida"), x("NASA says spacewalks in its EMU suits start from the Quest airlock. Russian Orlan suits are staged from the airlock on the Poisk module instead.", "La NASA dice que las caminatas con sus trajes EMU empiezan en la esclusa Quest. Los trajes rusos Orlan salen de la esclusa del módulo Poisk."), ()),
        (x("Always clipped on", "Siempre amarrados"), x("A tether is a line that keeps an astronaut or a tool from floating away. Spacewalkers must always stay clipped to set supports on the station, like rock climbers, and even tools are tethered to the suit.", "Un amarre es una cuerda que evita que un astronauta o una herramienta salga flotando. Los caminantes espaciales deben estar siempre sujetos a soportes fijos de la estación, como escaladores, e incluso las herramientas van amarradas al traje."), ()),
        (x("Moving and backup", "Moverse y respaldo"), x("Spacewalkers move along handrails, hand over hand, and work from foot restraints. Their backpack also holds SAFER, a backup system that can push them if they ever come loose.", "Los caminantes espaciales se mueven por pasamanos, mano sobre mano, y trabajan desde sujetapiés. Su mochila también lleva el SAFER, un sistema de respaldo que puede impulsarlos si alguna vez se sueltan."), ())),
       ((x("Why do astronauts breathe pure oxygen first?", "¿Por qué los astronautas respiran oxígeno puro primero?"), (x("To purge nitrogen and avoid decompression sickness", "Para sacar el nitrógeno y evitar la enfermedad por descompresión"), x("To keep their bodies warm before they step into the cold", "Para mantener el cuerpo caliente antes de salir al frío"), x("To save water that the station needs for drinking", "Para ahorrar agua que la estación necesita para beber")), 0, x("Step 1 explains the reason.", "El paso 1 explica la razón.")),
        (x("From which airlock do EMU spacewalks start?", "¿De qué esclusa salen las caminatas con trajes EMU?"), (x("Quest", "Quest"), x("Poisk", "Poisk"), x("Hubble", "Hubble")), 0, x("Step 4 says the Quest airlock.", "El paso 4 dice la esclusa Quest.")),
        (x("What does a tether do?", "¿Qué hace un amarre?"), (x("Keeps a person or tool from floating away", "Evita que una persona o herramienta salga flotando"), x("Makes oxygen", "Hace oxígeno"), x("Cools the suit", "Enfría el traje")), 0, x("Step 5 says spacewalkers always stay clipped on.", "El paso 5 dice que los caminantes espaciales siempre van sujetos."))),
       (GERST, PESQ, LIST, WALK, EMU)),
    _l("walk-day", x("Six hours outside: a spacewalk from start to finish", "Seis horas afuera: una caminata espacial de principio a fin"),
       x("A spacewalk is long, planned to the minute and done without a break.", "Una caminata espacial es larga, planeada al minuto y se hace sin descanso."),
       ((x("Day and night every 90 minutes", "Día y noche cada 90 minutos"), x("The station circles Earth every 90 minutes, so a spacewalker sees about 45 minutes of daylight and then 45 of darkness. Helmet lights help with work in the dark.", "La estación da la vuelta a la Tierra cada 90 minutos, así que quien camina ve unos 45 minutos de luz y luego 45 de oscuridad. Las luces del casco ayudan a trabajar en la oscuridad."), ()),
        (x("No breaks", "Sin descansos"), x("There is no food and no bathroom break outside. Water comes in a pouch with a straw.", "Afuera no hay comida ni pausa para ir al baño. El agua viene en una bolsa con pajilla."), ()),
        (x("Planned in detail", "Planeada con detalle"), x("The tasks are planned in advance, even the order in which tools are attached. Crew inside help with suiting up, and ground control guides each step.", "Las tareas se planean con anticipación, incluso el orden en que se sujetan las herramientas. La tripulación de adentro ayuda a ponerse el traje y el control en tierra guía cada paso."), ()),
        (x("Fragile gloves", "Guantes frágiles"), x("Gloves are the most fragile part of the suit, so astronauts check them often for wear. Spacewalkers hardly use their legs and pull themselves along with their hands.", "Los guantes son la parte más frágil del traje, así que los astronautas los revisan seguido por si se desgastan. Quienes caminan casi no usan las piernas y se jalan con las manos."), ()),
        (x("How long it lasts", "Cuánto dura"), x("The walk on 5 November 2026 was scheduled to last more than six and a half hours. The longest station spacewalk NASA lists lasted 8 hours 56 minutes, by James Voss and Susan Helms in 2001.", "La caminata del 5 de noviembre de 2026 estaba programada para durar más de seis horas y media. La caminata más larga de la estación que lista la NASA duró 8 horas 56 minutos, por James Voss y Susan Helms en 2001."), ()),
        (x("The first walks", "Las primeras caminatas"), x("ESA says Alexei Leonov made the first spacewalk on 18 March 1965 and it lasted 12 minutes. His suit swelled so much that he had to let some air out to fit back through the hatch.", "La ESA dice que Alexei Leonov hizo la primera caminata espacial el 18 de marzo de 1965 y duró 12 minutos. Su traje se hinchó tanto que tuvo que soltar algo de aire para volver a pasar por la escotilla."), ())),
       ((x("How long is the dark part of each orbit?", "¿Cuánto dura la parte oscura de cada órbita?"), (x("About 45 minutes", "Unos 45 minutos"), x("About 5 minutes", "Unos 5 minutos"), x("About 9 hours", "Unas 9 horas")), 0, x("Step 1 says 45 minutes of daylight and 45 of darkness.", "El paso 1 dice 45 minutos de luz y 45 de oscuridad.")),
        (x("What is the most fragile part of the suit?", "¿Cuál es la parte más frágil del traje?"), (x("The gloves", "Los guantes"), x("The boots", "Las botas"), x("The helmet lights", "Las luces del casco")), 0, x("Step 4 says gloves are the most fragile part.", "El paso 4 dice que los guantes son la parte más frágil.")),
        (x("Who made the first spacewalk, according to ESA?", "¿Quién hizo la primera caminata espacial, según la ESA?"), (x("Alexei Leonov", "Alexei Leonov"), x("James Voss", "James Voss"), x("Susan Helms", "Susan Helms")), 0, x("Step 6 says Leonov, in March 1965.", "El paso 6 dice Leonov, en marzo de 1965."))),
       (PESQ, PEAKE, WALK, LIST, B_NOV, ESAHIST)),
)

# (term, lesson slug, step index from 0, Spanish name): each is defined in its own words by that step
GLOSSARY = (
    ("EMU", "walk-suit", 0, "EMU"),
    ("Neutral buoyancy", "walk-train", 1, "Flotabilidad neutra"),
    ("Prebreathing", "walk-out", 0, "Prerrespiración"),
    ("Airlock", "walk-out", 2, "Esclusa de aire"),
    ("Tether", "walk-out", 4, "Amarre"),
    ("SAFER", "walk-out", 5, "SAFER"),
)

ES["Spacewalks and working in space"] = "Caminatas espaciales y trabajar en el espacio"
ES["Why people go outside the station, how the suit keeps them alive, how they practice and what a spacewalk is like, in the words of NASA and ESA."] = "Por qué las personas salen de la estación, cómo las mantiene vivas el traje, cómo practican y cómo es una caminata espacial, con las palabras de la NASA y la ESA."
UI_ES = {"Spacewalks and working in space": "Caminatas espaciales y trabajar en el espacio"}


def es_table():
    """exact: what the certificate card writes in the browser (the topic and the lesson titles); static: the rest of the lesson text, which the build translates"""
    keep = {l["title"] for l in LESSONS}
    d = {k: v for k, v in ES.items() if k in keep}
    d.update(UI_ES)
    st = {k: v for k, v in ES.items() if k not in keep}
    return {"_note": "Spacewalks and working in space lessons (academy_spacewalks.py --es makes this file).", "exact": d, "static": st}


if __name__ == "__main__" and "--es" in sys.argv:
    out = pathlib.Path(__file__).resolve().parent / "data/es/64-spacewalks.json"
    out.write_text(json.dumps(es_table(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
